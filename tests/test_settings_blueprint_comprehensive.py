"""
Comprehensive tests for jarvis/blueprints/settings.py
Targets: settings_bp routes
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from unittest.mock import Mock, patch, MagicMock


class TestSettingsBlueprintImport:
    """Test settings blueprint imports."""
    
    def test_settings_bp_import(self):
        from jarvis.blueprints.settings import settings_bp
        assert settings_bp is not None
    
    def test_init_settings_import(self):
        from jarvis.blueprints.settings import init_settings
        assert init_settings is not None


class TestInitSettings:
    """Test init_settings function."""
    
    def test_init_settings(self):
        from jarvis.blueprints import settings
        mock_config = Mock()
        mock_keybinds = Mock()
        mock_guardrails = Mock()
        settings.init_settings(mock_config, mock_keybinds, mock_guardrails)
        assert settings.config_manager == mock_config
        assert settings.keybinds_manager == mock_keybinds


class TestSettingsRoutes:
    """Test settings routes."""
    
    @pytest.fixture
    def app(self):
        from jarvis.blueprints.settings import settings_bp, init_settings
        app = Flask(__name__)
        app.secret_key = 'test_secret'
        app.register_blueprint(settings_bp)
        
        mock_config = Mock()
        mock_config.settings = {"theme": "dark"}
        init_settings(mock_config)
        
        return app
    
    def test_get_settings_unauthenticated(self, app):
        with app.test_client() as client:
            resp = client.get('/api/settings')
            assert resp.status_code == 401
    
    def test_get_settings_authenticated(self, app):
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            resp = client.get('/api/settings')
            assert resp.status_code == 200
    
    def test_update_settings(self, app):
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            resp = client.post('/api/settings', json={'theme': 'light'})
            assert resp.status_code == 200


class TestGuardrailsRoutes:
    """Test guardrails config routes."""
    
    @pytest.fixture
    def app(self):
        from jarvis.blueprints.settings import settings_bp
        app = Flask(__name__)
        app.secret_key = 'test_secret'
        app.register_blueprint(settings_bp)
        return app
    
    def test_guardrails_config_get(self, app):
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            resp = client.get('/api/settings/guardrails/config')
            assert resp.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
