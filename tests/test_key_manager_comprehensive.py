"""
Comprehensive test suite for jarvis/classes/key_manager.py.
Target: 50+ tests, 95% coverage.
Tests key generation, storage, loading, rotation, password-derived keys, and caching.
"""

import os
import pytest
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch, MagicMock, mock_open
from datetime import datetime, timedelta
from cryptography.fernet import Fernet, InvalidToken


class TestKeyGeneration:
    """Tests for key_generate() function."""
    
    def test_generate_returns_bytes(self):
        from jarvis.classes.key_manager import key_generate
        key = key_generate()
        assert isinstance(key, bytes)
    
    def test_generate_returns_valid_fernet_key(self):
        from jarvis.classes.key_manager import key_generate
        key = key_generate()
        fernet = Fernet(key)
        assert fernet is not None
    
    def test_generate_returns_unique_keys(self):
        from jarvis.classes.key_manager import key_generate
        keys = [key_generate() for _ in range(10)]
        assert len(set(keys)) == 10
    
    def test_generate_key_length(self):
        from jarvis.classes.key_manager import key_generate
        key = key_generate()
        assert len(key) == 44


class TestKeyStore:
    """Tests for key_store() function."""
    
    def test_store_creates_file(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store
        key = key_generate()
        target = tmp_path / "test_key"
        result = key_store(key, target)
        assert result is True
        assert target.exists()
    
    def test_store_writes_correct_content(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store
        key = key_generate()
        target = tmp_path / "test_key"
        key_store(key, target)
        assert target.read_bytes() == key
    
    def test_store_creates_parent_directories(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store
        key = key_generate()
        target = tmp_path / "subdir" / "deep" / "test_key"
        result = key_store(key, target)
        assert result is True
        assert target.exists()
    
    def test_store_sets_permissions_0600(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store
        key = key_generate()
        target = tmp_path / "test_key"
        key_store(key, target)
        mode = oct(target.stat().st_mode)[-3:]
        assert mode == "600"
    
    def test_store_returns_false_on_permission_error(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store
        key = key_generate()
        with patch("pathlib.Path.write_bytes", side_effect=PermissionError("denied")):
            result = key_store(key, tmp_path / "test_key")
        assert result is False
    
    def test_store_uses_default_path_when_none(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store
        import jarvis.classes.key_manager as km
        key = key_generate()
        original_key_file = km.KEY_FILE
        try:
            km.KEY_FILE = tmp_path / "default_key"
            result = key_store(key, None)
            assert result is True
            assert (tmp_path / "default_key").exists()
            assert (tmp_path / "default_key").read_bytes() == key
        finally:
            km.KEY_FILE = original_key_file


class TestKeyLoad:
    """Tests for key_load() function."""
    
    def test_load_returns_stored_key(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_load, key_clear_cache
        key_clear_cache()
        key = key_generate()
        target = tmp_path / "test_key"
        key_store(key, target)
        loaded = key_load(target)
        assert loaded == key
    
    def test_load_returns_none_for_missing_file(self, tmp_path):
        from jarvis.classes.key_manager import key_load, key_clear_cache
        key_clear_cache()
        result = key_load(tmp_path / "nonexistent")
        assert result is None
    
    def test_load_caches_key_for_default_path(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_load, key_clear_cache
        import jarvis.classes.key_manager as km
        key_clear_cache()
        key = key_generate()
        original_key_file = km.KEY_FILE
        try:
            km.KEY_FILE = tmp_path / "cached_key"
            target = tmp_path / "cached_key"
            key_store(key, target)
            first_load = key_load()
            assert first_load == key
            assert km._cached_key == key
            second_load = key_load()
            assert second_load == key
            assert first_load == second_load
        finally:
            km.KEY_FILE = original_key_file
            key_clear_cache()
    
    def test_load_does_not_cache_custom_path(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_load, key_clear_cache
        import jarvis.classes.key_manager as km
        key_clear_cache()
        key = key_generate()
        target = tmp_path / "custom_key"
        key_store(key, target)
        first_load = key_load(target)
        assert first_load == key
        assert km._cached_key is None
        second_load = key_load(target)
        assert second_load == key
        assert km._cached_key is None
    
    def test_load_handles_read_error(self, tmp_path):
        from jarvis.classes.key_manager import key_load, key_clear_cache
        key_clear_cache()
        target = tmp_path / "test_key"
        target.write_bytes(b"dummy")
        with patch("pathlib.Path.read_bytes", side_effect=IOError("read error")):
            result = key_load(target)
        assert result is None


class TestKeyGetOrCreate:
    """Tests for key_get_or_create() function."""
    
    def test_creates_new_key_when_not_exists(self, tmp_path):
        from jarvis.classes.key_manager import key_get_or_create, key_clear_cache
        key_clear_cache()
        target = tmp_path / "new_key"
        key = key_get_or_create(target)
        assert isinstance(key, bytes)
        assert target.exists()
    
    def test_returns_existing_key(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_get_or_create, key_clear_cache
        key_clear_cache()
        original_key = key_generate()
        target = tmp_path / "existing_key"
        key_store(original_key, target)
        retrieved = key_get_or_create(target)
        assert retrieved == original_key
    
    def test_updates_meta_on_create(self, tmp_path):
        from jarvis.classes.key_manager import key_get_or_create, key_clear_cache
        key_clear_cache()
        with patch("jarvis.classes.key_manager._update_meta") as mock_meta:
            key_get_or_create(tmp_path / "meta_test")
            mock_meta.assert_called_once_with("created")


class TestKeyRotation:
    """Tests for key_rotate() and register_rotation_callback()."""
    
    def test_rotate_generates_new_key(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_rotate, key_clear_cache
        key_clear_cache()
        old_key = key_generate()
        with patch("jarvis.classes.key_manager.KEY_FILE", tmp_path / "rotate_key"):
            with patch("jarvis.classes.key_manager.KEY_BACKUP", tmp_path / "rotate_key.bak"):
                key_store(old_key, tmp_path / "rotate_key")
                new_key, _ = key_rotate()
                assert new_key != old_key
    
    def test_rotate_backs_up_old_key(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_rotate, key_clear_cache
        key_clear_cache()
        old_key = key_generate()
        with patch("jarvis.classes.key_manager.KEY_FILE", tmp_path / "rotate_key"):
            with patch("jarvis.classes.key_manager.KEY_BACKUP", tmp_path / "rotate_key.bak"):
                key_store(old_key, tmp_path / "rotate_key")
                key_rotate()
                assert (tmp_path / "rotate_key.bak").exists()
                assert (tmp_path / "rotate_key.bak").read_bytes() == old_key
    
    def test_rotate_re_encrypts_data(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_rotate, key_clear_cache
        from cryptography.fernet import Fernet
        key_clear_cache()
        old_key = key_generate()
        old_fernet = Fernet(old_key)
        original_data = b"secret data"
        encrypted = old_fernet.encrypt(original_data)
        
        with patch("jarvis.classes.key_manager.KEY_FILE", tmp_path / "rotate_key"):
            with patch("jarvis.classes.key_manager.KEY_BACKUP", tmp_path / "rotate_key.bak"):
                key_store(old_key, tmp_path / "rotate_key")
                new_key, re_encrypted = key_rotate(encrypted)
                new_fernet = Fernet(new_key)
                decrypted = new_fernet.decrypt(re_encrypted)
                assert decrypted == original_data
    
    def test_rotate_returns_none_for_no_data(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_rotate, key_clear_cache
        key_clear_cache()
        with patch("jarvis.classes.key_manager.KEY_FILE", tmp_path / "rotate_key"):
            with patch("jarvis.classes.key_manager.KEY_BACKUP", tmp_path / "rotate_key.bak"):
                key_store(key_generate(), tmp_path / "rotate_key")
                _, re_encrypted = key_rotate()
                assert re_encrypted is None
    
    def test_rotate_calls_registered_callbacks(self, tmp_path):
        from jarvis.classes.key_manager import (
            key_generate, key_store, key_rotate, register_rotation_callback,
            key_clear_cache, _rotation_callbacks
        )
        key_clear_cache()
        _rotation_callbacks.clear()
        
        callback = MagicMock()
        register_rotation_callback(callback)
        
        with patch("jarvis.classes.key_manager.KEY_FILE", tmp_path / "rotate_key"):
            with patch("jarvis.classes.key_manager.KEY_BACKUP", tmp_path / "rotate_key.bak"):
                key_store(key_generate(), tmp_path / "rotate_key")
                key_rotate()
                callback.assert_called_once()
        
        _rotation_callbacks.clear()
    
    def test_rotate_handles_callback_exception(self, tmp_path):
        from jarvis.classes.key_manager import (
            key_generate, key_store, key_rotate, register_rotation_callback,
            key_clear_cache, _rotation_callbacks
        )
        key_clear_cache()
        _rotation_callbacks.clear()
        
        callback = MagicMock(side_effect=Exception("callback error"))
        register_rotation_callback(callback)
        
        with patch("jarvis.classes.key_manager.KEY_FILE", tmp_path / "rotate_key"):
            with patch("jarvis.classes.key_manager.KEY_BACKUP", tmp_path / "rotate_key.bak"):
                key_store(key_generate(), tmp_path / "rotate_key")
                new_key, _ = key_rotate()
                assert new_key is not None
        
        _rotation_callbacks.clear()
    
    def test_rotate_handles_re_encryption_failure(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_rotate, key_clear_cache
        key_clear_cache()
        
        with patch("jarvis.classes.key_manager.KEY_FILE", tmp_path / "rotate_key"):
            with patch("jarvis.classes.key_manager.KEY_BACKUP", tmp_path / "rotate_key.bak"):
                key_store(key_generate(), tmp_path / "rotate_key")
                new_key, re_encrypted = key_rotate(b"invalid encrypted data")
                assert new_key is not None
                assert re_encrypted is None


class TestKeyNeedsRotation:
    """Tests for key_needs_rotation() function."""
    
    def test_never_schedule_returns_false(self):
        from jarvis.classes.key_manager import key_needs_rotation
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "never"):
            assert key_needs_rotation() is False
    
    def test_returns_true_if_no_meta_file(self, tmp_path):
        from jarvis.classes.key_manager import key_needs_rotation
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "daily"):
            with patch("jarvis.classes.key_manager.KEY_META", tmp_path / "nonexistent"):
                assert key_needs_rotation() is True
    
    def test_daily_rotation_needed(self, tmp_path):
        from jarvis.classes.key_manager import key_needs_rotation
        meta_file = tmp_path / "meta"
        old_time = (datetime.now() - timedelta(days=2)).isoformat()
        meta_file.write_text(f"rotated:{old_time}")
        
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "daily"):
            with patch("jarvis.classes.key_manager.KEY_META", meta_file):
                assert key_needs_rotation() is True
    
    def test_daily_rotation_not_needed(self, tmp_path):
        from jarvis.classes.key_manager import key_needs_rotation
        meta_file = tmp_path / "meta"
        recent_time = (datetime.now() - timedelta(hours=1)).isoformat()
        meta_file.write_text(f"rotated:{recent_time}")
        
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "daily"):
            with patch("jarvis.classes.key_manager.KEY_META", meta_file):
                assert key_needs_rotation() is False
    
    def test_weekly_rotation_needed(self, tmp_path):
        from jarvis.classes.key_manager import key_needs_rotation
        meta_file = tmp_path / "meta"
        old_time = (datetime.now() - timedelta(weeks=2)).isoformat()
        meta_file.write_text(f"rotated:{old_time}")
        
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "weekly"):
            with patch("jarvis.classes.key_manager.KEY_META", meta_file):
                assert key_needs_rotation() is True
    
    def test_monthly_rotation_needed(self, tmp_path):
        from jarvis.classes.key_manager import key_needs_rotation
        meta_file = tmp_path / "meta"
        old_time = (datetime.now() - timedelta(days=45)).isoformat()
        meta_file.write_text(f"rotated:{old_time}")
        
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "monthly"):
            with patch("jarvis.classes.key_manager.KEY_META", meta_file):
                assert key_needs_rotation() is True
    
    def test_yearly_rotation_needed(self, tmp_path):
        from jarvis.classes.key_manager import key_needs_rotation
        meta_file = tmp_path / "meta"
        old_time = (datetime.now() - timedelta(days=400)).isoformat()
        meta_file.write_text(f"rotated:{old_time}")
        
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "yearly"):
            with patch("jarvis.classes.key_manager.KEY_META", meta_file):
                assert key_needs_rotation() is True
    
    def test_invalid_meta_format_returns_true(self, tmp_path):
        from jarvis.classes.key_manager import key_needs_rotation
        meta_file = tmp_path / "meta"
        meta_file.write_text("invalid_format")
        
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "daily"):
            with patch("jarvis.classes.key_manager.KEY_META", meta_file):
                assert key_needs_rotation() is True
    
    def test_unknown_schedule_uses_yearly_threshold(self, tmp_path):
        from jarvis.classes.key_manager import key_needs_rotation
        meta_file = tmp_path / "meta"
        old_time = (datetime.now() - timedelta(days=100)).isoformat()
        meta_file.write_text(f"rotated:{old_time}")
        
        with patch("jarvis.classes.key_manager.ROTATE_SCHEDULE", "unknown"):
            with patch("jarvis.classes.key_manager.KEY_META", meta_file):
                assert key_needs_rotation() is False


class TestKeyClearCache:
    """Tests for key_clear_cache() function."""
    
    def test_clear_cache_resets_cached_key(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_load, key_clear_cache
        key = key_generate()
        target = tmp_path / "cache_test"
        key_store(key, target)
        
        with patch("jarvis.classes.key_manager.KEY_FILE", target):
            key_load()
            key_clear_cache()
            from jarvis.classes.key_manager import _cached_key
            assert _cached_key is None


class TestUpdateMeta:
    """Tests for _update_meta() function."""
    
    def test_update_meta_writes_action_and_timestamp(self, tmp_path):
        from jarvis.classes.key_manager import _update_meta
        meta_file = tmp_path / "meta"
        
        with patch("jarvis.classes.key_manager.KEY_META", meta_file):
            _update_meta("created")
            content = meta_file.read_text()
            assert content.startswith("created:")
            assert "T" in content
    
    def test_update_meta_creates_parent_dirs(self, tmp_path):
        from jarvis.classes.key_manager import _update_meta
        meta_file = tmp_path / "subdir" / "meta"
        
        with patch("jarvis.classes.key_manager.KEY_META", meta_file):
            _update_meta("rotated")
            assert meta_file.exists()
    
    def test_update_meta_sets_permissions(self, tmp_path):
        from jarvis.classes.key_manager import _update_meta
        meta_file = tmp_path / "meta"
        
        with patch("jarvis.classes.key_manager.KEY_META", meta_file):
            _update_meta("test")
            mode = oct(meta_file.stat().st_mode)[-3:]
            assert mode == "600"
    
    def test_update_meta_handles_exception(self, tmp_path):
        from jarvis.classes.key_manager import _update_meta
        with patch("pathlib.Path.write_text", side_effect=Exception("write error")):
            _update_meta("test")


class TestDeriveKeyFromPassword:
    """Tests for derive_key_from_password() function."""
    
    def test_derive_returns_key_and_salt(self):
        from jarvis.classes.key_manager import derive_key_from_password
        key, salt = derive_key_from_password("password123")
        assert isinstance(key, bytes)
        assert isinstance(salt, bytes)
    
    def test_derive_produces_valid_fernet_key(self):
        from jarvis.classes.key_manager import derive_key_from_password
        key, _ = derive_key_from_password("password123")
        fernet = Fernet(key)
        encrypted = fernet.encrypt(b"test data")
        assert fernet.decrypt(encrypted) == b"test data"
    
    def test_derive_with_same_salt_produces_same_key(self):
        from jarvis.classes.key_manager import derive_key_from_password
        _, salt = derive_key_from_password("password123")
        key1, _ = derive_key_from_password("password123", salt)
        key2, _ = derive_key_from_password("password123", salt)
        assert key1 == key2
    
    def test_derive_with_different_salt_produces_different_key(self):
        from jarvis.classes.key_manager import derive_key_from_password
        key1, salt1 = derive_key_from_password("password123")
        key2, salt2 = derive_key_from_password("password123")
        assert key1 != key2
        assert salt1 != salt2
    
    def test_derive_with_different_password_produces_different_key(self):
        from jarvis.classes.key_manager import derive_key_from_password
        _, salt = derive_key_from_password("password123")
        key1, _ = derive_key_from_password("password123", salt)
        key2, _ = derive_key_from_password("different", salt)
        assert key1 != key2
    
    def test_derive_salt_length(self):
        from jarvis.classes.key_manager import derive_key_from_password, SALT_LENGTH
        _, salt = derive_key_from_password("password")
        assert len(salt) == SALT_LENGTH
    
    def test_derive_key_length(self):
        from jarvis.classes.key_manager import derive_key_from_password
        key, _ = derive_key_from_password("password")
        assert len(key) == 44


class TestEncryptWithPassword:
    """Tests for encrypt_with_password() function."""
    
    def test_encrypt_returns_bytes(self):
        from jarvis.classes.key_manager import encrypt_with_password
        result = encrypt_with_password(b"test data", "password")
        assert isinstance(result, bytes)
    
    def test_encrypt_includes_salt(self):
        from jarvis.classes.key_manager import encrypt_with_password, SALT_LENGTH
        result = encrypt_with_password(b"test data", "password")
        assert len(result) > SALT_LENGTH
    
    def test_encrypt_produces_different_output_each_time(self):
        from jarvis.classes.key_manager import encrypt_with_password
        result1 = encrypt_with_password(b"test data", "password")
        result2 = encrypt_with_password(b"test data", "password")
        assert result1 != result2


class TestDecryptWithPassword:
    """Tests for decrypt_with_password() function."""
    
    def test_decrypt_returns_original_data(self):
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password
        original = b"secret data"
        encrypted = encrypt_with_password(original, "password")
        decrypted = decrypt_with_password(encrypted, "password")
        assert decrypted == original
    
    def test_decrypt_raises_on_wrong_password(self):
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password
        encrypted = encrypt_with_password(b"data", "correct")
        with pytest.raises(InvalidToken):
            decrypt_with_password(encrypted, "wrong")
    
    def test_decrypt_raises_on_too_short_data(self):
        from jarvis.classes.key_manager import decrypt_with_password
        with pytest.raises(ValueError, match="too short"):
            decrypt_with_password(b"short", "password")
    
    def test_decrypt_raises_on_corrupted_data(self):
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password, SALT_LENGTH
        encrypted = encrypt_with_password(b"data", "password")
        corrupted = encrypted[:SALT_LENGTH] + b"corrupted data here"
        with pytest.raises(InvalidToken):
            decrypt_with_password(corrupted, "password")
    
    def test_encrypt_decrypt_unicode_data(self):
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password
        original = "Unicode: 中文日本語".encode('utf-8')
        encrypted = encrypt_with_password(original, "password")
        decrypted = decrypt_with_password(encrypted, "password")
        assert decrypted == original
    
    def test_encrypt_decrypt_empty_data(self):
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password
        original = b""
        encrypted = encrypt_with_password(original, "password")
        decrypted = decrypt_with_password(encrypted, "password")
        assert decrypted == original
    
    def test_encrypt_decrypt_large_data(self):
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password
        original = b"x" * 1000000
        encrypted = encrypt_with_password(original, "password")
        decrypted = decrypt_with_password(encrypted, "password")
        assert decrypted == original


class TestThreadSafety:
    """Tests for thread safety of key operations."""
    
    def test_concurrent_key_loads(self, tmp_path):
        from jarvis.classes.key_manager import key_generate, key_store, key_load, key_clear_cache
        key_clear_cache()
        key = key_generate()
        target = tmp_path / "thread_test"
        key_store(key, target)
        
        results = []
        
        def load_key():
            loaded = key_load(target)
            results.append(loaded)
        
        threads = [threading.Thread(target=load_key) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert all(r == key for r in results)
    
    def test_concurrent_key_generation(self):
        from jarvis.classes.key_manager import key_generate
        
        results = []
        
        def generate():
            results.append(key_generate())
        
        threads = [threading.Thread(target=generate) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(set(results)) == 10


class TestPBKDF2Configuration:
    """Tests for PBKDF2 configuration constants."""
    
    def test_pbkdf2_iterations_owasp_compliant(self):
        from jarvis.classes.key_manager import PBKDF2_ITERATIONS
        assert PBKDF2_ITERATIONS >= 600_000
    
    def test_salt_length_sufficient(self):
        from jarvis.classes.key_manager import SALT_LENGTH
        assert SALT_LENGTH >= 16


class TestModuleConstants:
    """Tests for module-level constants."""
    
    def test_valid_schedules_contains_expected_values(self):
        from jarvis.classes.key_manager import VALID_SCHEDULES
        assert "never" in VALID_SCHEDULES
        assert "daily" in VALID_SCHEDULES
        assert "weekly" in VALID_SCHEDULES
        assert "monthly" in VALID_SCHEDULES
        assert "yearly" in VALID_SCHEDULES
    
    def test_data_dir_is_path(self):
        from jarvis.classes.key_manager import DATA_DIR
        assert isinstance(DATA_DIR, Path)


class TestEdgeCases:
    """Edge case and error handling tests."""
    
    def test_encrypt_with_empty_password(self):
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password
        original = b"data"
        encrypted = encrypt_with_password(original, "")
        decrypted = decrypt_with_password(encrypted, "")
        assert decrypted == original
    
    def test_derive_with_special_characters_password(self):
        from jarvis.classes.key_manager import derive_key_from_password
        key, salt = derive_key_from_password("p@$$w0rd!#%^&*()")
        assert isinstance(key, bytes)
    
    def test_derive_with_unicode_password(self):
        from jarvis.classes.key_manager import derive_key_from_password
        key, salt = derive_key_from_password("密码🔑")
        assert isinstance(key, bytes)
