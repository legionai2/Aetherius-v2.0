"""
Comprehensive tests for jarvis/classes/passwords.py
Targets: PasswordManager
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from cryptography.fernet import Fernet


class TestPasswordsImport:
    """Test passwords module imports."""
    
    def test_passwords_import(self):
        from jarvis.classes import passwords
        assert passwords is not None
    
    def test_password_manager_import(self):
        from jarvis.classes.passwords import PasswordManager
        assert PasswordManager is not None
    
    def test_constants_import(self):
        from jarvis.classes.passwords import MAX_UNLOCK_ATTEMPTS, LOCKOUT_DURATION
        assert MAX_UNLOCK_ATTEMPTS == 5
        assert LOCKOUT_DURATION == 300


class TestPasswordManagerInit:
    """Test PasswordManager initialization."""
    
    def test_init(self):
        from jarvis.classes.passwords import PasswordManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.passwords.os.path.exists', return_value=False):
            pm = PasswordManager(cipher)
            assert pm.unlocked is False
            assert pm.failed_attempts == 0


class TestMasterPassword:
    """Test master password functionality."""
    
    def test_load_master_hash_no_file(self):
        from jarvis.classes.passwords import PasswordManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.passwords.os.path.exists', return_value=False):
            pm = PasswordManager(cipher)
            assert pm.master_password_hash is None


class TestBreachCheck:
    """Test breach checking functionality."""
    
    def test_common_breached_passwords(self):
        from jarvis.classes.passwords import COMMON_BREACHED_PASSWORDS
        assert "password" in COMMON_BREACHED_PASSWORDS
        assert "123456" in COMMON_BREACHED_PASSWORDS


class TestHMAC:
    """Test HMAC functionality."""
    
    def test_compute_hmac(self):
        from jarvis.classes.passwords import PasswordManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.passwords.os.path.exists', return_value=False):
            pm = PasswordManager(cipher)
            mac = pm._compute_hmac(b"test data")
            assert isinstance(mac, bytes)
            assert len(mac) == 32


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
