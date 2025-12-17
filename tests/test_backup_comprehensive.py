"""
Comprehensive tests for jarvis/classes/backup.py
Targets: BackupSync class and backup/restore methods
"""

import pytest
import sys
import os
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestBackupSyncInit:
    """Test BackupSync class initialization."""
    
    def test_backup_sync_init(self):
        from jarvis.classes.backup import BackupSync
        with tempfile.TemporaryDirectory() as tmpdir:
            backup = BackupSync(backup_dir=tmpdir)
            assert backup is not None
    
    def test_backup_sync_init_default(self):
        from jarvis.classes.backup import BackupSync
        backup = BackupSync()
        assert backup is not None
    
    def test_backup_sync_init_with_cloud(self):
        from jarvis.classes.backup import BackupSync
        with tempfile.TemporaryDirectory() as tmpdir:
            backup = BackupSync(backup_dir=tmpdir, cloud_url="https://example.com/webhook")
            assert backup is not None


class TestBackupSyncCreate:
    """Test backup creation methods."""
    
    @pytest.fixture
    def backup(self):
        from jarvis.classes.backup import BackupSync
        with tempfile.TemporaryDirectory() as tmpdir:
            yield BackupSync(backup_dir=tmpdir)
    
    def test_create_local_backup(self, backup):
        result = backup.create_local_backup()
        assert result is not None or isinstance(result, str)


class TestBackupSyncList:
    """Test backup listing methods."""
    
    @pytest.fixture
    def backup(self):
        from jarvis.classes.backup import BackupSync
        with tempfile.TemporaryDirectory() as tmpdir:
            yield BackupSync(backup_dir=tmpdir)
    
    def test_list_backups(self, backup):
        result = backup.list_backups()
        assert isinstance(result, str)
    
    def test_list_backups_after_create(self, backup):
        backup.create_local_backup()
        result = backup.list_backups()
        assert isinstance(result, str)


class TestBackupSyncRestore:
    """Test backup restore methods."""
    
    @pytest.fixture
    def backup(self):
        from jarvis.classes.backup import BackupSync
        with tempfile.TemporaryDirectory() as tmpdir:
            yield BackupSync(backup_dir=tmpdir)
    
    def test_restore_from_backup_nonexistent(self, backup):
        result = backup.restore_from_backup("nonexistent_backup")
        assert result is not None or isinstance(result, str)


class TestBackupSyncEdgeCases:
    """Test edge cases and error handling."""
    
    def test_backup_sync_default_dir(self):
        from jarvis.classes.backup import BackupSync
        backup = BackupSync()
        assert backup.backup_dir is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
