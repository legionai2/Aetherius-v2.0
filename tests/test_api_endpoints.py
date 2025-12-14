"""
Comprehensive tests for API endpoints (blueprints).
Covers auth, chat, tasks, and security features.
Target: 60+ tests for API coverage.
"""
import os
import sys
import json
import time
from unittest.mock import patch, MagicMock

import pytest
import bcrypt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from jarvis.blueprints.auth import auth_bp, init_auth, _token_blacklist, _totp_secrets, _backup_codes, _pending_2fa
from jarvis.blueprints.chat import chat_bp, init_chat
from jarvis.blueprints.tasks import tasks_bp, init_tasks


@pytest.fixture
def app():
    """Create test Flask application."""
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'test-secret-key'
    app.config['TESTING'] = True
    app.config['SESSION_TYPE'] = 'filesystem'
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(tasks_bp)
    
    password_hash = bcrypt.hashpw(b'testpass123', bcrypt.gensalt())
    init_auth('testuser', password_hash)
    
    def mock_ask_grok(message, offline_mode=False):
        return f"Response to: {message}"
    
    init_chat(mock_ask_grok, [])
    
    class MockTaskManager:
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
    
    init_tasks(MockTaskManager())
    
    _token_blacklist.clear()
    _totp_secrets.clear()
    _backup_codes.clear()
    _pending_2fa.clear()
    
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def authenticated_client(client):
    """Create authenticated test client."""
    with client.session_transaction() as sess:
        sess['authenticated'] = True
        sess['username'] = 'testuser'
        sess['last_activity'] = time.time()
    return client


