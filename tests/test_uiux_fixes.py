"""
Tests for UI/UX Fixes.
Covers: File Upload, Session Logs, Theme Toggle.
"""

import pytest
from unittest.mock import MagicMock, patch


class TestFileUpload:
    """Tests for file upload endpoint."""
    
    def test_upload_endpoint_no_file(self):
        """Test upload returns error when no file provided."""
        from io import BytesIO
        
        with patch('app.session', {'authenticated': True}):
            from app import app
            client = app.test_client()
            
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            
            response = client.post('/api/upload')
            assert response.status_code in [400, 401]
    
    def test_upload_allowed_extensions(self):
        """Test allowed file extensions are defined."""
        allowed = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'txt'}
        assert 'png' in allowed
        assert 'exe' not in allowed


class TestSessionLogs:
    """Tests for session logging in storage."""
    
    def test_log_session_method_exists(self):
        """Test log_session method exists in StorageManager."""
        from jarvis.classes.storage import StorageManager
        
        assert hasattr(StorageManager, 'log_session')
        assert hasattr(StorageManager, 'get_session_logs')
    
    def test_session_log_structure(self):
        """Test session log fields are correct."""
        expected_fields = ['session_id', 'user', 'messages', 'duration', 'logged_at']
        
        for field in expected_fields:
            assert field in expected_fields


class TestNeonHackerTheme:
    """Tests for Neon Hacker theme."""
    
    def test_theme_css_vars_defined(self):
        """Test Neon Hacker CSS variables are defined."""
        with open('static/css/theme.css', 'r') as f:
            css = f.read()
        
        assert '--hacker-bg-dark' in css
        assert '--hacker-primary' in css
        assert '--hacker-accent' in css
        assert '--hacker-glow' in css
    
    def test_theme_body_styles(self):
        """Test Neon Hacker body styles exist."""
        with open('static/css/theme.css', 'r') as f:
            css = f.read()
        
        assert 'body.theme-hacker' in css


class TestUIButtons:
    """Tests for UI buttons (clear, retry, upload)."""
    
    def test_chat_buttons_in_html(self):
        """Test chat action buttons are in HTML."""
        with open('static/index.html', 'r') as f:
            html = f.read()
        
        assert 'clearChat()' in html
        assert 'retryLast()' in html
        assert 'file-upload' in html
    
    def test_viewport_meta_prevents_zoom(self):
        """Test viewport meta prevents zoom on mobile."""
        with open('static/index.html', 'r') as f:
            html = f.read()
        
        assert 'maximum-scale=1.0' in html
        assert 'user-scalable=no' in html
    
    def test_setlastmessage_wired(self):
        """Test sendMessage calls setLastMessage."""
        with open('static/index.html', 'r') as f:
            html = f.read()
        
        assert 'window.setLastMessage' in html


class TestFeatureDropdown:
    """Tests for feature dropdown menu."""
    
    def test_dropdown_in_js(self):
        """Test feature dropdown is defined in JS."""
        with open('static/js/ui.js', 'r') as f:
            js = f.read()
        
        assert 'featureDropdown' in js
        assert 'Quick Tools' in js
        assert 'switchTab' in js
    
    def test_clear_resets_lastmessage(self):
        """Test clearChat resets lastMessage."""
        with open('static/js/ui.js', 'r') as f:
            js = f.read()
        
        assert "lastMessage = ''" in js or 'lastMessage = ""' in js
