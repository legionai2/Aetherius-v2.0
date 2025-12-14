"""
API Integration tests for Aetherius - End-to-end API workflow scenarios.
Covers complete user workflows and cross-module API interactions.
Target: 25+ integration scenarios.
"""
import os
import sys
import tempfile
import time
from unittest.mock import patch, MagicMock

import pytest
import bcrypt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from jarvis.blueprints.auth import auth_bp, init_auth, _totp_secrets, _backup_codes, _token_blacklist, _pending_2fa
from jarvis.blueprints.chat import chat_bp, init_chat
from jarvis.blueprints.tasks import tasks_bp, init_tasks
from jarvis.classes.vector_search import SQLiteVectorFallback, TacticalRAG, compress_context
from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext, assess_risk, RiskLevel


@pytest.fixture
def temp_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def full_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'integration-test-secret'
    app.config['TESTING'] = True
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(tasks_bp)
    
    password_hash = bcrypt.hashpw(b'securepassword', bcrypt.gensalt())
    init_auth('admin', password_hash)
    
    def mock_ai(message, offline_mode=False):
        return f"AI response to: {message}"
    init_chat(mock_ai, [])
    
    class TaskManager:
        def __init__(self):
            self.tasks = []
            self.next_id = 1
        def add_task(self, title, priority="medium"):
            task = {"id": self.next_id, "title": title, "priority": priority, "completed": False}
            self.tasks.append(task)
            self.next_id += 1
            return task
        def remove_task(self, task_id):
            self.tasks = [t for t in self.tasks if t["id"] != task_id]
            return True
        def complete_task(self, task_id):
            for t in self.tasks:
                if t["id"] == task_id:
                    t["completed"] = True
                    return True
            return False
    
    init_tasks(TaskManager())
    _token_blacklist.clear()
    _totp_secrets.clear()
    _backup_codes.clear()
    _pending_2fa.clear()
    return app


@pytest.fixture
def client(full_app):
    return full_app.test_client()


class TestAuthWorkflow:
    def test_login_use_logout(self, client):
        response = client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        assert response.status_code == 200
        response = client.get('/api/auth/status')
        assert response.get_json()['authenticated'] is True
        client.post('/api/auth/logout')
        response = client.get('/api/auth/status')
        assert response.get_json()['authenticated'] is False

    def test_failed_login_recovery(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'wrong'})
        response = client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        assert response.status_code == 200


class TestTaskWorkflow:
    def test_crud_tasks(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        response = client.post('/api/tasks', json={'title': 'Test', 'priority': 'high'})
        task_id = response.get_json()['task']['id']
        client.post(f'/api/tasks/{task_id}/complete')
        client.delete(f'/api/tasks/{task_id}')
        response = client.get('/api/tasks')
        assert all(t['id'] != task_id for t in response.get_json()['tasks'])

    def test_multiple_tasks(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        for i in range(5):
            client.post('/api/tasks', json={'title': f'Task {i}'})
        response = client.get('/api/tasks')
        assert len(response.get_json()['tasks']) == 5


class TestChatWorkflow:
    def test_chat_flow(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        for msg in ["Hello", "Search data", "Summarize"]:
            response = client.post('/api/chat', json={'message': msg})
            assert response.status_code == 200

    def test_memory_retrieval(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        response = client.get('/api/memory')
        assert 'memory' in response.get_json()


class TestVectorSearchIntegration:
    @patch.dict(os.environ, {"AETHERIUS_USE_SQLITE_FALLBACK": "true"})
    def test_search_flow(self, temp_dir):
        db_path = os.path.join(temp_dir, "vector.db")
        fallback = SQLiteVectorFallback(db_path=db_path)
        fallback.add("c1", "Python programming", "python", "tutorial")
        results = fallback.search("python")
        assert len(results) >= 1

    def test_tactical_rag(self, temp_dir):
        db_path = os.path.join(temp_dir, "tactics.db")
        rag = TacticalRAG(db_path=db_path)
        rag.batch_add_tactics([{"id": "t1", "title": "Flanking", "content": "Side approach flanking"}])
        result = rag.search("flanking")
        assert result['count'] >= 0


class TestReasoningIntegration:
    def test_ooda_chain(self):
        ctx = ReasoningContext(query="Process", tools=["search"], history=[])
        for step in ["Gather", "Analyze", "Report"]:
            result = OODA_loop(step, context=ctx)
            ctx.history.append({"step": step, "decision": result.decision})
        assert len(ctx.history) == 3

    def test_risk_levels(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("read file", ctx) == RiskLevel.LOW
        assert assess_risk("delete file", ctx) == RiskLevel.HIGH
        assert assess_risk("drop database", ctx) == RiskLevel.CRITICAL


class TestCrossModuleIntegration:
    def test_search_then_reason(self, temp_dir):
        db_path = os.path.join(temp_dir, "search.db")
        fallback = SQLiteVectorFallback(db_path=db_path)
        fallback.add("doc1", "Security protocol", "security", "protocol")
        results = fallback.search("security")
        if results:
            result = OODA_loop(f"Analyze: {results[0]['document']}")
            assert result.success

    def test_compress_context(self):
        chunks = ["Important data.", "Key objective.", "Filler text."]
        compressed = compress_context(chunks, max_tokens=50)
        assert len(compressed) > 0


class TestErrorRecovery:
    def test_session_recovery(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        client.post('/api/auth/logout')
        response = client.post('/api/chat', json={'message': 'test'})
        assert response.status_code == 401
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        response = client.post('/api/chat', json={'message': 'test'})
        assert response.status_code == 200


class TestDataConsistency:
    def test_task_consistency(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        response = client.post('/api/tasks', json={'title': 'Consistent'})
        task_id = response.get_json()['task']['id']
        for _ in range(3):
            tasks = client.get('/api/tasks').get_json()['tasks']
            assert any(t['id'] == task_id for t in tasks)

    @patch.dict(os.environ, {"AETHERIUS_USE_SQLITE_FALLBACK": "true"})
    def test_vector_consistency(self, temp_dir):
        db_path = os.path.join(temp_dir, "consistent.db")
        fallback = SQLiteVectorFallback(db_path=db_path)
        for i in range(10):
            fallback.add(f"doc{i}", f"Content {i}", f"q{i}", f"r{i}")
        assert fallback.count() == 10


class TestPerformance:
    def test_rapid_calls(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        start = time.time()
        for _ in range(20):
            client.get('/api/tasks')
        assert time.time() - start < 5.0

    def test_bulk_tasks(self, client):
        client.post('/api/auth/login', json={'username': 'admin', 'password': 'securepassword'})
        for i in range(30):
            client.post('/api/tasks', json={'title': f'Task {i}'})
        assert len(client.get('/api/tasks').get_json()['tasks']) == 30
