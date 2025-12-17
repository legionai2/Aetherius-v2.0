"""
Comprehensive tests for jarvis/classes/keybindings.py
Targets: KeybindingsManager, SAFE_KEYS, DEFAULT_BINDINGS
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestKeybindingsImport:
    """Test keybindings module imports."""
    
    def test_keybindings_import(self):
        from jarvis.classes import keybindings
        assert keybindings is not None
    
    def test_constants_import(self):
        from jarvis.classes.keybindings import KEYBINDS_ENABLED, SAFE_KEYS, MODIFIERS
        assert isinstance(KEYBINDS_ENABLED, bool)
        assert isinstance(SAFE_KEYS, set)
        assert isinstance(MODIFIERS, set)
    
    def test_default_bindings_import(self):
        from jarvis.classes.keybindings import DEFAULT_BINDINGS
        assert isinstance(DEFAULT_BINDINGS, dict)
        assert len(DEFAULT_BINDINGS) > 0
    
    def test_reserved_shortcuts_import(self):
        from jarvis.classes.keybindings import RESERVED_BROWSER_SHORTCUTS
        assert 'ctrl+t' in RESERVED_BROWSER_SHORTCUTS
        assert 'ctrl+w' in RESERVED_BROWSER_SHORTCUTS


class TestSafeKeys:
    """Test SAFE_KEYS set."""
    
    def test_contains_letters(self):
        from jarvis.classes.keybindings import SAFE_KEYS
        for letter in 'abcdefghijklmnopqrstuvwxyz':
            assert letter in SAFE_KEYS
    
    def test_contains_numbers(self):
        from jarvis.classes.keybindings import SAFE_KEYS
        for num in '0123456789':
            assert num in SAFE_KEYS
    
    def test_contains_function_keys(self):
        from jarvis.classes.keybindings import SAFE_KEYS
        for i in range(1, 13):
            assert f'f{i}' in SAFE_KEYS


class TestModifiers:
    """Test MODIFIERS set."""
    
    def test_contains_ctrl(self):
        from jarvis.classes.keybindings import MODIFIERS
        assert 'ctrl' in MODIFIERS
    
    def test_contains_alt(self):
        from jarvis.classes.keybindings import MODIFIERS
        assert 'alt' in MODIFIERS
    
    def test_contains_shift(self):
        from jarvis.classes.keybindings import MODIFIERS
        assert 'shift' in MODIFIERS
    
    def test_contains_meta(self):
        from jarvis.classes.keybindings import MODIFIERS
        assert 'meta' in MODIFIERS


class TestDefaultBindings:
    """Test DEFAULT_BINDINGS structure."""
    
    def test_quick_chat_binding(self):
        from jarvis.classes.keybindings import DEFAULT_BINDINGS
        assert 'quick_chat' in DEFAULT_BINDINGS
        assert 'action' in DEFAULT_BINDINGS['quick_chat']
        assert 'bind' in DEFAULT_BINDINGS['quick_chat']
    
    def test_binding_has_description(self):
        from jarvis.classes.keybindings import DEFAULT_BINDINGS
        for name, binding in DEFAULT_BINDINGS.items():
            assert 'description' in binding
    
    def test_binding_has_category(self):
        from jarvis.classes.keybindings import DEFAULT_BINDINGS
        for name, binding in DEFAULT_BINDINGS.items():
            assert 'category' in binding


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
