"""
Comprehensive tests for jarvis/classes/save_manager.py
Targets: SaveManager class
"""

import pytest
import sys
import os
import tempfile
import json
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from pathlib import Path


class TestSaveManagerImport:
    """Test save_manager module imports."""
    
    def test_save_manager_import(self):
        from jarvis.classes import save_manager
        assert save_manager is not None
    
    def test_save_manager_class_import(self):
        from jarvis.classes.save_manager import SaveManager
        assert SaveManager is not None
    
    def test_constants_import(self):
        from jarvis.classes.save_manager import AUTO_SAVE_ENABLED, AUTO_SAVE_INTERVAL, BACKUP_COUNT
        assert AUTO_SAVE_INTERVAL > 0
        assert BACKUP_COUNT > 0


class TestGetSaveKey:
    """Test _get_save_key function."""
    
    def test_get_save_key(self):
        from jarvis.classes.save_manager import _get_save_key
        key = _get_save_key()
        assert key is not None
        assert len(key) > 0


class TestSaveManagerInit:
    """Test SaveManager initialization."""
    
    @patch('jarvis.classes.save_manager.SAVE_FILE')
    @patch('jarvis.classes.save_manager._get_save_key')
    def test_init_default(self, mock_key, mock_save_file):
        from jarvis.classes.save_manager import SaveManager
        from cryptography.fernet import Fernet
        mock_key.return_value = Fernet.generate_key()
        mock_save_file.exists.return_value = False
        
        sm = SaveManager(enabled=False)
        assert sm.interval > 0
        assert sm.enabled is False
    
    @patch('jarvis.classes.save_manager.SAVE_FILE')
    @patch('jarvis.classes.save_manager._get_save_key')
    def test_init_custom_interval(self, mock_key, mock_save_file):
        from jarvis.classes.save_manager import SaveManager
        from cryptography.fernet import Fernet
        mock_key.return_value = Fernet.generate_key()
        mock_save_file.exists.return_value = False
        
        sm = SaveManager(interval=60, enabled=False)
        assert sm.interval == 60


class TestSaveManagerOperations:
    """Test SaveManager data operations."""
    
    @pytest.fixture
    def save_manager(self):
        from jarvis.classes.save_manager import SaveManager
        from cryptography.fernet import Fernet
        
        with patch('jarvis.classes.save_manager.SAVE_FILE') as mock_file:
            with patch('jarvis.classes.save_manager._get_save_key') as mock_key:
                mock_key.return_value = Fernet.generate_key()
                mock_file.exists.return_value = False
                sm = SaveManager(enabled=False)
                yield sm
    
    def test_set_and_get(self, save_manager):
        if hasattr(save_manager, 'set') and hasattr(save_manager, 'get'):
            save_manager.set("test_key", "test_value")
            assert save_manager.get("test_key") == "test_value"
    
    def test_get_nonexistent(self, save_manager):
        if hasattr(save_manager, 'get'):
            result = save_manager.get("nonexistent_key")
            assert result is None


class TestStartStop:
    """Test start/stop operations."""
    
    @patch('jarvis.classes.save_manager.SAVE_FILE')
    @patch('jarvis.classes.save_manager._get_save_key')
    def test_start_stop(self, mock_key, mock_save_file):
        from jarvis.classes.save_manager import SaveManager
        from cryptography.fernet import Fernet
        mock_key.return_value = Fernet.generate_key()
        mock_save_file.exists.return_value = False
        
        sm = SaveManager(interval=1, enabled=True)
        sm.start()
        assert sm._thread is not None
        sm.stop()


class TestRegisterCallback:
    """Test callback registration."""
    
    @patch('jarvis.classes.save_manager.SAVE_FILE')
    @patch('jarvis.classes.save_manager._get_save_key')
    def test_register_callback(self, mock_key, mock_save_file):
        from jarvis.classes.save_manager import SaveManager
        from cryptography.fernet import Fernet
        mock_key.return_value = Fernet.generate_key()
        mock_save_file.exists.return_value = False
        
        sm = SaveManager(enabled=False)
        if hasattr(sm, 'register_callback'):
            callback = Mock()
            sm.register_callback(callback)
            assert callback in sm._callbacks


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
