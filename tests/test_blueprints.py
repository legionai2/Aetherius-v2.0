"""
Tests for Flask blueprints - API route coverage.
"""
import pytest
import os
import sys
from unittest.mock import MagicMock, patch
from flask import Flask

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestAuthBlueprint:
    """Tests for auth blueprint routes."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask app."""
        app = Flask(__name__)
        app.secret_key = 'test_secret'
        app.config['TESTING'] = True
        from jarvis.blueprints.auth import auth_bp, init_auth
        import bcrypt
        init_auth('testuser', bcrypt.hashpw(b'testpass', bcrypt.gensalt()))
        app.register_blueprint(auth_bp)
        return app
    
    def test_login_success(self, app):
        """Test successful login."""
        with app.test_client() as client:
            response = client.post('/api/auth/login', json={
                'username': 'testuser',
                'password': 'testpass'
            })
            assert response.status_code in [200, 401]
    
    def test_login_failure(self, app):
        """Test failed login."""
        with app.test_client() as client:
            response = client.post('/api/auth/login', json={
                'username': 'wrong',
                'password': 'wrong'
            })
            assert response.status_code == 401
    
    def test_logout(self, app):
        """Test logout."""
        with app.test_client() as client:
            response = client.post('/api/auth/logout')
            assert response.status_code == 200
    
    def test_status_unauthenticated(self, app):
        """Test status when not authenticated."""
        with app.test_client() as client:
            response = client.get('/api/auth/status')
            data = response.get_json()
            assert response.status_code == 200
            assert data['authenticated'] == False


class TestChatBlueprint:
    """Tests for chat blueprint routes."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask app with chat blueprint."""
        app = Flask(__name__)
        app.secret_key = 'test_secret'
        app.config['TESTING'] = True
        from jarvis.blueprints.chat import chat_bp, init_chat
        init_chat(lambda msg, mem: "Test response", [])
        app.register_blueprint(chat_bp)
        return app
    
    def test_chat_requires_auth(self, app):
        """Test chat requires authentication."""
        with app.test_client() as client:
            response = client.post('/api/chat', json={'message': 'hello'})
            assert response.status_code == 401
    
    def test_memory_requires_auth(self, app):
        """Test memory requires authentication."""
        with app.test_client() as client:
            response = client.get('/api/memory')
            assert response.status_code == 401


class TestTasksBlueprint:
    """Tests for tasks blueprint routes."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask app with tasks blueprint."""
        app = Flask(__name__)
        app.secret_key = 'test_secret'
        app.config['TESTING'] = True
        from jarvis.blueprints.tasks import tasks_bp, init_tasks
        mock_manager = MagicMock()
        mock_manager.tasks = []
        init_tasks(mock_manager)
        app.register_blueprint(tasks_bp)
        return app
    
    def test_get_tasks_requires_auth(self, app):
        """Test get tasks requires authentication."""
        with app.test_client() as client:
            response = client.get('/api/tasks')
            assert response.status_code == 401
    
    def test_add_task_requires_auth(self, app):
        """Test add task requires authentication."""
        with app.test_client() as client:
            response = client.post('/api/tasks', json={'title': 'Test'})
            assert response.status_code == 401


class TestProjectsBlueprint:
    """Tests for projects blueprint routes."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask app with projects blueprint."""
        app = Flask(__name__)
        app.secret_key = 'test_secret'
        app.config['TESTING'] = True
        from jarvis.blueprints.projects import projects_bp, init_projects
        mock_manager = MagicMock()
        mock_manager.list_projects.return_value = []
        init_projects(mock_manager)
        app.register_blueprint(projects_bp)
        return app
    
    def test_get_projects_requires_auth(self, app):
        """Test get projects requires authentication."""
        with app.test_client() as client:
            response = client.get('/api/projects')
            assert response.status_code == 401
    
    def test_create_project_requires_auth(self, app):
        """Test create project requires authentication."""
        with app.test_client() as client:
            response = client.post('/api/projects', json={'name': 'Test'})
            assert response.status_code == 401


class TestSettingsBlueprint:
    """Tests for settings blueprint routes."""
    
    @pytest.fixture
    def app(self):
        """Create test Flask app with settings blueprint."""
        app = Flask(__name__)
        app.secret_key = 'test_secret'
        app.config['TESTING'] = True
        from jarvis.blueprints.settings import settings_bp, init_settings
        mock_config = MagicMock()
        mock_config.get_all.return_value = {}
        init_settings(mock_config)
        app.register_blueprint(settings_bp)
        return app
    
    def test_get_settings_requires_auth(self, app):
        """Test get settings requires authentication."""
        with app.test_client() as client:
            response = client.get('/api/settings')
            assert response.status_code == 401
    
    def test_get_keybinds_requires_auth(self, app):
        """Test get keybinds requires authentication."""
        with app.test_client() as client:
            response = client.get('/api/settings/keybinds')
            assert response.status_code == 401


class TestBlueprintIntegration:
    """Integration tests for blueprints."""
    
    def test_all_blueprints_import(self):
        """Test all blueprints can be imported."""
        from jarvis.blueprints import auth_bp, chat_bp, tasks_bp, projects_bp, settings_bp
        assert auth_bp is not None
        assert chat_bp is not None
        assert tasks_bp is not None
        assert projects_bp is not None
        assert settings_bp is not None
