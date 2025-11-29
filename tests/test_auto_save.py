"""Tests for auto-save functionality."""

import os
import json
import time
import tempfile
import threading
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

os.environ.setdefault("AETHERIUS_LOG_LEVEL", "ERROR")


class TestSaveManagerBasics:
    """Test basic save/load operations."""
    
    def test_set_and_get(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    mgr = SaveManager(interval=60, enabled=False)
                    mgr.set("test_key", "test_value")
                    assert mgr.get("test_key") == "test_value"
    
    def test_get_default(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    mgr = SaveManager(interval=60, enabled=False)
                    assert mgr.get("nonexistent", "default") == "default"
    
    def test_delete_key(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    mgr = SaveManager(interval=60, enabled=False)
                    mgr.set("to_delete", 123)
                    mgr.delete("to_delete")
                    assert mgr.get("to_delete") is None
    
    def test_get_all(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    mgr = SaveManager(interval=60, enabled=False)
                    mgr.set("a", 1)
                    mgr.set("b", 2)
                    all_data = mgr.get_all()
                    assert all_data["a"] == 1
                    assert all_data["b"] == 2


class TestEncryptedSave:
    """Test encryption functionality."""
    
    def test_force_save_encrypts_data(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            save_file = Path(tmpdir) / "encrypted.enc"
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', save_file):
                    mgr = SaveManager(interval=60, enabled=False)
                    mgr.set("secret", "password123")
                    result = mgr.force_save()
                    assert result is True
                    assert save_file.exists()
                    raw = save_file.read_bytes()
                    assert b"password123" not in raw
    
    def test_load_existing_encrypted(self):
        from jarvis.classes.save_manager import SaveManager, _get_save_key
        from cryptography.fernet import Fernet
        with tempfile.TemporaryDirectory() as tmpdir:
            save_file = Path(tmpdir) / "existing.enc"
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', save_file):
                    fernet = Fernet(_get_save_key())
                    data = {"preloaded": "value"}
                    save_file.write_bytes(fernet.encrypt(json.dumps(data).encode()))
                    mgr = SaveManager(interval=60, enabled=False)
                    assert mgr.get("preloaded") == "value"


class TestAutoSaveThread:
    """Test background thread functionality."""
    
    def test_start_and_stop(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    mgr = SaveManager(interval=1, enabled=True)
                    mgr.start()
                    assert mgr.is_running() is True
                    mgr.stop()
                    time.sleep(0.2)
                    assert mgr.is_running() is False
    
    def test_auto_save_interval(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            save_file = Path(tmpdir) / "interval.enc"
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', save_file):
                    mgr = SaveManager(interval=1, enabled=True)
                    mgr.set("auto_test", "value")
                    mgr.start()
                    time.sleep(1.5)
                    mgr.stop()
                    assert save_file.exists()
    
    def test_callback_on_save(self):
        from jarvis.classes.save_manager import SaveManager
        callback_called = threading.Event()
        def on_save(data):
            callback_called.set()
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "cb.enc"):
                    mgr = SaveManager(interval=60, enabled=False)
                    mgr.on_save(on_save)
                    mgr.set("trigger", True)
                    mgr.force_save()
                    assert callback_called.is_set()


class TestEnvVarConfig:
    """Test environment variable configuration."""
    
    def test_auto_save_disabled_via_env(self):
        with patch.dict(os.environ, {"AETHERIUS_AUTO_SAVE": "0"}):
            import importlib
            import jarvis.classes.save_manager as sm
            importlib.reload(sm)
            assert sm.AUTO_SAVE_ENABLED is False
    
    def test_custom_interval_via_env(self):
        with patch.dict(os.environ, {"AETHERIUS_AUTO_SAVE_INTERVAL": "120"}):
            import importlib
            import jarvis.classes.save_manager as sm
            importlib.reload(sm)
            assert sm.AUTO_SAVE_INTERVAL == 120


class TestHelperFunctions:
    """Test module-level helper functions."""
    
    def test_auto_save_helper(self):
        from jarvis.classes import save_manager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "helper.enc"):
                    save_manager._manager = None
                    save_manager.auto_save("helper_key", "helper_value")
                    result = save_manager.auto_load("helper_key")
                    assert result == "helper_value"
                    save_manager._manager = None
