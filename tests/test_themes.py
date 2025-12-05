"""
Tests for UI Themes (Category 4)

Tests cover:
- Theme definitions and builtin themes
- Theme manager functionality
- CSS generation
- Terminal color codes
- Custom theme creation
"""

import pytest
import os
from unittest.mock import patch


class TestColorPalette:
    """Test ColorPalette dataclass."""
    
    def test_default_values(self):
        from jarvis.classes.themes import ColorPalette
        
        palette = ColorPalette()
        assert palette.primary == "#00ff00"
        assert palette.background == "#0a0a0a"
        assert palette.error == "#ff4444"
    
    def test_custom_values(self):
        from jarvis.classes.themes import ColorPalette
        
        palette = ColorPalette(
            primary="#ff0000",
            secondary="#00ff00",
            accent="#0000ff"
        )
        assert palette.primary == "#ff0000"
        assert palette.secondary == "#00ff00"


class TestTheme:
    """Test Theme dataclass."""
    
    def test_default_theme(self):
        from jarvis.classes.themes import Theme, ThemeMode
        
        theme = Theme(
            name="test",
            display_name="Test Theme",
            description="A test theme"
        )
        assert theme.mode == ThemeMode.DARK
        assert theme.font_family == "monospace"
        assert theme.glow_enabled == True
    
    def test_theme_with_colors(self):
        from jarvis.classes.themes import Theme, ColorPalette
        
        colors = ColorPalette(primary="#ff00ff")
        theme = Theme(
            name="custom",
            display_name="Custom",
            description="Custom theme",
            colors=colors
        )
        assert theme.colors.primary == "#ff00ff"


