"""
Comprehensive tests for jarvis/classes/clipboard.py
Targets: ClipboardManager, SENSITIVITY_PATTERNS
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from cryptography.fernet import Fernet


class TestClipboardImport:
    """Test clipboard module imports."""
    
    def test_clipboard_import(self):
        from jarvis.classes import clipboard
        assert clipboard is not None
    
    def test_clipboard_manager_import(self):
        from jarvis.classes.clipboard import ClipboardManager
        assert ClipboardManager is not None
    
    def test_sensitivity_patterns_import(self):
        from jarvis.classes.clipboard import SENSITIVITY_PATTERNS
        assert 'credit_card' in SENSITIVITY_PATTERNS
        assert 'email' in SENSITIVITY_PATTERNS


class TestClipboardManagerInit:
    """Test ClipboardManager initialization."""
    
    def test_init(self):
        from jarvis.classes.clipboard import ClipboardManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.clipboard.os.path.exists', return_value=False):
            cm = ClipboardManager(cipher)
            assert cm.clips == []
            assert cm.next_id == 1


class TestAddClip:
    """Test add_clip method."""
    
    def test_add_clip(self):
        from jarvis.classes.clipboard import ClipboardManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.clipboard.os.path.exists', return_value=False):
            with patch.object(ClipboardManager, '_save_clips'):
                cm = ClipboardManager(cipher)
                result = cm.add_clip("Test content")
                assert "saved" in result.lower()
    
    def test_add_duplicate_clip(self):
        from jarvis.classes.clipboard import ClipboardManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.clipboard.os.path.exists', return_value=False):
            with patch.object(ClipboardManager, '_save_clips'):
                cm = ClipboardManager(cipher)
                cm.add_clip("Test")
                result = cm.add_clip("Test")
                assert "Already" in result


class TestSearchHistory:
    """Test search_history method."""
    
    def test_search_history(self):
        from jarvis.classes.clipboard import ClipboardManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.clipboard.os.path.exists', return_value=False):
            with patch.object(ClipboardManager, '_save_clips'):
                cm = ClipboardManager(cipher)
                cm.add_clip("Test content")
                result = cm.search_history("Test")
                assert isinstance(result, str)


class TestCleanupExpired:
    """Test _cleanup_expired method."""
    
    def test_cleanup_empty(self):
        from jarvis.classes.clipboard import ClipboardManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.clipboard.os.path.exists', return_value=False):
            cm = ClipboardManager(cipher)
            cm._cleanup_expired()
            assert cm.clips == []


class TestSensitivityPatterns:
    """Test sensitivity pattern detection."""
    
    def test_email_pattern(self):
        import re
        from jarvis.classes.clipboard import SENSITIVITY_PATTERNS
        pattern = SENSITIVITY_PATTERNS['email']
        assert re.search(pattern, "test@example.com")
    
    def test_credit_card_pattern(self):
        import re
        from jarvis.classes.clipboard import SENSITIVITY_PATTERNS
        pattern = SENSITIVITY_PATTERNS['credit_card']
        assert re.search(pattern, "1234 5678 9012 3456")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