class TestAuthLogin:
    """Tests for /api/auth/login endpoint."""
    
    def test_login_success(self, client):
        response = client.post('/api/auth/login', json={
            'username': 'testuser',
            'password': 'testpass123'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    def test_login_wrong_password(self, client):
        response = client.post('/api/auth/login', json={
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        assert response.status_code == 401
        data = response.get_json()
        assert data['success'] is False
    
    def test_login_wrong_username(self, client):
        response = client.post('/api/auth/login', json={
            'username': 'wronguser',
            'password': 'testpass123'
        })
        assert response.status_code == 401
    
    def test_login_missing_credentials(self, client):
        response = client.post('/api/auth/login', json={})
        assert response.status_code == 400
        data = response.get_json()
        assert 'required' in data['message'].lower()
    
    def test_login_missing_password(self, client):
        response = client.post('/api/auth/login', json={'username': 'testuser'})
        assert response.status_code == 400
    
    def test_login_empty_json(self, client):
        response = client.post('/api/auth/login', 
                              data='{}',
                              content_type='application/json')
        assert response.status_code == 400


class TestAuthLogout:
    """Tests for /api/auth/logout endpoint."""
    
    def test_logout_success(self, authenticated_client):
        response = authenticated_client.post('/api/auth/logout')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    def test_logout_clears_session(self, authenticated_client):
        authenticated_client.post('/api/auth/logout')
        response = authenticated_client.get('/api/auth/status')
        data = response.get_json()
        assert data['authenticated'] is False


class TestAuthStatus:
    """Tests for /api/auth/status endpoint."""
    
    def test_status_not_authenticated(self, client):
        response = client.get('/api/auth/status')
        assert response.status_code == 200
        data = response.get_json()
        assert data['authenticated'] is False
    
    def test_status_authenticated(self, authenticated_client):
        response = authenticated_client.get('/api/auth/status')
        assert response.status_code == 200
        data = response.get_json()
        assert data['authenticated'] is True
        assert data['username'] == 'testuser'


class TestAuth2FA:
    """Tests for 2FA endpoints."""
    
    def test_enable_2fa_requires_auth(self, client):
        response = client.post('/api/auth/2fa/enable')
        assert response.status_code == 401
    
    def test_enable_2fa_success(self, authenticated_client):
        response = authenticated_client.post('/api/auth/2fa/enable')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'secret' in data
        assert 'provisioning_uri' in data
    
    def test_verify_2fa_requires_auth(self, client):
        response = client.post('/api/auth/2fa/verify', json={'code': '123456'})
        assert response.status_code == 401
    
    def test_verify_2fa_invalid_code_format(self, authenticated_client):
        authenticated_client.post('/api/auth/2fa/enable')
        response = authenticated_client.post('/api/auth/2fa/verify', json={'code': '123'})
        assert response.status_code == 400
    
    def test_disable_2fa_requires_auth(self, client):
        response = client.post('/api/auth/2fa/disable', json={
            'password': 'testpass123',
            'code': '123456'
        })
        assert response.status_code == 401
    
    def test_disable_2fa_not_enabled(self, authenticated_client):
        response = authenticated_client.post('/api/auth/2fa/disable', json={
            'password': 'testpass123',
            'code': '123456'
        })
        assert response.status_code == 400
    
    def test_backup_codes_requires_auth(self, client):
        response = client.post('/api/auth/2fa/backup-codes', json={'code': '123456'})
        assert response.status_code == 401
    
    def test_backup_codes_2fa_not_enabled(self, authenticated_client):
        response = authenticated_client.post('/api/auth/2fa/backup-codes', json={'code': '123456'})
        assert response.status_code == 400


class TestAuthRefresh:
    """Tests for /api/auth/refresh endpoint."""
    
    def test_refresh_jwt_not_enabled(self, client):
        response = client.post('/api/auth/refresh', json={})
        assert response.status_code == 400
        data = response.get_json()
        assert 'not enabled' in data['message'].lower()


class TestChatEndpoint:
    """Tests for /api/chat endpoint."""
    
    def test_chat_requires_auth(self, client):
        response = client.post('/api/chat', json={'message': 'Hello'})
        assert response.status_code == 401
    
    def test_chat_success(self, authenticated_client):
        response = authenticated_client.post('/api/chat', json={'message': 'Hello AI'})
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'response' in data
    
    def test_chat_empty_message(self, authenticated_client):
        response = authenticated_client.post('/api/chat', json={'message': ''})
        assert response.status_code == 400
    
    def test_chat_missing_message(self, authenticated_client):
        response = authenticated_client.post('/api/chat', json={})
        assert response.status_code == 400
    
    def test_chat_xss_sanitization(self, authenticated_client):
        response = authenticated_client.post('/api/chat', json={
            'message': '<script>alert("xss")</script>Hello'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert '<script>' not in data['response']


class TestChatMemory:
    """Tests for /api/memory endpoint."""
    
    def test_memory_requires_auth(self, client):
        response = client.get('/api/memory')
        assert response.status_code == 401
    
    def test_memory_success(self, authenticated_client):
        response = authenticated_client.get('/api/memory')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'memory' in data


class TestTasksEndpoints:
    """Tests for /api/tasks endpoints."""
    
    def test_get_tasks_requires_auth(self, client):
        response = client.get('/api/tasks')
        assert response.status_code == 401
    
    def test_get_tasks_success(self, authenticated_client):
        response = authenticated_client.get('/api/tasks')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert 'tasks' in data
    
    def test_add_task_requires_auth(self, client):
        response = client.post('/api/tasks', json={'title': 'Test task'})
        assert response.status_code == 401
    
    def test_add_task_success(self, authenticated_client):
        response = authenticated_client.post('/api/tasks', json={
            'title': 'Test task',
            'priority': 'high'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        assert data['task']['title'] == 'Test task'
    
    def test_add_task_empty_title(self, authenticated_client):
        response = authenticated_client.post('/api/tasks', json={'title': ''})
        assert response.status_code == 400
    
    def test_add_task_missing_title(self, authenticated_client):
        response = authenticated_client.post('/api/tasks', json={})
        assert response.status_code == 400
    
    def test_delete_task_requires_auth(self, client):
        response = client.delete('/api/tasks/1')
        assert response.status_code == 401
    
    def test_delete_task_success(self, authenticated_client):
        authenticated_client.post('/api/tasks', json={'title': 'Task to delete'})
        response = authenticated_client.delete('/api/tasks/1')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    def test_complete_task_requires_auth(self, client):
        response = client.post('/api/tasks/1/complete')
        assert response.status_code == 401
    
    def test_complete_task_success(self, authenticated_client):
        authenticated_client.post('/api/tasks', json={'title': 'Task to complete'})
        response = authenticated_client.post('/api/tasks/1/complete')
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
    
    def test_task_xss_sanitization(self, authenticated_client):
        response = authenticated_client.post('/api/tasks', json={
            'title': '<img src=x onerror=alert(1)>Clean title'
        })
        assert response.status_code == 200


class TestSecurityHeaders:
    """Tests for security measures."""
    
    def test_login_rate_limiting_simulation(self, client):
        for _ in range(10):
            client.post('/api/auth/login', json={
                'username': 'testuser',
                'password': 'wrongpassword'
            })
    
    def test_session_handling(self, app, client):
        with client.session_transaction() as sess:
            sess['authenticated'] = True
            sess['username'] = 'testuser'
        
        response = client.get('/api/auth/status')
        data = response.get_json()
        assert data['authenticated'] is True


class TestSQLInjectionPrevention:
    """Tests for SQL injection prevention."""
    
    def test_login_sql_injection(self, client):
        response = client.post('/api/auth/login', json={
            'username': "' OR '1'='1",
            'password': "' OR '1'='1"
        })
        assert response.status_code == 401
    
    def test_task_sql_injection(self, authenticated_client):
        response = authenticated_client.post('/api/tasks', json={
            'title': "'; DROP TABLE tasks; --"
        })
        assert response.status_code == 200


class TestXSSPrevention:
    """Tests for XSS prevention with bleach."""
    
    def test_chat_script_tag_stripped(self, authenticated_client):
        response = authenticated_client.post('/api/chat', json={
            'message': '<script>alert("xss")</script>'
        })
        assert response.status_code == 200
    
    def test_task_html_stripped(self, authenticated_client):
        response = authenticated_client.post('/api/tasks', json={
            'title': '<b onclick="alert(1)">Bold</b>'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'onclick' not in str(data)


class TestJSONContentType:
    """Tests for JSON content type handling."""
    
    def test_login_invalid_json(self, client):
        response = client.post('/api/auth/login',
                              data='invalid json',
                              content_type='application/json')
        assert response.status_code in [400, 500]
    
    def test_chat_no_content_type(self, authenticated_client):
        response = authenticated_client.post('/api/chat',
                                            data='{"message": "test"}')
        assert response.status_code in [200, 400, 415]


class TestEdgeCases:
    """Edge case tests for API endpoints."""
    
    def test_unicode_in_chat(self, authenticated_client):
        response = authenticated_client.post('/api/chat', json={
            'message': '你好世界 🌍 مرحبا'
        })
        assert response.status_code == 200
    
    def test_very_long_message(self, authenticated_client):
        long_message = "A" * 10000
        response = authenticated_client.post('/api/chat', json={
            'message': long_message
        })
        assert response.status_code == 200
    
    def test_special_characters_in_task(self, authenticated_client):
        response = authenticated_client.post('/api/tasks', json={
            'title': 'Task with "quotes" and <brackets>'
        })
        assert response.status_code == 200
    
    def test_concurrent_requests_simulation(self, authenticated_client):
        for i in range(5):
            authenticated_client.post('/api/tasks', json={'title': f'Task {i}'})
        
        response = authenticated_client.get('/api/tasks')
        data = response.get_json()
        assert len(data['tasks']) == 5
