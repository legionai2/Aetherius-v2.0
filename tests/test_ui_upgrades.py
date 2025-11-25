"""
Tests for UI Upgrades Phase (v1.4.2)
- Jarvis → Aetherius wipe
- Tron theme CSS
- AURA layout suggestions
- Onboarding and accessibility
- Grok 4 integration
"""

import pytest
import os
from cryptography.fernet import Fernet
from jarvis.classes.aura import AURA, Aether
from jarvis.utils import GROK_MODEL, MEMORY_FILE


class TestJarvisWipe:
    """Test Jarvis → Aetherius global replacement."""
    
    def test_aether_alias_exists(self):
        """Test Aether is an alias for AURA."""
        assert Aether is AURA
        
    def test_aether_instantiation(self):
        """Test Aether can be instantiated."""
        aether = Aether()
        assert isinstance(aether, AURA)
    
    def test_memory_file_backwards_compat(self):
        """Test memory file supports backwards compatibility."""
        from jarvis.utils import MEMORY_FILE_NEW, MEMORY_FILE_LEGACY
        # New file uses aetherius naming
        assert "aetherius" in MEMORY_FILE_NEW.lower()
        # Legacy file still supported
        assert "jarvis" in MEMORY_FILE_LEGACY.lower()


class TestGrok4Integration:
    """Test Grok 4 API integration."""
    
    def test_grok_model_default(self):
        """Test default Grok model is Grok 4."""
        # GROK_MODEL defaults to grok-4 unless overridden by env
        assert GROK_MODEL == os.getenv("GROK_MODEL", "grok-4")
    
    def test_grok_model_configurable(self):
        """Test Grok model is configurable via environment."""
        # Just verify the variable exists and is a string
        assert isinstance(GROK_MODEL, str)
        assert len(GROK_MODEL) > 0


class TestAURALayoutSuggestions:
    """Test AURA layout suggestions for UI."""
    
    @pytest.fixture
    def aura(self):
        """Create AURA instance."""
        return AURA()
    
    def test_layout_suggestions_returns_list(self, aura):
        """Test get_layout_suggestions returns a list."""
        suggestions = aura.get_layout_suggestions()
        assert isinstance(suggestions, list)
    
    def test_layout_suggestions_with_tasks(self, aura):
        """Test layout suggestions with high-priority tasks."""
        tasks = [
            {"description": "Urgent task", "priority": "high", "completed": False},
            {"description": "Low task", "priority": "low", "completed": False}
        ]
        
        suggestions = aura.get_layout_suggestions(tasks=tasks)
        
        assert len(suggestions) > 0
        # Should suggest pinning tasks
        task_suggestion = [s for s in suggestions if 'task' in s.get('selector', '').lower()]
        assert len(task_suggestion) > 0
    
    def test_layout_suggestions_with_habits(self, aura):
        """Test layout suggestions with active streaks."""
        habits = [
            {"name": "Exercise", "streak": 7},
            {"name": "Reading", "streak": 5}
        ]
        
        suggestions = aura.get_layout_suggestions(habits=habits)
        
        assert len(suggestions) > 0
        # Should suggest highlighting habits
        habit_suggestion = [s for s in suggestions if 'habit' in s.get('selector', '').lower()]
        assert len(habit_suggestion) > 0
    
    def test_layout_suggestions_context_based(self, aura):
        """Test layout suggestions based on context history."""
        # Add weather-related context
        aura.add_context("What's the weather today?")
        aura.add_context("Check weather forecast")
        aura.add_context("Weather for tomorrow")
        
        suggestions = aura.get_layout_suggestions()
        
        # Should suggest pinning weather
        weather_suggestion = [s for s in suggestions if 'weather' in s.get('selector', '').lower()]
        assert len(weather_suggestion) > 0
    
    def test_layout_suggestion_structure(self, aura):
        """Test layout suggestion has correct structure."""
        suggestions = aura.get_layout_suggestions()
        
        for suggestion in suggestions:
            assert 'selector' in suggestion
            assert 'action' in suggestion
            assert 'priority' in suggestion
            assert suggestion['action'] in ['pin', 'highlight', 'none']
    
    def test_layout_suggestions_sorted_by_priority(self, aura):
        """Test suggestions are sorted by priority."""
        tasks = [{"description": "Task", "priority": "high", "completed": False}]
        habits = [{"name": "Habit", "streak": 5}]
        
        suggestions = aura.get_layout_suggestions(tasks=tasks, habits=habits)
        
        priorities = [s.get('priority', 99) for s in suggestions]
        assert priorities == sorted(priorities)


