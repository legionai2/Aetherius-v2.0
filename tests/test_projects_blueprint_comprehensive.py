"""
Comprehensive tests for jarvis/blueprints/projects.py
Targets: projects_bp routes
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from unittest.mock import Mock, patch, MagicMock


class TestProjectsBlueprintImport:
    """Test projects blueprint imports."""
    
    def test_projects_bp_import(self):
        from jarvis.blueprints.projects import projects_bp
        assert projects_bp is not None
    
    def test_init_projects_import(self):
        from jarvis.blueprints.projects import init_projects
        assert init_projects is not None


class TestInitProjects:
    """Test init_projects function."""
    
    def test_init_projects(self):
        from jarvis.blueprints import projects
        mock_manager = Mock()
        projects.init_projects(mock_manager)
        assert projects.project_manager == mock_manager


class TestProjectRoutes:
    """Test project routes."""
    
    @pytest.fixture
    def app(self):
        from jarvis.blueprints.projects import projects_bp, init_projects
        app = Flask(__name__)
        app.secret_key = 'test_secret'
        app.register_blueprint(projects_bp)
        
        mock_manager = Mock()
        mock_manager.list_projects.return_value = []
        mock_manager.create_project.return_value = {"id": "1", "name": "Test"}
        mock_manager.get_project.return_value = {"id": "1", "name": "Test"}
        mock_manager.delete_project.return_value = True
        init_projects(mock_manager)
        
        return app
    
    def test_get_projects_unauthenticated(self, app):
        with app.test_client() as client:
            resp = client.get('/api/projects')
            assert resp.status_code == 401
    
    def test_get_projects_authenticated(self, app):
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            resp = client.get('/api/projects')
            assert resp.status_code == 200
    
    def test_create_project_no_name(self, app):
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            resp = client.post('/api/projects', json={})
            assert resp.status_code == 400
    
    def test_create_project_success(self, app):
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            resp = client.post('/api/projects', json={'name': 'Test'})
            assert resp.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