class TestBuiltinThemes:
    """Test builtin theme definitions."""
    
    def test_retro_terminal_exists(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        
        assert "retro-terminal" in BUILTIN_THEMES
        theme = BUILTIN_THEMES["retro-terminal"]
        assert theme.scanlines == True
        assert theme.crt_effect == True
    
    def test_neon_purple_exists(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        
        assert "neon-purple" in BUILTIN_THEMES
        theme = BUILTIN_THEMES["neon-purple"]
        assert "#aa44ff" in theme.colors.primary
    
    def test_cyber_exists(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        
        assert "cyber" in BUILTIN_THEMES
        theme = BUILTIN_THEMES["cyber"]
        assert "#00ffff" in theme.colors.primary
    
    def test_matrix_exists(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        
        assert "matrix" in BUILTIN_THEMES
    
    def test_synthwave_exists(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        
        assert "synthwave" in BUILTIN_THEMES
    
    def test_high_contrast_wcag(self):
        from jarvis.classes.themes import BUILTIN_THEMES
        
        assert "high-contrast" in BUILTIN_THEMES
        theme = BUILTIN_THEMES["high-contrast"]
        assert theme.colors.primary == "#ffffff"
        assert theme.glow_enabled == False
    
    def test_light_mode_exists(self):
        from jarvis.classes.themes import BUILTIN_THEMES, ThemeMode
        
        assert "light-mode" in BUILTIN_THEMES
        theme = BUILTIN_THEMES["light-mode"]
        assert theme.mode == ThemeMode.LIGHT


class TestThemeManager:
    """Test ThemeManager functionality."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.classes.themes import ThemeManager
        return ThemeManager()
    
    def test_init_default_theme(self):
        from jarvis.classes.themes import ThemeManager
        manager = ThemeManager()
        assert manager._current_theme == "retro-terminal"
    
    def test_init_with_env(self):
        with patch.dict(os.environ, {"AETHERIUS_THEME": "cyber"}):
            from jarvis.classes.themes import ThemeManager
            manager = ThemeManager()
            assert manager._current_theme == "cyber"
    
    def test_get_theme_default(self, manager):
        theme = manager.get_theme()
        assert theme is not None
        assert theme.name == "retro-terminal"
    
    def test_get_theme_by_name(self, manager):
        theme = manager.get_theme("cyber")
        assert theme is not None
        assert theme.name == "cyber"
    
    def test_get_theme_invalid_returns_default(self, manager):
        theme = manager.get_theme("nonexistent")
        assert theme is not None
        assert theme.name == "retro-terminal"
    
    def test_set_theme_valid(self, manager):
        result = manager.set_theme("neon-purple")
        assert result == True
        assert manager._current_theme == "neon-purple"
    
    def test_set_theme_invalid(self, manager):
        result = manager.set_theme("fake-theme")
        assert result == False
        assert manager._current_theme != "fake-theme"
    
    def test_list_themes(self, manager):
        themes = manager.list_themes()
        assert len(themes) >= 8
        assert all("name" in t for t in themes)
        assert all("display_name" in t for t in themes)
    
    def test_list_themes_builtin_only(self, manager):
        themes = manager.list_themes(include_custom=False)
        assert all(t["builtin"] for t in themes)
    
    def test_rotate_theme(self, manager):
        original = manager._current_theme
        new_theme = manager.rotate_theme()
        assert new_theme != original
        assert manager._current_theme == new_theme
    
    def test_get_current_theme_name(self, manager):
        name = manager.get_current_theme_name()
        assert name == "retro-terminal"


class TestCustomThemes:
    """Test custom theme creation."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.classes.themes import ThemeManager
        return ThemeManager()
    
    def test_create_custom_theme(self, manager):
        result = manager.create_custom_theme(
            name="my-theme",
            base_theme="retro-terminal",
            overrides={"display_name": "My Custom Theme"}
        )
        assert result == True
        assert "my-theme" in manager._custom_themes
    
    def test_create_custom_theme_with_colors(self, manager):
        result = manager.create_custom_theme(
            name="color-theme",
            base_theme="cyber",
            overrides={
                "colors": {
                    "primary": "#ff0000",
                    "secondary": "#00ff00"
                }
            }
        )
        assert result == True
        theme = manager._custom_themes["color-theme"]
        assert theme.colors.primary == "#ff0000"
    
    def test_create_custom_theme_invalid_base(self, manager):
        result = manager.create_custom_theme(
            name="invalid",
            base_theme="nonexistent"
        )
        assert result == False
    
    def test_delete_custom_theme(self, manager):
        manager.create_custom_theme("deletable", "cyber")
        result = manager.delete_custom_theme("deletable")
        assert result == True
        assert "deletable" not in manager._custom_themes
    
    def test_delete_nonexistent_theme(self, manager):
        result = manager.delete_custom_theme("fake")
        assert result == False
    
    def test_delete_current_theme_resets(self, manager):
        manager.create_custom_theme("current", "cyber")
        manager.set_theme("current")
        manager.delete_custom_theme("current")
        assert manager._current_theme == "retro-terminal"


class TestCSSGeneration:
    """Test CSS generation."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.classes.themes import ThemeManager
        return ThemeManager()
    
    def test_generate_css_basic(self, manager):
        css = manager.generate_css("retro-terminal")
        assert ":root" in css
        assert "--primary" in css
        assert "background-color" in css
    
    def test_generate_css_glow(self, manager):
        css = manager.generate_css("neon-purple")
        assert ".glow" in css
        assert "text-shadow" in css
    
    def test_generate_css_scanlines(self, manager):
        css = manager.generate_css("retro-terminal")
        assert ".scanlines" in css
        assert "repeating-linear-gradient" in css
    
    def test_generate_css_crt(self, manager):
        css = manager.generate_css("retro-terminal")
        assert ".crt" in css
        assert "border-radius" in css
    
    def test_generate_css_no_glow(self, manager):
        css = manager.generate_css("high-contrast")
        assert ".glow" not in css
    
    def test_generate_css_invalid_theme(self, manager):
        css = manager.generate_css("nonexistent")
        assert ":root" in css


class TestTerminalColors:
    """Test terminal color generation."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.classes.themes import ThemeManager
        return ThemeManager()
    
    def test_get_terminal_colors(self, manager):
        colors = manager.get_terminal_colors("retro-terminal")
        assert "primary" in colors
        assert "reset" in colors
        assert "\033[" in colors["primary"]
    
    def test_hex_to_ansi(self, manager):
        ansi = manager._hex_to_ansi("#ff0000")
        assert ansi == "\033[38;2;255;0;0m"
    
    def test_hex_to_ansi_with_hash(self, manager):
        ansi = manager._hex_to_ansi("#00ff00")
        assert "38;2;0;255;0" in ansi
    
    def test_get_terminal_colors_invalid(self, manager):
        colors = manager.get_terminal_colors("nonexistent")
        assert "primary" in colors


class TestThemeMode:
    """Test ThemeMode enum."""
    
    def test_theme_modes(self):
        from jarvis.classes.themes import ThemeMode
        
        assert ThemeMode.DARK.value == "dark"
        assert ThemeMode.LIGHT.value == "light"
        assert ThemeMode.AUTO.value == "auto"


class TestGlobalGetter:
    """Test global theme manager getter."""
    
    def test_get_theme_manager(self):
        from jarvis.classes.themes import get_theme_manager
        m1 = get_theme_manager()
        m2 = get_theme_manager()
        assert m1 is m2
