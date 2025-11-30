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


class TestThreadSafety:
    """Test thread safety and concurrent access."""
    
    def test_concurrent_writes(self):
        """Verify thread-safe concurrent writes don't corrupt data."""
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "concurrent.enc"):
                    mgr = SaveManager(interval=60, enabled=False)
                    errors = []
                    def writer(thread_id):
                        try:
                            for i in range(10):
                                mgr.set(f"thread_{thread_id}_key_{i}", i)
                        except Exception as e:
                            errors.append(e)
                    threads = [threading.Thread(target=writer, args=(i,)) for i in range(5)]
                    for t in threads:
                        t.start()
                    for t in threads:
                        t.join()
                    assert len(errors) == 0
                    assert len(mgr.get_all()) == 50
    
    def test_save_during_write(self):
        """Verify save completes correctly while writes in progress."""
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            save_file = Path(tmpdir) / "savew.enc"
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', save_file):
                    mgr = SaveManager(interval=1, enabled=True)
                    mgr.start()
                    for i in range(20):
                        mgr.set(f"key_{i}", i)
                        time.sleep(0.1)
                    mgr.stop()
                    assert save_file.exists()
                    assert mgr.get("key_19") == 19
    
    def test_recovery_from_threaded_save(self):
        """Verify recovery works after background thread saves."""
        from jarvis.classes.save_manager import SaveManager, _get_save_key
        from cryptography.fernet import Fernet
        with tempfile.TemporaryDirectory() as tmpdir:
            save_file = Path(tmpdir) / "rec.enc"
            lock_file = Path(tmpdir) / ".lock"
            backup = Path(tmpdir) / ".autosave.1"
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', save_file):
                    with patch('jarvis.classes.save_manager.LOCK_FILE', lock_file):
                        mgr1 = SaveManager(interval=1, enabled=True)
                        mgr1.set("threaded_data", "important")
                        mgr1.start()
                        time.sleep(1.5)
                        mgr1.stop()
                        lock_file.write_text("2025-01-01T12:00:00")
                        fernet = Fernet(_get_save_key())
                        backup.write_bytes(save_file.read_bytes())
                        mgr2 = SaveManager(interval=60, enabled=False)
                        needs_recovery, data = mgr2.check_recovery()
                        assert needs_recovery is True
                        assert data.get("threaded_data") == "important"


class TestRecovery:
    """Test crash recovery functionality."""
    
    def test_check_recovery_no_crash(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    with patch('jarvis.classes.save_manager.LOCK_FILE', Path(tmpdir) / ".lock"):
                        mgr = SaveManager(interval=60, enabled=False)
                        needs_recovery, data = mgr.check_recovery()
                        assert needs_recovery is False
                        assert data is None
    
    def test_crash_detection_with_lock_file(self):
        from jarvis.classes.save_manager import SaveManager, _get_save_key
        from cryptography.fernet import Fernet
        with tempfile.TemporaryDirectory() as tmpdir:
            lock_file = Path(tmpdir) / ".lock"
            lock_file.write_text("2025-01-01T12:00:00")
            backup = Path(tmpdir) / ".autosave.1"
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    with patch('jarvis.classes.save_manager.LOCK_FILE', lock_file):
                        fernet = Fernet(_get_save_key())
                        backup.write_bytes(fernet.encrypt(json.dumps({"recovered": "data"}).encode()))
                        mgr = SaveManager(interval=60, enabled=False)
                        needs_recovery, data = mgr.check_recovery()
                        assert needs_recovery is True
                        assert data["recovered"] == "data"
    
    def test_recover_restores_data(self):
        from jarvis.classes.save_manager import SaveManager
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    with patch('jarvis.classes.save_manager.LOCK_FILE', Path(tmpdir) / ".lock"):
                        mgr = SaveManager(interval=60, enabled=False)
                        backup_data = {"key1": "value1", "key2": 42}
                        result = mgr.recover(backup_data)
                        assert result is True
                        assert mgr.get("key1") == "value1"
                        assert mgr.get("key2") == 42
    
    def test_backup_rotation(self):
        from jarvis.classes.save_manager import SaveManager, BACKUP_EXT
        with tempfile.TemporaryDirectory() as tmpdir:
            save_file = Path(tmpdir) / "test.enc"
            save_file.write_bytes(b"encrypted_data")
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', save_file):
                    with patch('jarvis.classes.save_manager.BACKUP_COUNT', 3):
                        mgr = SaveManager(interval=60, enabled=False)
                        mgr._create_backup()
                        backup_1 = Path(tmpdir) / f"{BACKUP_EXT}.1"
                        assert backup_1.exists()
    
    def test_start_with_recovery_confirm(self):
        from jarvis.classes.save_manager import SaveManager
        confirmed = []
        def confirm_cb(data):
            confirmed.append(data)
            return True
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    with patch('jarvis.classes.save_manager.LOCK_FILE', Path(tmpdir) / ".lock"):
                        mgr = SaveManager(interval=60, enabled=False)
                        result = mgr.start_with_recovery(confirm_cb)
                        assert result is False
                        mgr.stop()
    
    def test_cleanup_backups(self):
        from jarvis.classes.save_manager import SaveManager, BACKUP_EXT
        with tempfile.TemporaryDirectory() as tmpdir:
            backup_1 = Path(tmpdir) / f"{BACKUP_EXT}.1"
            backup_2 = Path(tmpdir) / f"{BACKUP_EXT}.2"
            backup_1.write_bytes(b"backup1")
            backup_2.write_bytes(b"backup2")
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    mgr = SaveManager(interval=60, enabled=False)
                    mgr._cleanup_backups()
                    assert not backup_1.exists()
                    assert not backup_2.exists()
