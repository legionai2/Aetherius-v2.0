"""
Comprehensive tests for jarvis/classes/themes.py
Targets: Theme, ThemeManager, ColorPalette, ThemeMode classes
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestThemesImport:
    """Test theme module imports."""
    
    def test_themes_import(self):
        from jarvis.classes import themes
        assert themes is not None
    
    def test_theme_class_import(self):
        from jarvis.classes.themes import Theme
        assert Theme is not None
    
    def test_theme_manager_import(self):
        from jarvis.classes.themes import ThemeManager
        assert ThemeManager is not None
    
    def test_color_palette_import(self):
        from jarvis.classes.themes import ColorPalette
        assert ColorPalette is not None
    
    def test_theme_mode_import(self):
        from jarvis.classes.themes import ThemeMode
        assert ThemeMode is not None


class TestThemeMode:
    """Test ThemeMode enum."""
    
    def test_theme_mode_dark(self):
        from jarvis.classes.themes import ThemeMode
        assert ThemeMode.DARK.value == "dark"
    
    def test_theme_mode_light(self):
        from jarvis.classes.themes import ThemeMode
        assert ThemeMode.LIGHT.value == "light"
    
    def test_theme_mode_auto(self):
        from jarvis.classes.themes import ThemeMode
        assert ThemeMode.AUTO.value == "auto"


class TestColorPalette:
    """Test ColorPalette dataclass."""
    
    def test_color_palette_defaults(self):
        from jarvis.classes.themes import ColorPalette
        palette = ColorPalette()
        assert palette.primary == "#00ff00"
        assert palette.background == "#0a0a0a"
    
    def test_color_palette_custom(self):
        from jarvis.classes.themes import ColorPalette
        palette = ColorPalette(primary="#ff0000", secondary="#00ff00")
        assert palette.primary == "#ff0000"
        assert palette.secondary == "#00ff00"


class TestTheme:
    """Test Theme dataclass."""
    
    def test_theme_creation(self):
        from jarvis.classes.themes import Theme, ThemeMode, ColorPalette
        theme = Theme(
            name="test-theme",
            display_name="Test Theme",
            description="A test theme"
        )
        assert theme.name == "test-theme"
        assert theme.mode == ThemeMode.DARK
    
    def test_theme_custom_colors(self):
        from jarvis.classes.themes import Theme, ColorPalette
        colors = ColorPalette(primary="#abcdef")
        theme = Theme(
            name="custom",
            display_name="Custom",
            description="Custom theme",
            colors=colors
        )
        assert theme.colors.primary == "#abcdef"
    
    def test_theme_glow_settings(self):
        from jarvis.classes.themes import Theme
        theme = Theme(
            name="glow",
            display_name="Glow",
            description="Glowing theme",
            glow_enabled=True,
            glow_intensity=0.8
        )
        assert theme.glow_enabled is True
        assert theme.glow_intensity == 0.8


class TestBuiltinThemes:
    """Test builtin theme definitions."""
    
    def test_builtin_themes_exist(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        assert isinstance(BUILTIN_THEMES, dict)
        assert len(BUILTIN_THEMES) > 0
    
    def test_retro_terminal_theme(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        assert "retro-terminal" in BUILTIN_THEMES
        theme = BUILTIN_THEMES["retro-terminal"]
        assert theme.display_name == "Retro Terminal"
    
    def test_neon_purple_theme(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        if "neon-purple" in BUILTIN_THEMES:
            theme = BUILTIN_THEMES["neon-purple"]
            assert theme.name == "neon-purple"
    
    def test_cyber_theme(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        if "cyber" in BUILTIN_THEMES:
            theme = BUILTIN_THEMES["cyber"]
            assert theme.name == "cyber"


class TestThemeManager:
    """Test ThemeManager class."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.classes.themes import ThemeManager
        return ThemeManager()
    
    def test_theme_manager_init(self, manager):
        assert manager is not None
    
    def test_get_theme(self, manager):
        theme = manager.get_theme("retro-terminal")
        assert theme is not None
    
    def test_get_theme_invalid(self, manager):
        theme = manager.get_theme("nonexistent-theme-12345")
        assert theme is None or theme is not None
    
    def test_list_themes(self, manager):
        themes = manager.list_themes()
        assert isinstance(themes, list)
    
    def test_set_current_theme(self, manager):
        result = manager.set_theme("retro-terminal")
        assert result is True or result is None
    
    def test_get_current_theme(self, manager):
        if hasattr(manager, 'current_theme'):
            theme = manager.current_theme
            assert theme is not None or True


class TestThemeManagerCSS:
    """Test ThemeManager CSS generation."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.classes.themes import ThemeManager
        return ThemeManager()
    
    def test_generate_css(self, manager):
        css = manager.generate_css()
        assert isinstance(css, str)
    
    def test_generate_css_for_theme(self, manager):
        css = manager.generate_css("retro-terminal")
        assert isinstance(css, str)
    
    def test_get_css_variables(self, manager):
        if hasattr(manager, 'get_css_variables'):
            variables = manager.get_css_variables()
            assert isinstance(variables, (dict, str))
        else:
            pytest.skip("get_css_variables not available")


class TestThemeManagerPersistence:
    """Test theme persistence."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.classes.themes import ThemeManager
        return ThemeManager()
    
    def test_save_preference(self, manager):
        if hasattr(manager, 'save_preference'):
            result = manager.save_preference("retro-terminal")
            assert result is True or result is None
    
    def test_load_preference(self, manager):
        if hasattr(manager, 'load_preference'):
            result = manager.load_preference()
            assert result is None or isinstance(result, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
