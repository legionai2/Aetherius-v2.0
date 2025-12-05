"""Comprehensive tests for save_manager.py - Target 70%+ coverage."""
import pytest
import os
import json
import time
import threading
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock, PropertyMock
from cryptography.fernet import Fernet


class TestSaveManagerCore:
    """Core SaveManager functionality tests."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        """Setup temp data directory for tests."""
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        monkeypatch.setenv("AETHERIUS_AUTO_SAVE", "1")
        monkeypatch.setenv("AETHERIUS_AUTO_SAVE_INTERVAL", "1")
        monkeypatch.setenv("AETHERIUS_BACKUP_COUNT", "3")
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_save_manager_init_creates_fernet(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        assert mgr._fernet is not None
        assert mgr._data == {}
        assert mgr._dirty == False
    
    def test_save_manager_set_marks_dirty(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr.set("key1", "value1")
        assert mgr._dirty == True
        assert mgr.get("key1") == "value1"
    
    def test_save_manager_delete_marks_dirty(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr.set("to_delete", "val")
        mgr._dirty = False
        mgr.delete("to_delete")
        assert mgr._dirty == True
        assert mgr.get("to_delete") is None
    
    def test_save_manager_delete_nonexistent_key(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr.delete("nonexistent")
        assert mgr._dirty == False
    
    def test_save_manager_get_all(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr.set("a", 1)
        mgr.set("b", 2)
        all_data = mgr.get_all()
        assert "a" in all_data
        assert "b" in all_data
        assert all_data["a"] == 1
    
    def test_force_save_creates_file(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr.set("data", {"nested": True})
        result = mgr.force_save()
        assert result == True
        assert (tmp_path / "autosave.enc").exists()
    
    def test_force_save_encrypts_data(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr.set("secret", "password123")
        mgr.force_save()
        encrypted = (tmp_path / "autosave.enc").read_bytes()
        assert b"password123" not in encrypted
        decrypted = mgr._fernet.decrypt(encrypted)
        data = json.loads(decrypted)
        assert data["secret"] == "password123"


class TestSaveManagerCallbacks:
    """Test callback registration and execution."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_on_save_callback_called(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        callback_data = []
        mgr.on_save(lambda d: callback_data.append(d))
        mgr.set("x", 1)
        mgr.force_save()
        assert len(callback_data) == 1
        assert "x" in callback_data[0]
    
    def test_on_save_callback_exception_handled(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        def bad_callback(d):
            raise ValueError("Callback error")
        mgr.on_save(bad_callback)
        mgr.set("x", 1)
        result = mgr.force_save()
        assert result == True
    
    def test_multiple_callbacks(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        results = []
        mgr.on_save(lambda d: results.append("cb1"))
        mgr.on_save(lambda d: results.append("cb2"))
        mgr.set("x", 1)
        mgr.force_save()
        assert results == ["cb1", "cb2"]


class TestSaveManagerThreading:
    """Test auto-save threading functionality."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        monkeypatch.setenv("AETHERIUS_AUTO_SAVE_INTERVAL", "1")
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_start_creates_thread(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(interval=1, enabled=True)
        mgr.start()
        assert mgr.is_running() == True
        mgr.stop()
        time.sleep(0.1)
        assert mgr.is_running() == False
    
    def test_start_when_disabled(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr.start()
        assert mgr.is_running() == False
    
    def test_start_already_running(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(interval=1, enabled=True)
        mgr.start()
        mgr.start()
        assert mgr.is_running() == True
        mgr.stop()
    
    def test_stop_performs_final_save(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(interval=60, enabled=True)
        mgr.start()
        mgr.set("final", "data")
        mgr.stop()
        assert (tmp_path / "autosave.enc").exists()
    
    def test_auto_save_loop_saves_when_dirty(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(interval=1, enabled=True)
        mgr.start()
        mgr.set("auto", "saved")
        time.sleep(1.5)
        assert (tmp_path / "autosave.enc").exists()
        mgr.stop()


class TestSaveManagerBackup:
    """Test backup rotation and recovery."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        monkeypatch.setenv("AETHERIUS_BACKUP_COUNT", "3")
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_create_backup_rotates_files(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr.set("v1", "data1")
        mgr.force_save()
        mgr.set("v2", "data2")
        mgr.force_save()
        mgr.set("v3", "data3")
        mgr.force_save()
        backup1 = tmp_path / ".autosave.1"
        assert backup1.exists()
    
    def test_backup_rotation_max_count(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        for i in range(5):
            mgr.set(f"v{i}", f"data{i}")
            mgr.force_save()
        backup3 = tmp_path / ".autosave.3"
        backup4 = tmp_path / ".autosave.4"
        assert backup3.exists()
        assert not backup4.exists()


class TestSaveManagerRecovery:
    """Test crash detection and recovery."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_check_recovery_no_lock(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        needs_recovery, data = mgr.check_recovery()
        assert needs_recovery == False
        assert data is None
    
    def test_check_recovery_with_lock_and_backup(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr1 = save_manager.SaveManager(enabled=False)
        mgr1.set("recovered", "data")
        mgr1.force_save()
        mgr1._create_backup()
        (tmp_path / ".autosave.lock").write_text("2025-01-01T00:00:00")
        mgr2 = save_manager.SaveManager(enabled=False)
        needs_recovery, data = mgr2.check_recovery()
        assert needs_recovery == True
        assert data is not None
        assert "recovered" in data
    
    def test_recover_restores_data(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        recovery_data = {"key1": "val1", "key2": "val2"}
        result = mgr.recover(recovery_data)
        assert result == True
        assert mgr.get("key1") == "val1"
        assert mgr.get("key2") == "val2"
    
    def test_cleanup_backups_removes_all(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        (tmp_path / ".autosave.1").write_bytes(b"backup1")
        (tmp_path / ".autosave.2").write_bytes(b"backup2")
        mgr._cleanup_backups()
        assert not (tmp_path / ".autosave.1").exists()
        assert not (tmp_path / ".autosave.2").exists()


class TestSaveManagerLocking:
    """Test lock file management."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_acquire_lock_creates_file(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr._acquire_lock()
        lock_file = tmp_path / ".autosave.lock"
        assert lock_file.exists()
        mgr._release_lock()
    
    def test_release_lock_removes_file(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr._acquire_lock()
        mgr._release_lock()
        lock_file = tmp_path / ".autosave.lock"
        assert not lock_file.exists()
    
    def test_release_lock_nonexistent_file(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(enabled=False)
        mgr._release_lock()


class TestSaveManagerStartWithRecovery:
    """Test start_with_recovery full OODA cycle."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        monkeypatch.setenv("AETHERIUS_AUTO_SAVE_INTERVAL", "60")
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_start_with_recovery_no_crash(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr = save_manager.SaveManager(interval=60, enabled=True)
        result = mgr.start_with_recovery()
        assert result == False
        mgr.stop()
    
    def test_start_with_recovery_accepts_recovery(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr1 = save_manager.SaveManager(enabled=False)
        mgr1.set("old_data", "value")
        mgr1.force_save()
        mgr1._create_backup()
        (tmp_path / ".autosave.lock").write_text("2025-01-01T00:00:00")
        mgr2 = save_manager.SaveManager(interval=60, enabled=True)
        result = mgr2.start_with_recovery(confirm_callback=lambda d: True)
        assert result == True
        assert mgr2.get("old_data") == "value"
        mgr2.stop()
    
    def test_start_with_recovery_declines_recovery(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr1 = save_manager.SaveManager(enabled=False)
        mgr1.set("old_data", "value")
        mgr1.force_save()
        mgr1._create_backup()
        (tmp_path / ".autosave.lock").write_text("2025-01-01T00:00:00")
        (tmp_path / "autosave.enc").unlink()
        mgr2 = save_manager.SaveManager(interval=60, enabled=True)
        result = mgr2.start_with_recovery(confirm_callback=lambda d: False)
        assert result == True
        backup1 = tmp_path / ".autosave.1"
        assert not backup1.exists()
        mgr2.stop()


class TestSaveManagerHelpers:
    """Test module-level helper functions."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        import importlib
        from jarvis.classes import save_manager
        save_manager._manager = None
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_get_save_manager_singleton(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        save_manager._manager = None
        mgr1 = save_manager.get_save_manager()
        mgr2 = save_manager.get_save_manager()
        assert mgr1 is mgr2
    
    def test_auto_save_helper(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        save_manager._manager = None
        save_manager.auto_save("helper_key", "helper_value")
        result = save_manager.auto_load("helper_key")
        assert result == "helper_value"
    
    def test_auto_load_default(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        save_manager._manager = None
        result = save_manager.auto_load("nonexistent", "default_val")
        assert result == "default_val"


class TestSaveManagerLoadExisting:
    """Test loading existing save files."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_load_existing_valid_file(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        mgr1 = save_manager.SaveManager(enabled=False)
        mgr1.set("persistent", "data")
        mgr1.force_save()
        mgr2 = save_manager.SaveManager(enabled=False)
        assert mgr2.get("persistent") == "data"
    
    def test_load_existing_corrupted_file(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        save_file = tmp_path / "autosave.enc"
        save_file.write_bytes(b"corrupted data that is not valid fernet")
        mgr = save_manager.SaveManager(enabled=False)
        assert mgr._data == {}


class TestGetSaveKey:
    """Test _get_save_key function."""
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path, monkeypatch):
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        monkeypatch.setenv("AETHERIUS_KEY_ROTATE", "never")
        import importlib
        from jarvis.classes import save_manager
        importlib.reload(save_manager)
        return tmp_path, save_manager
    
    def test_get_save_key_creates_key(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        key = save_manager._get_save_key()
        assert len(key) == 44
    
    def test_get_save_key_consistent(self, temp_data_dir):
        tmp_path, save_manager = temp_data_dir
        key1 = save_manager._get_save_key()
        key2 = save_manager._get_save_key()
        assert key1 == key2
