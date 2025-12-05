"""
UI Themes - Customizable themes for Aetherius terminal and web interfaces.

Themes:
- Retro Terminal (amber/orange CRT)
- Neon Purple (Amethyst/cyberpunk)
- Cyber (neon cyan/blue)
- Classic (green phosphor)
- Matrix (green rain)
- Synthwave (pink/purple gradient)
"""

import os
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum

from ..logger import get_logger

logger = get_logger(__name__)


class ThemeMode(Enum):
    """Theme modes."""
    DARK = "dark"
    LIGHT = "light"
    AUTO = "auto"


@dataclass
class ColorPalette:
    """Color palette for a theme."""
    primary: str = "#00ff00"
    secondary: str = "#008000"
    accent: str = "#00ff88"
    background: str = "#0a0a0a"
    surface: str = "#1a1a1a"
    text: str = "#e0e0e0"
    text_muted: str = "#808080"
    error: str = "#ff4444"
    warning: str = "#ffaa00"
    success: str = "#44ff44"
    info: str = "#4488ff"


@dataclass
class Theme:
    """Complete theme definition."""
    name: str
    display_name: str
    description: str
    mode: ThemeMode = ThemeMode.DARK
    colors: ColorPalette = field(default_factory=ColorPalette)
    font_family: str = "monospace"
    font_size: int = 14
    glow_enabled: bool = True
    glow_intensity: float = 0.5
    scanlines: bool = False
    crt_effect: bool = False
    custom_css: str = ""


BUILTIN_THEMES: Dict[str, Theme] = {
    "retro-terminal": Theme(
        name="retro-terminal",
        display_name="Retro Terminal",
        description="Classic amber CRT terminal with scanlines",
        mode=ThemeMode.DARK,
        colors=ColorPalette(
            primary="#ffaa00",
            secondary="#cc8800",
            accent="#ffcc44",
            background="#0a0800",
            surface="#1a1400",
            text="#ffcc88",
            text_muted="#886644"
        ),
        font_family="'VT323', monospace",
        glow_enabled=True,
        glow_intensity=0.6,
        scanlines=True,
        crt_effect=True
    ),
    
    "neon-purple": Theme(
        name="neon-purple",
        display_name="Neon Purple (Amethyst)",
        description="Cyberpunk purple with neon glow effects",
        mode=ThemeMode.DARK,
        colors=ColorPalette(
            primary="#aa44ff",
            secondary="#8822cc",
            accent="#ff44ff",
            background="#0a0014",
            surface="#140020",
            text="#e0c0ff",
            text_muted="#806090"
        ),
        font_family="'Fira Code', monospace",
        glow_enabled=True,
        glow_intensity=0.8
    ),
    
    "cyber": Theme(
        name="cyber",
        display_name="Cyber",
        description="Neon cyan/blue futuristic theme",
        mode=ThemeMode.DARK,
        colors=ColorPalette(
            primary="#00ffff",
            secondary="#0088aa",
            accent="#44ffff",
            background="#001418",
            surface="#002025",
            text="#c0ffff",
            text_muted="#609090"
        ),
        font_family="'JetBrains Mono', monospace",
        glow_enabled=True,
        glow_intensity=0.7
    ),
    
    "classic-green": Theme(
        name="classic-green",
        display_name="Classic Green",
        description="Classic green phosphor terminal",
        mode=ThemeMode.DARK,
        colors=ColorPalette(
            primary="#33ff33",
            secondary="#22aa22",
            accent="#66ff66",
            background="#001400",
            surface="#002000",
            text="#88ff88",
            text_muted="#448844"
        ),
        font_family="'Courier New', monospace",
        glow_enabled=True,
        glow_intensity=0.4
    ),
    
    "matrix": Theme(
        name="matrix",
        display_name="Matrix",
        description="Digital rain green matrix theme",
        mode=ThemeMode.DARK,
        colors=ColorPalette(
            primary="#00ff41",
            secondary="#008f11",
            accent="#39ff14",
            background="#000000",
            surface="#0d0d0d",
            text="#00ff41",
            text_muted="#003b00"
        ),
        font_family="'Source Code Pro', monospace",
        glow_enabled=True,
        glow_intensity=0.9
    ),
    
    "synthwave": Theme(
        name="synthwave",
        display_name="Synthwave",
        description="80s inspired pink/purple gradient",
        mode=ThemeMode.DARK,
        colors=ColorPalette(
            primary="#ff71ce",
            secondary="#01cdfe",
            accent="#b967ff",
            background="#241b2f",
            surface="#2d2045",
            text="#f4eee0",
            text_muted="#8a7090"
        ),
        font_family="'Fira Code', monospace",
        glow_enabled=True,
        glow_intensity=0.6
    ),
    
    "high-contrast": Theme(
        name="high-contrast",
        display_name="High Contrast",
        description="WCAG AAA compliant high contrast theme",
        mode=ThemeMode.DARK,
        colors=ColorPalette(
            primary="#ffffff",
            secondary="#cccccc",
            accent="#ffff00",
            background="#000000",
            surface="#1a1a1a",
            text="#ffffff",
            text_muted="#aaaaaa"
        ),
        font_family="'Arial', sans-serif",
        font_size=16,
        glow_enabled=False
    ),
    
    "light-mode": Theme(
        name="light-mode",
        display_name="Light Mode",
        description="Clean light theme for bright environments",
        mode=ThemeMode.LIGHT,
        colors=ColorPalette(
            primary="#0066cc",
            secondary="#004499",
            accent="#0088ff",
            background="#f8f8f8",
            surface="#ffffff",
            text="#1a1a1a",
            text_muted="#666666"
        ),
        font_family="'Inter', sans-serif",
        glow_enabled=False
    ),
}


