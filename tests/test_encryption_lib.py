"""Tests for jarvis/encryption_lib.py standalone encryption library."""

import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
from cryptography.fernet import Fernet, InvalidToken


class TestGenerateKey:
    """Tests for key generation."""
    
    def test_generate_key_returns_bytes(self):
        from jarvis.encryption_lib import generate_key
        key = generate_key()
        assert isinstance(key, bytes)
        assert len(key) == 44
    
    def test_generate_key_is_valid_fernet(self):
        from jarvis.encryption_lib import generate_key
        key = generate_key()
        fernet = Fernet(key)
        assert fernet.encrypt(b"test") is not None


class TestEncryptDecrypt:
    """Tests for encrypt/decrypt functions."""
    
    def test_encrypt_decrypt_roundtrip(self):
        from jarvis.encryption_lib import EncryptionManager, generate_key
        key = generate_key()
        mgr = EncryptionManager(key=key)
        original = b"secret data"
        encrypted = mgr.encrypt(original)
        decrypted = mgr.decrypt(encrypted)
        assert decrypted == original
    
    def test_encrypt_produces_different_ciphertext(self):
        from jarvis.encryption_lib import EncryptionManager, generate_key
        key = generate_key()
        mgr = EncryptionManager(key=key)
        data = b"test data"
        enc1 = mgr.encrypt(data)
        enc2 = mgr.encrypt(data)
        assert enc1 != enc2
    
    def test_decrypt_with_wrong_key_fails(self):
        from jarvis.encryption_lib import EncryptionManager, generate_key
        key1 = generate_key()
        key2 = generate_key()
        mgr1 = EncryptionManager(key=key1)
        mgr2 = EncryptionManager(key=key2)
        encrypted = mgr1.encrypt(b"secret")
        with pytest.raises(InvalidToken):
            mgr2.decrypt(encrypted)


class TestEncryptionManager:
    """Tests for EncryptionManager class."""
    
    def test_encrypt_json_roundtrip(self):
        from jarvis.encryption_lib import EncryptionManager, generate_key
        key = generate_key()
        mgr = EncryptionManager(key=key)
        obj = {"user": "alice", "score": 100}
        encrypted = mgr.encrypt_json(obj)
        decrypted = mgr.decrypt_json(encrypted)
        assert decrypted == obj
    
    def test_encrypt_file_creates_encrypted_file(self):
        from jarvis.encryption_lib import EncryptionManager, generate_key
        key = generate_key()
        mgr = EncryptionManager(key=key)
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "test.txt"
            src.write_text("hello world")
            dst = mgr.encrypt_file(src)
            assert dst.exists()
            assert dst.suffix == ".enc"
            assert dst.read_bytes() != b"hello world"
    
    def test_decrypt_file_restores_content(self):
        from jarvis.encryption_lib import EncryptionManager, generate_key
        key = generate_key()
        mgr = EncryptionManager(key=key)
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "test.txt"
            src.write_text("secret content")
            enc_path = mgr.encrypt_file(src)
            dec_path = Path(tmpdir) / "decrypted.txt"
            mgr.decrypt_file(enc_path, dec_path)
            assert dec_path.read_text() == "secret content"


class TestLoadKey:
    """Tests for key loading."""
    
    def test_load_key_returns_none_if_missing(self):
        from jarvis.encryption_lib import load_key
        result = load_key(Path("/nonexistent/path/key"))
        assert result is None
    
    def test_load_key_reads_existing_file(self):
        from jarvis.encryption_lib import load_key, generate_key
        key = generate_key()
        with tempfile.TemporaryDirectory() as tmpdir:
            keyfile = Path(tmpdir) / "test.key"
            keyfile.write_bytes(key)
            loaded = load_key(keyfile)
            assert loaded == key


class TestModuleLevelAPI:
    """Tests for module-level encrypt/decrypt with key_manager integration."""
    
    def test_encrypt_decrypt_module_level(self):
        from jarvis.encryption_lib import encrypt, decrypt, refresh_key
        refresh_key()
        original = b"module level test"
        encrypted = encrypt(original)
        decrypted = decrypt(encrypted)
        assert decrypted == original
    
    def test_refresh_key_clears_cache(self):
        from jarvis import encryption_lib
        encryption_lib._cached_fernet = "dummy"
        encryption_lib.refresh_key()
        assert encryption_lib._cached_fernet is None
    
    def test_rotation_callback_registered(self):
        from jarvis.classes.key_manager import _rotation_callbacks
        from jarvis.encryption_lib import _on_key_rotated
        assert _on_key_rotated in _rotation_callbacks
    
    def test_rotation_callback_clears_fernet(self):
        from jarvis import encryption_lib
        encryption_lib._cached_fernet = "test"
        encryption_lib._on_key_rotated()
        assert encryption_lib._cached_fernet is None
    
    def test_key_rotate_triggers_callback_integration(self):
        """Integration test: key_rotate clears encryption_lib cache."""
        from jarvis import encryption_lib
        from jarvis.classes import key_manager
        encryption_lib.refresh_key()
        encryption_lib._get_fernet()
        assert encryption_lib._cached_fernet is not None
        key_manager.key_rotate()
        assert encryption_lib._cached_fernet is None
    
    def test_encrypt_works_after_rotation(self):
        """Full integration: encrypt works after key rotation."""
        from jarvis.encryption_lib import encrypt, decrypt, refresh_key
        from jarvis.classes.key_manager import key_rotate
        refresh_key()
        original = b"test after rotation"
        key_rotate()
        encrypted = encrypt(original)
        decrypted = decrypt(encrypted)
        assert decrypted == original
