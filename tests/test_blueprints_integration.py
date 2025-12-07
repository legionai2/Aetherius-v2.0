"""
Flask client tests for Blueprint integration.
Tests verify blueprint endpoints work correctly after app.py integration.
"""
import pytest
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def client():
    """Create Flask test client."""
    os.environ['AETHERIUS_USERNAME'] = 'testuser'
    os.environ['AETHERIUS_PASSWORD'] = 'testpass123'
    
    import importlib
    import app as app_module
    importlib.reload(app_module)
    
    app_module.app.config['TESTING'] = True
    app_module.app.config['WTF_CSRF_ENABLED'] = False
    
    with app_module.app.test_client() as test_client:
        with test_client.session_transaction() as sess:
            sess.clear()
        yield test_client


@pytest.fixture
def auth_client():
    """Create authenticated Flask test client."""
    os.environ['AETHERIUS_USERNAME'] = 'testuser'
    os.environ['AETHERIUS_PASSWORD'] = 'testpass123'
    
    import importlib
    import app as app_module
    importlib.reload(app_module)
    
    app_module.app.config['TESTING'] = True
    app_module.app.config['WTF_CSRF_ENABLED'] = False
    
    with app_module.app.test_client() as test_client:
        with test_client.session_transaction() as sess:
            sess['authenticated'] = True
            sess['username'] = 'testuser'
        yield test_client


class TestAuthBlueprint:
    """Test auth blueprint endpoints."""
    
    def test_auth_status_unauthenticated(self, client):
        """Test auth status returns false when not logged in."""
        response = client.get('/api/auth/status')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['authenticated'] == False
    
    def test_auth_login_success(self, client):
        """Test successful login via blueprint endpoint."""
        response = client.post('/api/auth/login',
                               data=json.dumps({'username': 'testuser', 'password': 'testpass123'}),
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
    
    def test_auth_login_failure(self, client):
        """Test failed login via blueprint endpoint."""
        response = client.post('/api/auth/login',
                               data=json.dumps({'username': 'wrong', 'password': 'wrong'}),
                               content_type='application/json')
        assert response.status_code == 401
    
    def test_auth_logout(self, auth_client):
        """Test logout via blueprint endpoint."""
        response = auth_client.post('/api/auth/logout')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True


class TestChatBlueprint:
    """Test chat blueprint endpoints."""
    
    def test_chat_requires_auth(self, client):
        """Test chat endpoint requires authentication."""
        response = client.post('/api/chat',
                               data=json.dumps({'message': 'Hello'}),
                               content_type='application/json')
        assert response.status_code == 401
    
    def test_chat_with_auth(self, auth_client):
        """Test chat endpoint with authentication."""
        response = auth_client.post('/api/chat',
                                    data=json.dumps({'message': 'Hello'}),
                                    content_type='application/json')
        assert response.status_code in [200, 500]
    
    def test_chat_empty_message(self, auth_client):
        """Test chat with empty message."""
        response = auth_client.post('/api/chat',
                                    data=json.dumps({'message': ''}),
                                    content_type='application/json')
        assert response.status_code == 400
    
    def test_memory_requires_auth(self, client):
        """Test memory endpoint requires authentication."""
        response = client.get('/api/memory')
        assert response.status_code == 401
    
    def test_memory_with_auth(self, auth_client):
        """Test memory endpoint with authentication."""
        response = auth_client.get('/api/memory')
        assert response.status_code == 200


class TestTasksBlueprint:
    """Test tasks blueprint endpoints."""
    
    def test_tasks_requires_auth(self, client):
        """Test tasks endpoint requires authentication."""
        response = client.get('/api/tasks')
        assert response.status_code == 401
    
    def test_get_tasks_with_auth(self, auth_client):
        """Test get tasks with authentication."""
        response = auth_client.get('/api/tasks')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'tasks' in data
    
    def test_add_task_requires_title(self, auth_client):
        """Test adding task requires title."""
        response = auth_client.post('/api/tasks',
                                    data=json.dumps({'title': ''}),
                                    content_type='application/json')
        assert response.status_code == 400
    
    def test_add_task_success(self, auth_client):
        """Test adding task successfully."""
        response = auth_client.post('/api/tasks',
                                    data=json.dumps({'title': 'Test Task', 'priority': 'high'}),
                                    content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True


class TestProjectsBlueprint:
    """Test projects blueprint endpoints."""
    
    def test_projects_requires_auth(self, client):
        """Test projects endpoint requires authentication."""
        response = client.get('/api/projects')
        assert response.status_code == 401
    
    def test_get_projects_with_auth(self, auth_client):
        """Test get projects with authentication."""
        response = auth_client.get('/api/projects')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'projects' in data


class TestSettingsBlueprint:
    """Test settings blueprint endpoints."""
    
    def test_settings_requires_auth(self, client):
        """Test settings endpoint requires authentication."""
        response = client.get('/api/settings')
        assert response.status_code == 401
    
    def test_get_settings_with_auth(self, auth_client):
        """Test get settings with authentication."""
        response = auth_client.get('/api/settings')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'settings' in data
    
    def test_keybinds_requires_auth(self, client):
        """Test keybinds endpoint requires authentication."""
        response = client.get('/api/settings/keybinds')
        assert response.status_code == 401
    
    def test_get_keybinds_with_auth(self, auth_client):
        """Test get keybinds with authentication."""
        response = auth_client.get('/api/settings/keybinds')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'keybinds' in data
    
    def test_update_settings(self, auth_client):
        """Test updating settings."""
        response = auth_client.post('/api/settings',
                                    data=json.dumps({'theme': 'dark'}),
                                    content_type='application/json')
        assert response.status_code == 200


class TestBlueprintRouteConflicts:
    """Test that blueprint routes don't conflict with app.py routes."""
    
    def test_original_login_still_works(self, client):
        """Test original /api/login still works."""
        response = client.post('/api/login',
                               data=json.dumps({'username': 'testuser', 'password': 'testpass123'}),
                               content_type='application/json')
        assert response.status_code == 200
    
    def test_original_logout_still_works(self, auth_client):
        """Test original /api/logout still works."""
        response = auth_client.post('/api/logout')
        assert response.status_code == 200
    
    def test_health_endpoint(self, client):
        """Test health endpoint works."""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'online'
