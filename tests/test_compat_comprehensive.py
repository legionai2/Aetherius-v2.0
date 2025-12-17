"""
Comprehensive tests for jarvis/compat.py
Targets: Feature flags, compatibility utilities
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestCompatImport:
    """Test compat module imports."""
    
    def test_compat_import(self):
        from jarvis import compat
        assert compat is not None
    
    def test_flags_import(self):
        from jarvis.compat import COMPAT_MODE, ENABLE_EXPERIMENTAL, DEBUG_MODE, PERSONA_ENABLED
        assert isinstance(COMPAT_MODE, bool)
        assert isinstance(ENABLE_EXPERIMENTAL, bool)
        assert isinstance(DEBUG_MODE, bool)
        assert isinstance(PERSONA_ENABLED, bool)
    
    def test_privacy_flags_import(self):
        from jarvis.compat import FHE_ENABLED, PRIVACY_STRICT
        assert isinstance(FHE_ENABLED, bool)
        assert isinstance(PRIVACY_STRICT, bool)
    
    def test_track_import(self):
        from jarvis.compat import TRACK, VALID_TRACKS
        assert isinstance(TRACK, str)
        assert isinstance(VALID_TRACKS, tuple)


class TestCheckOptionalDep:
    """Test _check_optional_dep function."""
    
    def test_check_existing_dep(self):
        from jarvis.compat import _check_optional_dep
        assert _check_optional_dep("os") is True
    
    def test_check_nonexistent_dep(self):
        from jarvis.compat import _check_optional_dep
        assert _check_optional_dep("nonexistent_module_12345") is False


class TestDependencyFlags:
    """Test optional dependency flags."""
    
    def test_chromadb_available(self):
        from jarvis.compat import CHROMADB_AVAILABLE
        assert isinstance(CHROMADB_AVAILABLE, bool)
    
    def test_ollama_available(self):
        from jarvis.compat import OLLAMA_AVAILABLE
        assert isinstance(OLLAMA_AVAILABLE, bool)
    
    def test_github_available(self):
        from jarvis.compat import GITHUB_AVAILABLE
        assert isinstance(GITHUB_AVAILABLE, bool)


class TestUseChromadb:
    """Test use_chromadb function."""
    
    def test_use_chromadb(self):
        from jarvis.compat import use_chromadb
        result = use_chromadb()
        assert isinstance(result, bool)


class TestUseSqliteFallback:
    """Test use_sqlite_fallback function."""
    
    def test_use_sqlite_fallback(self):
        from jarvis.compat import use_sqlite_fallback
        result = use_sqlite_fallback()
        assert isinstance(result, bool)


class TestIsPersonaEnabled:
    """Test is_persona_enabled function."""
    
    def test_is_persona_enabled(self):
        from jarvis.compat import is_persona_enabled
        result = is_persona_enabled()
        assert isinstance(result, bool)


class TestGetAiStyle:
    """Test get_ai_style function."""
    
    def test_get_ai_style(self):
        from jarvis.compat import get_ai_style
        result = get_ai_style()
        assert result in ["warrior-sage", "assistant"]


class TestGetTrack:
    """Test get_track function."""
    
    def test_get_track(self):
        from jarvis.compat import get_track
        result = get_track()
        assert result in ["personal", "enterprise"]


class TestIsEnterprise:
    """Test is_enterprise function."""
    
    def test_is_enterprise(self):
        from jarvis.compat import is_enterprise
        result = is_enterprise()
        assert isinstance(result, bool)


class TestIsPersonal:
    """Test is_personal function."""
    
    def test_is_personal(self):
        from jarvis.compat import is_personal
        result = is_personal()
        assert isinstance(result, bool)


class TestGetTrackFeatures:
    """Test get_track_features function."""
    
    def test_get_track_features(self):
        from jarvis.compat import get_track_features
        features = get_track_features()
        assert isinstance(features, dict)
        assert "encryption" in features
        assert "tools" in features


class TestDeprecatedFunctions:
    """Test deprecated functions registry."""
    
    def test_deprecated_functions_exists(self):
        from jarvis.compat import DEPRECATED_FUNCTIONS
        assert isinstance(DEPRECATED_FUNCTIONS, dict)
        assert len(DEPRECATED_FUNCTIONS) > 0


class TestDeprecatedDecorator:
    """Test deprecated decorator."""
    
    def test_deprecated_decorator(self):
        from jarvis.compat import deprecated
        
        @deprecated("new_func", "3.0.0")
        def old_func():
            return "result"
        
        import warnings
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            result = old_func()
            assert result == "result"
            assert len(w) == 1
            assert "deprecated" in str(w[0].message)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
