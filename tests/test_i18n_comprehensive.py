"""
Comprehensive tests for jarvis/classes/i18n.py
Targets: I18nManager
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestI18nImport:
    """Test i18n module imports."""
    
    def test_i18n_import(self):
        from jarvis.classes import i18n
        assert i18n is not None
    
    def test_i18n_manager_import(self):
        from jarvis.classes.i18n import I18nManager
        assert I18nManager is not None


class TestSupportedLanguages:
    """Test SUPPORTED_LANGUAGES."""
    
    def test_contains_english(self):
        from jarvis.classes.i18n import I18nManager
        assert 'en' in I18nManager.SUPPORTED_LANGUAGES
    
    def test_contains_spanish(self):
        from jarvis.classes.i18n import I18nManager
        assert 'es' in I18nManager.SUPPORTED_LANGUAGES
    
    def test_contains_french(self):
        from jarvis.classes.i18n import I18nManager
        assert 'fr' in I18nManager.SUPPORTED_LANGUAGES
    
    def test_contains_german(self):
        from jarvis.classes.i18n import I18nManager
        assert 'de' in I18nManager.SUPPORTED_LANGUAGES


class TestI18nManagerInit:
    """Test I18nManager initialization."""
    
    def test_init_default(self):
        from jarvis.classes.i18n import I18nManager
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = I18nManager(locale_dir=tmpdir)
            assert manager.default_lang == "en"
            assert manager.current_lang == "en"
    
    def test_init_loads_english(self):
        from jarvis.classes.i18n import I18nManager
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = I18nManager(locale_dir=tmpdir)
            assert 'en' in manager.translations


class TestSetLanguage:
    """Test set_language method."""
    
    def test_set_valid_language(self):
        from jarvis.classes.i18n import I18nManager
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = I18nManager(locale_dir=tmpdir)
            result = manager.set_language("es")
            assert result is True
            assert manager.current_lang == "es"
    
    def test_set_invalid_language(self):
        from jarvis.classes.i18n import I18nManager
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = I18nManager(locale_dir=tmpdir)
            result = manager.set_language("invalid")
            assert result is False
            assert manager.current_lang == "en"


class TestTranslate:
    """Test t method."""
    
    def test_translate_english(self):
        from jarvis.classes.i18n import I18nManager
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = I18nManager(locale_dir=tmpdir)
            result = manager.t("welcome")
            assert "Aetherius" in result
    
    def test_translate_missing_key(self):
        from jarvis.classes.i18n import I18nManager
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = I18nManager(locale_dir=tmpdir)
            result = manager.t("nonexistent_key")
            assert result == "nonexistent_key"


class TestGetEnglishStrings:
    """Test _get_english_strings method."""
    
    def test_english_strings(self):
        from jarvis.classes.i18n import I18nManager
        with tempfile.TemporaryDirectory() as tmpdir:
            manager = I18nManager(locale_dir=tmpdir)
            strings = manager._get_english_strings()
            assert 'welcome' in strings
            assert 'goodbye' in strings
            assert 'help' in strings


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
