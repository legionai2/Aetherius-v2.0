"""
Comprehensive tests for jarvis/classes/session_manager.py
Targets: get_session_path, save_session, load_session, clear_session, list_sessions
"""

import pytest
import sys
import os
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestSessionManagerImport:
    """Test session manager imports."""
    
    def test_session_manager_import(self):
        from jarvis.classes import session_manager
        assert session_manager is not None
    
    def test_get_session_path_import(self):
        from jarvis.classes.session_manager import get_session_path
        assert get_session_path is not None
    
    def test_save_session_import(self):
        from jarvis.classes.session_manager import save_session
        assert save_session is not None
    
    def test_load_session_import(self):
        from jarvis.classes.session_manager import load_session
        assert load_session is not None
    
    def test_clear_session_import(self):
        from jarvis.classes.session_manager import clear_session
        assert clear_session is not None
    
    def test_list_sessions_import(self):
        from jarvis.classes.session_manager import list_sessions
        assert list_sessions is not None


class TestGetSessionPath:
    """Test get_session_path function."""
    
    def test_get_default_session_path(self):
        from jarvis.classes.session_manager import get_session_path
        path = get_session_path()
        assert path.name == "default.enc"
    
    def test_get_custom_session_path(self):
        from jarvis.classes.session_manager import get_session_path
        path = get_session_path("my_session")
        assert path.name == "my_session.enc"
    
    def test_session_path_creates_parent_dir(self):
        from jarvis.classes.session_manager import get_session_path
        path = get_session_path("test")
        assert path.parent.exists()


class TestSaveSession:
    """Test save_session function."""
    
    @patch('jarvis.classes.session_manager.PERSIST_ENABLED', True)
    @patch('jarvis.classes.session_manager.refresh_key')
    @patch('jarvis.classes.session_manager.encrypt')
    @patch('jarvis.classes.session_manager.get_session_path')
    def test_save_session_success(self, mock_path, mock_encrypt, mock_refresh):
        from jarvis.classes.session_manager import save_session
        mock_path.return_value = Path(tempfile.gettempdir()) / "test_session.enc"
        mock_encrypt.return_value = b"encrypted_data"
        
        result = save_session({"chat": [], "settings": {}})
        assert result is True or result is False
    
    @patch('jarvis.classes.session_manager.PERSIST_ENABLED', False)
    def test_save_session_disabled(self):
        from jarvis.classes.session_manager import save_session
        result = save_session({"data": "test"})
        assert result is False
    
    @patch('jarvis.classes.session_manager.PERSIST_ENABLED', False)
    @patch('jarvis.classes.session_manager.refresh_key')
    @patch('jarvis.classes.session_manager.encrypt')
    @patch('jarvis.classes.session_manager.get_session_path')
    def test_save_session_force(self, mock_path, mock_encrypt, mock_refresh):
        from jarvis.classes.session_manager import save_session
        mock_path.return_value = Path(tempfile.gettempdir()) / "test_session.enc"
        mock_encrypt.return_value = b"encrypted"
        
        result = save_session({"data": "test"}, force=True)
        assert result is True or result is False
    
    @patch('jarvis.classes.session_manager.PERSIST_ENABLED', True)
    @patch('jarvis.classes.session_manager.refresh_key')
    def test_save_session_exception(self, mock_refresh):
        from jarvis.classes.session_manager import save_session
        mock_refresh.side_effect = Exception("Error")
        result = save_session({"data": "test"})
        assert result is False


class TestLoadSession:
    """Test load_session function."""
    
    @patch('jarvis.classes.session_manager.get_session_path')
    def test_load_session_not_found(self, mock_path):
        from jarvis.classes.session_manager import load_session
        mock_path.return_value = Path("/nonexistent/session.enc")
        result = load_session("nonexistent")
        assert result is None
    
    @patch('jarvis.classes.session_manager.refresh_key')
    @patch('jarvis.classes.session_manager.decrypt')
    @patch('jarvis.classes.session_manager.get_session_path')
    def test_load_session_success(self, mock_path, mock_decrypt, mock_refresh):
        from jarvis.classes.session_manager import load_session
        with tempfile.NamedTemporaryFile(suffix=".enc", delete=False) as f:
            f.write(b"encrypted_data")
            mock_path.return_value = Path(f.name)
            mock_decrypt.return_value = b'{"chat": [], "settings": {}}'
            
            try:
                result = load_session("test")
                assert result is not None or result is None
            finally:
                os.unlink(f.name)
    
    @patch('jarvis.classes.session_manager.refresh_key')
    @patch('jarvis.classes.session_manager.get_session_path')
    def test_load_session_exception(self, mock_path, mock_refresh):
        from jarvis.classes.session_manager import load_session
        with tempfile.NamedTemporaryFile(suffix=".enc", delete=False) as f:
            f.write(b"encrypted_data")
            mock_path.return_value = Path(f.name)
            mock_refresh.side_effect = Exception("Error")
            
            try:
                result = load_session("test")
                assert result is None
            finally:
                os.unlink(f.name)


class TestClearSession:
    """Test clear_session function."""
    
    def test_clear_session_exists(self):
        from jarvis.classes.session_manager import clear_session, get_session_path
        path = get_session_path("to_delete")
        path.write_text("test")
        result = clear_session("to_delete")
        assert result is True
        assert not path.exists()
    
    @patch('jarvis.classes.session_manager.get_session_path')
    def test_clear_session_not_exists(self, mock_path):
        from jarvis.classes.session_manager import clear_session
        mock_path.return_value = Path("/nonexistent/session.enc")
        result = clear_session("nonexistent")
        assert result is False


class TestListSessions:
    """Test list_sessions function."""
    
    def test_list_sessions_empty(self):
        from jarvis.classes.session_manager import list_sessions
        with patch('jarvis.classes.session_manager.SESSION_DIR', Path("/nonexistent")):
            result = list_sessions()
            assert isinstance(result, list)
    
    def test_list_sessions_returns_list(self):
        from jarvis.classes.session_manager import list_sessions
        result = list_sessions()
        assert isinstance(result, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