class TestThemeCSS:
    """Test theme CSS files."""
    
    def test_theme_css_exists(self):
        """Test theme.css file exists."""
        assert os.path.exists("static/css/theme.css")
    
    def test_theme_css_has_cyber_styles(self):
        """Test theme.css contains Cyber (cyan) theme styles."""
        with open("static/css/theme.css", "r") as f:
            content = f.read()
        
        assert "--cyber-primary" in content
        assert "theme-cyber" in content
        assert "glow" in content.lower()
    
    def test_theme_css_has_amethyst_styles(self):
        """Test theme.css contains Amethyst (purple) theme styles."""
        with open("static/css/theme.css", "r") as f:
            content = f.read()
        
        assert "--amethyst-primary" in content
        assert "#a020f0" in content  # Violet hex color
        assert "theme-purple" in content or "theme-amethyst" in content
        assert "--amethyst-glow" in content
    
    def test_theme_css_has_amber_styles(self):
        """Test theme.css contains Amber (retro) theme styles."""
        with open("static/css/theme.css", "r") as f:
            content = f.read()
        
        assert "--amber-primary" in content
        assert "theme-amber" in content
    
    def test_theme_css_has_accessibility(self):
        """Test theme.css contains accessibility features."""
        with open("static/css/theme.css", "r") as f:
            content = f.read()
        
        assert "prefers-reduced-motion" in content
        assert "dyslexia" in content.lower()
        assert "OpenDyslexic" in content
    
    def test_theme_css_has_backwards_compat(self):
        """Test theme.css maintains Tron variable aliases for backwards compatibility."""
        with open("static/css/theme.css", "r") as f:
            content = f.read()
        
        assert "--tron-cyan" in content
        assert "--tron-glow" in content


class TestUIJavaScript:
    """Test UI JavaScript file."""
    
    def test_ui_js_exists(self):
        """Test ui.js file exists."""
        assert os.path.exists("static/js/ui.js")
    
    def test_ui_js_has_theme_toggle(self):
        """Test ui.js contains theme toggle functionality."""
        with open("static/js/ui.js", "r") as f:
            content = f.read()
        
        assert "theme" in content.lower()
        assert "toggle" in content.lower()
        assert "localStorage" in content
    
    def test_ui_js_has_purple_theme(self):
        """Test ui.js includes purple/amethyst theme option."""
        with open("static/js/ui.js", "r") as f:
            content = f.read()
        
        assert "'purple'" in content
        assert "Amethyst" in content
    
    def test_ui_js_has_all_themes(self):
        """Test ui.js includes all four themes."""
        with open("static/js/ui.js", "r") as f:
            content = f.read()
        
        assert "'cyber'" in content
        assert "'purple'" in content
        assert "'amber'" in content
        assert "'dark'" in content
    
    def test_ui_js_has_onboarding(self):
        """Test ui.js contains onboarding tour."""
        with open("static/js/ui.js", "r") as f:
            content = f.read()
        
        assert "onboarding" in content.lower()
        assert "steps" in content
    
    def test_ui_js_has_aether_alias(self):
        """Test ui.js exposes Aether as global alias."""
        with open("static/js/ui.js", "r") as f:
            content = f.read()
        
        assert "Aether" in content
        assert "window.Aether" in content or "Aether =" in content


class TestBackwardsCompatibility:
    """Test backwards compatibility with legacy naming."""
    
    def test_css_has_legacy_classes(self):
        """Test CSS maintains legacy jarvis-card class."""
        with open("static/styles/offline-fallback.css", "r") as f:
            content = f.read()
        
        # Should have both new and legacy class names
        assert "aetherius-card" in content
        assert "jarvis-card" in content  # Legacy support
    
    def test_env_var_backwards_compat(self):
        """Test environment variables support legacy naming."""
        # Import app to check AUTH_USERNAME logic
        # The app.py should accept both AETHERIUS_* and JARVIS_* env vars
        import app
        
        # Just verify app module loads (credentials check happens at import)
        assert hasattr(app, 'AUTH_USERNAME')


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
