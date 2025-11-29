"""
Multi-Language Support (i18n) for Aetherius.
Phase 1: Spanish, French, German
Phase 2: Chinese, Japanese (placeholders)
"""

import json
from typing import Dict, Optional
from pathlib import Path


class I18nManager:
    """
    Internationalization manager for multi-language support.
    Loads translations from locale/ directory.
    """
    
    SUPPORTED_LANGUAGES = {
        "en": "English",
        "es": "Español",
        "fr": "Français", 
        "de": "Deutsch",
        "zh": "中文",      # Phase 2
        "ja": "日本語",    # Phase 2
    }
    
    def __init__(self, locale_dir: str = "locale", default_lang: str = "en"):
        self.locale_dir = Path(locale_dir)
        self.default_lang = default_lang
        self.current_lang = default_lang
        self.translations: Dict[str, Dict[str, str]] = {}
        self._load_translations()
    
    def _load_translations(self) -> None:
        """Load all available translation files."""
        self.translations["en"] = self._get_english_strings()
        
        for lang in ["es", "fr", "de"]:
            lang_file = self.locale_dir / lang / "messages.json"
            if lang_file.exists():
                with open(lang_file) as f:
                    self.translations[lang] = json.load(f)
    
    def _get_english_strings(self) -> Dict[str, str]:
        """Base English strings."""
        return {
            "welcome": "Welcome to Aetherius",
            "goodbye": "Goodbye! Stay productive.",
            "help": "How can I help you?",
            "error": "An error occurred",
            "success": "Operation completed successfully",
            "loading": "Loading...",
            "settings": "Settings",
            "language": "Language",
        }
    
    def set_language(self, lang_code: str) -> bool:
        """Set current language."""
        if lang_code in self.SUPPORTED_LANGUAGES:
            self.current_lang = lang_code
            return True
        return False
    
    def t(self, key: str, **kwargs) -> str:
        """
        Translate a key to current language.
        Falls back to English if not found.
        """
        translations = self.translations.get(self.current_lang, {})
        text = translations.get(key) or self.translations["en"].get(key, key)
        
        if kwargs:
            try:
                text = text.format(**kwargs)
            except KeyError:
                pass
        return text
    
    def get_available_languages(self) -> Dict[str, str]:
        """Get list of available languages."""
        return {
            code: name for code, name in self.SUPPORTED_LANGUAGES.items()
            if code in self.translations or code == "en"
        }
