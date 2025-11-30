"""Tests for encryption key management."""
import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch


class TestKeyGeneration:
    """Tests for key generation."""
    
    def test_key_generate_returns_bytes(self):
        """key_generate returns valid Fernet key bytes."""
        from jarvis.classes.key_manager import key_generate
        key = key_generate()
        assert isinstance(key, bytes)
        assert len(key) == 44
    
    def test_key_generate_unique(self):
        """Each key_generate call returns unique key."""
        from jarvis.classes.key_manager import key_generate
        keys = [key_generate() for _ in range(5)]
        assert len(set(keys)) == 5


class TestKeyStorage:
    """Tests for key storage with secure permissions."""
    
    def test_key_store_creates_file(self):
        """key_store creates file with key."""
        from jarvis.classes.key_manager import key_generate, key_store
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test_key"
            key = key_generate()
            assert key_store(key, path) is True
            assert path.exists()
            assert path.read_bytes() == key
    
    def test_key_store_secure_permissions(self):
        """key_store sets 0o600 permissions."""
        from jarvis.classes.key_manager import key_generate, key_store
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test_key"
            key_store(key_generate(), path)
            perms = oct(path.stat().st_mode)[-3:]
            assert perms == "600"
    
    def test_key_load_returns_stored_key(self):
        """key_load returns previously stored key."""
        from jarvis.classes.key_manager import key_generate, key_store, key_load, key_clear_cache
        key_clear_cache()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test_key"
            key = key_generate()
            key_store(key, path)
            loaded = key_load(path)
            assert loaded == key
    
    def test_key_load_missing_returns_none(self):
        """key_load returns None for missing file."""
        from jarvis.classes.key_manager import key_load, key_clear_cache
        key_clear_cache()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nonexistent"
            assert key_load(path) is None


class TestKeyGetOrCreate:
    """Tests for get-or-create pattern."""
    
    def test_key_get_or_create_creates_new(self):
        """key_get_or_create creates new key if none exists."""
        from jarvis.classes.key_manager import key_get_or_create, key_clear_cache
        key_clear_cache()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "new_key"
            key = key_get_or_create(path)
            assert isinstance(key, bytes)
            assert path.exists()
    
    def test_key_get_or_create_returns_existing(self):
        """key_get_or_create returns existing key."""
        from jarvis.classes.key_manager import key_generate, key_store, key_get_or_create, key_clear_cache
        key_clear_cache()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "existing_key"
            original = key_generate()
            key_store(original, path)
            loaded = key_get_or_create(path)
            assert loaded == original


class TestKeyRotation:
    """Tests for key rotation."""
    
    def test_key_rotate_returns_new_key(self):
        """key_rotate returns new key different from old."""
        from jarvis.classes.key_manager import key_generate, key_store, key_rotate, key_clear_cache, KEY_FILE
        key_clear_cache()
        with tempfile.TemporaryDirectory() as tmp:
            with patch('jarvis.classes.key_manager.KEY_FILE', Path(tmp) / ".master_key"):
                with patch('jarvis.classes.key_manager.KEY_BACKUP', Path(tmp) / ".master_key.bak"):
                    with patch('jarvis.classes.key_manager.KEY_META', Path(tmp) / ".key_meta"):
                        old_key = key_generate()
                        key_store(old_key, Path(tmp) / ".master_key")
                        new_key, _ = key_rotate()
                        assert new_key != old_key
    
    def test_key_rotate_reencrypts_data(self):
        """key_rotate re-encrypts data with new key."""
        from cryptography.fernet import Fernet
        from jarvis.classes.key_manager import key_generate, key_store, key_rotate, key_clear_cache
        key_clear_cache()
        with tempfile.TemporaryDirectory() as tmp:
            with patch('jarvis.classes.key_manager.KEY_FILE', Path(tmp) / ".master_key"):
                with patch('jarvis.classes.key_manager.KEY_BACKUP', Path(tmp) / ".master_key.bak"):
                    with patch('jarvis.classes.key_manager.KEY_META', Path(tmp) / ".key_meta"):
                        old_key = key_generate()
                        key_store(old_key, Path(tmp) / ".master_key")
                        old_fernet = Fernet(old_key)
                        encrypted = old_fernet.encrypt(b"secret data")
                        new_key, re_encrypted = key_rotate(encrypted)
                        new_fernet = Fernet(new_key)
                        decrypted = new_fernet.decrypt(re_encrypted)
                        assert decrypted == b"secret data"


class TestRotationSchedule:
    """Tests for rotation schedule."""
    
    def test_needs_rotation_never_returns_false(self):
        """key_needs_rotation returns False when schedule is 'never'."""
        with patch.dict(os.environ, {'AETHERIUS_KEY_ROTATE': 'never'}):
            import importlib
            import jarvis.classes.key_manager as km
            importlib.reload(km)
            assert km.key_needs_rotation() is False
    
    def test_needs_rotation_monthly_no_meta(self):
        """key_needs_rotation returns True when no metadata exists."""
        with patch.dict(os.environ, {'AETHERIUS_KEY_ROTATE': 'monthly'}):
            import importlib
            import jarvis.classes.key_manager as km
            importlib.reload(km)
            with tempfile.TemporaryDirectory() as tmp:
                with patch.object(km, 'KEY_META', Path(tmp) / "nonexistent"):
                    assert km.key_needs_rotation() is True
