"""Tests for persona flag and expanded simple mode features."""

import pytest
import os
from unittest.mock import patch, MagicMock


class TestPersonaFlag:
    """Test AETHERIUS_PERSONA feature flag."""
    
    def test_persona_enabled_default(self):
        """Persona should be enabled by default."""
        with patch.dict(os.environ, {}, clear=False):
            if 'AETHERIUS_PERSONA' in os.environ:
                del os.environ['AETHERIUS_PERSONA']
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.PERSONA_ENABLED is True
    
    def test_persona_disabled_via_env(self):
        """Persona can be disabled via environment variable."""
        with patch.dict(os.environ, {'AETHERIUS_PERSONA': 'false'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.PERSONA_ENABLED is False
    
    def test_is_persona_enabled_function(self):
        """is_persona_enabled() returns correct value."""
        from jarvis.compat import is_persona_enabled
        result = is_persona_enabled()
        assert isinstance(result, bool)
    
    def test_get_ai_style_warrior_sage(self):
        """get_ai_style returns warrior-sage when persona enabled."""
        with patch.dict(os.environ, {'AETHERIUS_PERSONA': 'true'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.get_ai_style() == "warrior-sage"
    
    def test_get_ai_style_assistant(self):
        """get_ai_style returns assistant when persona disabled."""
        with patch.dict(os.environ, {'AETHERIUS_PERSONA': 'false'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.get_ai_style() == "assistant"


class TestExpandedSimpleMode:
    """Test expanded simple mode features."""
    
    def test_beginner_guides_exist(self):
        """BEGINNER_GUIDES dictionary should have core topics."""
        from jarvis.classes.shortcuts import BEGINNER_GUIDES
        assert "tasks" in BEGINNER_GUIDES
        assert "notes" in BEGINNER_GUIDES
        assert "weather" in BEGINNER_GUIDES
        assert "quote" in BEGINNER_GUIDES
    
    def test_advanced_hidden_list(self):
        """ADVANCED_HIDDEN_IN_SIMPLE should contain OODA/tactics."""
        from jarvis.classes.shortcuts import ADVANCED_HIDDEN_IN_SIMPLE
        assert "ooda" in ADVANCED_HIDDEN_IN_SIMPLE
        assert "tactics" in ADVANCED_HIDDEN_IN_SIMPLE
        assert "pool" in ADVANCED_HIDDEN_IN_SIMPLE
    
    def test_get_beginner_guide_returns_guide(self):
        """get_beginner_guide returns guide text for valid topic."""
        with patch.dict(os.environ, {'AETHERIUS_SIMPLE_MODE': 'true'}):
            import importlib
            import jarvis.classes.shortcuts as shortcuts
            importlib.reload(shortcuts)
            guide = shortcuts.get_beginner_guide("tasks")
            if shortcuts.SIMPLE_MODE:
                assert guide is not None
                assert "add" in guide.lower()
    
    def test_is_command_hidden_ooda(self):
        """is_command_hidden returns True for OODA in simple mode."""
        with patch.dict(os.environ, {'AETHERIUS_SIMPLE_MODE': 'true'}):
            import importlib
            import jarvis.classes.shortcuts as shortcuts
            importlib.reload(shortcuts)
            if shortcuts.SIMPLE_MODE:
                assert shortcuts.is_command_hidden("ooda") is True
                assert shortcuts.is_command_hidden("tactics") is True
    
    def test_is_command_hidden_core_commands(self):
        """is_command_hidden returns False for core commands."""
        from jarvis.classes.shortcuts import is_command_hidden
        assert is_command_hidden("help") is False
        assert is_command_hidden("quote") is False


class TestTacticsWithPersonaFlag:
    """Test tactics command respects persona flag."""
    
    def test_tactics_blocked_in_simple_mode(self):
        """Tactics should be blocked in simple mode."""
        with patch.dict(os.environ, {'AETHERIUS_SIMPLE_MODE': 'true'}):
            import importlib
            import jarvis.classes.shortcuts as shortcuts
            importlib.reload(shortcuts)
            result = shortcuts.handle_shortcut("tactics")
            if shortcuts.SIMPLE_MODE:
                assert "advanced feature" in result.lower()
    
    def test_guide_command_works(self):
        """Guide command should return list of topics."""
        with patch.dict(os.environ, {'AETHERIUS_SIMPLE_MODE': 'true'}):
            import importlib
            import jarvis.classes.shortcuts as shortcuts
            importlib.reload(shortcuts)
            result = shortcuts.handle_shortcut("guide")
            assert result is not None
            assert "tasks" in result.lower()
    
    def test_guide_topic_returns_help(self):
        """Guide <topic> should return topic-specific help."""
        with patch.dict(os.environ, {'AETHERIUS_SIMPLE_MODE': 'true'}):
            import importlib
            import jarvis.classes.shortcuts as shortcuts
            importlib.reload(shortcuts)
            result = shortcuts.handle_shortcut("guide tasks")
            if shortcuts.SIMPLE_MODE:
                assert result is not None
