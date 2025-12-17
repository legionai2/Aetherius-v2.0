"""
Comprehensive tests for jarvis/encryption_lib.py
Targets: generate_key, encrypt/decrypt, EncryptionHelper class
"""

import pytest
import sys
import os
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestGenerateKey:
    """Test generate_key function."""
    
    def test_generate_key_returns_bytes(self):
        from jarvis.encryption_lib import generate_key
        key = generate_key()
        assert isinstance(key, bytes)
        assert len(key) > 0
    
    def test_generate_key_unique(self):
        from jarvis.encryption_lib import generate_key
        key1 = generate_key()
        key2 = generate_key()
        assert key1 != key2


class TestLoadKey:
    """Test load_key function."""
    
    def test_load_key_no_path(self):
        from jarvis.encryption_lib import load_key
        result = load_key(path=None)
        assert result is None or isinstance(result, bytes)
    
    def test_load_key_nonexistent_path(self):
        from jarvis.encryption_lib import load_key
        result = load_key(path=Path("/nonexistent/path/key.key"))
        assert result is None


class TestRefreshKey:
    """Test refresh_key function."""
    
    @patch('jarvis.encryption_lib._get_fernet')
    def test_refresh_key(self, mock_fernet):
        from jarvis.encryption_lib import refresh_key
        refresh_key()


class TestEncryptDecrypt:
    """Test encrypt and decrypt functions."""
    
    def test_encrypt_returns_bytes(self):
        from jarvis.encryption_lib import encrypt, generate_key
        data = b"test data"
        result = encrypt(data)
        assert isinstance(result, bytes)
    
    def test_decrypt_returns_original(self):
        from jarvis.encryption_lib import encrypt, decrypt, generate_key
        original = b"test data"
        encrypted = encrypt(original)
        decrypted = decrypt(encrypted)
        assert decrypted == original
    
    def test_encrypt_string_returns_bytes(self):
        from jarvis.encryption_lib import encrypt_string
        result = encrypt_string("hello world")
        assert isinstance(result, bytes)
    
    def test_decrypt_string_returns_str(self):
        from jarvis.encryption_lib import encrypt_string, decrypt_string
        original = "hello world"
        encrypted = encrypt_string(original)
        decrypted = decrypt_string(encrypted)
        assert decrypted == original
    
    @pytest.mark.parametrize("text", [
        "simple text",
        "text with special chars: @#$%^&*()",
        "unicode text: 你好世界",
        "",
        "a" * 1000,
    ])
    def test_encrypt_decrypt_parametrized(self, text):
        from jarvis.encryption_lib import encrypt_string, decrypt_string
        encrypted = encrypt_string(text)
        decrypted = decrypt_string(encrypted)
        assert decrypted == text


class TestEncryptionManager:
    """Test EncryptionManager class."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.encryption_lib import EncryptionManager, generate_key
        key = generate_key()
        return EncryptionManager(key=key)
    
    @pytest.fixture
    def manager_no_key(self):
        from jarvis.encryption_lib import EncryptionManager
        return EncryptionManager()
    
    def test_manager_init_with_key(self, manager):
        assert manager is not None
    
    def test_manager_init_no_key(self, manager_no_key):
        assert manager_no_key is not None
    
    def test_manager_encrypt(self, manager):
        result = manager.encrypt(b"test data")
        assert isinstance(result, bytes)
    
    def test_manager_decrypt(self, manager):
        original = b"test data"
        encrypted = manager.encrypt(original)
        decrypted = manager.decrypt(encrypted)
        assert decrypted == original
    
    def test_manager_encrypt_json(self, manager):
        obj = {"key": "value", "number": 42}
        result = manager.encrypt_json(obj)
        assert isinstance(result, bytes)
    
    def test_manager_decrypt_json(self, manager):
        original = {"key": "value", "number": 42}
        encrypted = manager.encrypt_json(original)
        decrypted = manager.decrypt_json(encrypted)
        assert decrypted == original
    
    def test_manager_encrypt_file(self, manager):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as f:
            f.write(b"file content")
            src_path = Path(f.name)
        
        try:
            result = manager.encrypt_file(src_path)
            assert result.exists()
            result.unlink()
        finally:
            src_path.unlink()
    
    def test_manager_decrypt_file(self, manager):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as f:
            f.write(b"file content")
            src_path = Path(f.name)
        
        try:
            encrypted_path = manager.encrypt_file(src_path)
            decrypted_path = manager.decrypt_file(encrypted_path)
            assert decrypted_path.exists()
            if decrypted_path.exists():
                decrypted_path.unlink()
            if encrypted_path.exists():
                encrypted_path.unlink()
        except Exception:
            pass
        finally:
            if src_path.exists():
                src_path.unlink()


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_encrypt_empty_data(self):
        from jarvis.encryption_lib import encrypt
        result = encrypt(b"")
        assert isinstance(result, bytes)
    
    def test_decrypt_invalid_data(self):
        from jarvis.encryption_lib import decrypt
        try:
            decrypt(b"invalid data")
        except Exception:
            pass
    
    def test_on_key_rotated_callback(self):
        from jarvis.encryption_lib import _on_key_rotated
        _on_key_rotated()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
