"""
Comprehensive tests for jarvis/classes/aura.py
Targets: AURA class
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestAuraImport:
    """Test aura module imports."""
    
    def test_aura_import(self):
        from jarvis.classes import aura
        assert aura is not None
    
    def test_aura_class_import(self):
        from jarvis.classes.aura import AURA
        assert AURA is not None


class TestAuraInit:
    """Test AURA initialization."""
    
    def test_init_no_persist(self):
        from jarvis.classes.aura import AURA
        a = AURA(persist=False)
        assert a.context_history == []
        assert a.persist is False
    
    def test_init_has_preferences(self):
        from jarvis.classes.aura import AURA
        a = AURA(persist=False)
        assert 'theme' in a.user_preferences
        assert 'formality' in a.user_preferences


class TestSetUsername:
    """Test set_username method."""
    
    def test_set_username(self):
        from jarvis.classes.aura import AURA
        a = AURA(persist=False)
        result = a.set_username("TestUser")
        assert "TestUser" in result
        assert a.user_preferences['username'] == "TestUser"


class TestGetUsername:
    """Test get_username method."""
    
    def test_get_username_default(self):
        from jarvis.classes.aura import AURA
        a = AURA(persist=False)
        result = a.get_username()
        assert isinstance(result, str)


class TestPreferences:
    """Test preference methods."""
    
    def test_load_preferences(self):
        from jarvis.classes.aura import AURA
        a = AURA(persist=False)
        prefs = a._load_preferences()
        assert isinstance(prefs, dict)
        assert 'theme' in prefs


class TestContextHistory:
    """Test context history management."""
    
    def test_empty_context(self):
        from jarvis.classes.aura import AURA
        a = AURA(persist=False)
        assert a.context_history == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