class ThemeManager:
    """
    Manages UI themes for Aetherius.
    
    Features:
    - Builtin theme selection
    - Custom theme creation
    - CSS generation for web interfaces
    - Terminal color codes for CLI
    """
    
    def __init__(self):
        self._current_theme: str = os.getenv("AETHERIUS_THEME", "retro-terminal")
        self._custom_themes: Dict[str, Theme] = {}
        self._rotation_index: int = 0
    
    def get_theme(self, name: str = None) -> Optional[Theme]:
        """Get theme by name or return current theme."""
        name = name or self._current_theme
        
        if name in BUILTIN_THEMES:
            return BUILTIN_THEMES[name]
        if name in self._custom_themes:
            return self._custom_themes[name]
        
        return BUILTIN_THEMES.get("retro-terminal")
    
    def set_theme(self, name: str) -> bool:
        """Set current theme by name."""
        if name in BUILTIN_THEMES or name in self._custom_themes:
            self._current_theme = name
            logger.info(f"[THEME] Switched to: {name}")
            return True
        return False
    
    def list_themes(self, include_custom: bool = True) -> List[Dict[str, str]]:
        """List all available themes."""
        themes = []
        
        for name, theme in BUILTIN_THEMES.items():
            themes.append({
                "name": name,
                "display_name": theme.display_name,
                "description": theme.description,
                "mode": theme.mode.value,
                "builtin": True
            })
        
        if include_custom:
            for name, theme in self._custom_themes.items():
                themes.append({
                    "name": name,
                    "display_name": theme.display_name,
                    "description": theme.description,
                    "mode": theme.mode.value,
                    "builtin": False
                })
        
        return themes
    
    def create_custom_theme(self, name: str, base_theme: str = "retro-terminal",
                           overrides: Dict[str, Any] = None) -> bool:
        """Create a custom theme based on a builtin theme."""
        base = BUILTIN_THEMES.get(base_theme)
        if not base:
            return False
        
        overrides = overrides or {}
        
        color_overrides = overrides.get("colors", {})
        new_colors = ColorPalette(
            primary=color_overrides.get("primary", base.colors.primary),
            secondary=color_overrides.get("secondary", base.colors.secondary),
            accent=color_overrides.get("accent", base.colors.accent),
            background=color_overrides.get("background", base.colors.background),
            surface=color_overrides.get("surface", base.colors.surface),
            text=color_overrides.get("text", base.colors.text),
            text_muted=color_overrides.get("text_muted", base.colors.text_muted),
        )
        
        new_theme = Theme(
            name=name,
            display_name=overrides.get("display_name", f"Custom: {name}"),
            description=overrides.get("description", f"Custom theme based on {base_theme}"),
            mode=ThemeMode(overrides.get("mode", base.mode.value)),
            colors=new_colors,
            font_family=overrides.get("font_family", base.font_family),
            font_size=overrides.get("font_size", base.font_size),
            glow_enabled=overrides.get("glow_enabled", base.glow_enabled),
            glow_intensity=overrides.get("glow_intensity", base.glow_intensity),
            scanlines=overrides.get("scanlines", base.scanlines),
            crt_effect=overrides.get("crt_effect", base.crt_effect),
        )
        
        self._custom_themes[name] = new_theme
        logger.info(f"[THEME] Created custom theme: {name}")
        return True
    
    def delete_custom_theme(self, name: str) -> bool:
        """Delete a custom theme."""
        if name in self._custom_themes:
            del self._custom_themes[name]
            if self._current_theme == name:
                self._current_theme = "retro-terminal"
            return True
        return False
    
    def rotate_theme(self) -> str:
        """Rotate to next theme in the list."""
        theme_names = list(BUILTIN_THEMES.keys())
        self._rotation_index = (self._rotation_index + 1) % len(theme_names)
        new_theme = theme_names[self._rotation_index]
        self.set_theme(new_theme)
        return new_theme
    
    def generate_css(self, theme_name: str = None) -> str:
        """Generate CSS for the theme."""
        theme = self.get_theme(theme_name)
        if not theme:
            return ""
        
        css = f"""
:root {{
    --primary: {theme.colors.primary};
    --secondary: {theme.colors.secondary};
    --accent: {theme.colors.accent};
    --background: {theme.colors.background};
    --surface: {theme.colors.surface};
    --text: {theme.colors.text};
    --text-muted: {theme.colors.text_muted};
    --error: {theme.colors.error};
    --warning: {theme.colors.warning};
    --success: {theme.colors.success};
    --info: {theme.colors.info};
    --font-family: {theme.font_family};
    --font-size: {theme.font_size}px;
    --glow-intensity: {theme.glow_intensity};
}}

body {{
    background-color: var(--background);
    color: var(--text);
    font-family: var(--font-family);
    font-size: var(--font-size);
}}
"""
        
        if theme.glow_enabled:
            css += f"""
.glow {{
    text-shadow: 0 0 {int(10 * theme.glow_intensity)}px var(--primary),
                 0 0 {int(20 * theme.glow_intensity)}px var(--primary);
}}
"""
        
        if theme.scanlines:
            css += """
.scanlines::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: repeating-linear-gradient(
        0deg,
        rgba(0, 0, 0, 0.2),
        rgba(0, 0, 0, 0.2) 1px,
        transparent 1px,
        transparent 2px
    );
    pointer-events: none;
}
"""
        
        if theme.crt_effect:
            css += """
.crt {
    border-radius: 15px;
    box-shadow: 
        inset 0 0 60px rgba(0, 0, 0, 0.4),
        0 0 30px rgba(255, 170, 0, 0.2);
}
"""
        
        if theme.custom_css:
            css += f"\n/* Custom CSS */\n{theme.custom_css}\n"
        
        return css
    
    def get_terminal_colors(self, theme_name: str = None) -> Dict[str, str]:
        """Get ANSI color codes for terminal output."""
        theme = self.get_theme(theme_name)
        if not theme:
            return {}
        
        return {
            "primary": self._hex_to_ansi(theme.colors.primary),
            "secondary": self._hex_to_ansi(theme.colors.secondary),
            "accent": self._hex_to_ansi(theme.colors.accent),
            "text": self._hex_to_ansi(theme.colors.text),
            "error": self._hex_to_ansi(theme.colors.error),
            "warning": self._hex_to_ansi(theme.colors.warning),
            "success": self._hex_to_ansi(theme.colors.success),
            "reset": "\033[0m"
        }
    
    def _hex_to_ansi(self, hex_color: str) -> str:
        """Convert hex color to ANSI escape code."""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return f"\033[38;2;{r};{g};{b}m"
    
    def get_current_theme_name(self) -> str:
        """Get current theme name."""
        return self._current_theme


GLOBAL_THEME_MANAGER: Optional[ThemeManager] = None


def get_theme_manager() -> ThemeManager:
    """Get global theme manager."""
    global GLOBAL_THEME_MANAGER
    if GLOBAL_THEME_MANAGER is None:
        GLOBAL_THEME_MANAGER = ThemeManager()
    return GLOBAL_THEME_MANAGER
