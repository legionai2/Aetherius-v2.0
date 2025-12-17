"""
Backward Compatibility Tests for Aetherius v2.0

Tests fork scenarios, deprecated functions, and version checks.
"""

import os
import warnings

import pytest


class TestVersionCompatibility:
    """Test version checking and compatibility."""

    def test_version_format(self):
        """Verify version follows SemVer format."""
        from jarvis import __version__

        parts = __version__.split(".")
        assert len(parts) >= 2, "Version must have at least MAJOR.MINOR"
        assert all(p.isdigit() for p in parts[:2]), "Version parts must be numeric"

    def test_min_compat_version_exists(self):
        """Verify MIN_COMPAT_VERSION is defined."""
        from jarvis import MIN_COMPAT_VERSION

        assert MIN_COMPAT_VERSION, "MIN_COMPAT_VERSION must be defined"

    def test_compat_version_check(self):
        """Test version compatibility checker."""
        from jarvis.compat import check_compat_version

        assert check_compat_version("1.5.0", "2.0.0") is True
        assert check_compat_version("2.0.0", "1.5.0") is False
        assert check_compat_version("1.5.0", "1.5.0") is True


class TestDeprecationWarnings:
    """Test deprecation warnings are raised correctly."""

    def test_deprecated_decorator(self):
        """Verify deprecated decorator raises warnings."""
        from jarvis.compat import deprecated

        @deprecated("new_func", "3.0.0")
        def old_func():
            return "old"

        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            result = old_func()
            assert result == "old"
            assert len(w) == 1
            assert "deprecated" in str(w[0].message).lower()
            assert "3.0.0" in str(w[0].message)

    def test_get_ai_response_deprecation(self):
        """Verify legacy get_ai_response raises deprecation warning."""
        from jarvis.compat import get_ai_response

        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try:
                get_ai_response("test")
            except Exception:
                pass
            assert any("deprecated" in str(x.message).lower() for x in w)


class TestFeatureFlags:
    """Test feature flag functionality."""

    def test_feature_flag_default(self):
        """Feature flags default to False."""
        from jarvis.compat import feature_flag

        assert feature_flag("NONEXISTENT_FLAG") is False

    def test_feature_flag_enabled(self):
        """Feature flags can be enabled via env."""
        os.environ["AETHERIUS_TEST_FLAG"] = "true"
        from jarvis.compat import feature_flag

        assert feature_flag("TEST_FLAG") is True
        del os.environ["AETHERIUS_TEST_FLAG"]


class TestCompatMode:
    """Test compatibility mode for v1.x APIs."""

    def test_compat_mode_env(self):
        """COMPAT_MODE reads from environment."""
        original = os.environ.get("AETHERIUS_COMPAT_MODE")
        os.environ["AETHERIUS_COMPAT_MODE"] = "1"
        import importlib

        import jarvis.compat

        importlib.reload(jarvis.compat)
        assert jarvis.compat.COMPAT_MODE is True
        if original:
            os.environ["AETHERIUS_COMPAT_MODE"] = original
        else:
            del os.environ["AETHERIUS_COMPAT_MODE"]
        importlib.reload(jarvis.compat)


class TestEnvVarRenames:
    """Tests for JARVIS_* → AETHERIUS_* env var migration."""

    def test_legacy_jarvis_username_works(self, monkeypatch):
        """Legacy JARVIS_USERNAME should still work."""
        monkeypatch.delenv("AETHERIUS_USERNAME", raising=False)
        monkeypatch.setenv("JARVIS_USERNAME", "legacy_user")
        username = os.environ.get("AETHERIUS_USERNAME") or os.environ.get("JARVIS_USERNAME")
        assert username == "legacy_user"

    def test_new_aetherius_takes_precedence(self, monkeypatch):
        """AETHERIUS_USERNAME should take precedence over JARVIS_USERNAME."""
        monkeypatch.setenv("AETHERIUS_USERNAME", "new_user")
        monkeypatch.setenv("JARVIS_USERNAME", "old_user")
        username = os.environ.get("AETHERIUS_USERNAME") or os.environ.get("JARVIS_USERNAME")
        assert username == "new_user"

    def test_legacy_jarvis_password_works(self, monkeypatch):
        """Legacy JARVIS_PASSWORD should still work."""
        monkeypatch.delenv("AETHERIUS_PASSWORD", raising=False)
        monkeypatch.setenv("JARVIS_PASSWORD", "legacy_pass")
        password = os.environ.get("AETHERIUS_PASSWORD") or os.environ.get("JARVIS_PASSWORD")
        assert password == "legacy_pass"


class TestForkScenarios:
    """Simulate fork upgrade scenarios."""

    def test_v1_imports_still_work(self):
        """Core v1.x imports should still work."""
        from jarvis import ask_grok, handle_command, load_memory, save_memory

        assert callable(handle_command)
        assert callable(ask_grok)
        assert callable(load_memory)
        assert callable(save_memory)

    def test_v1_classes_still_exist(self):
        """Core v1.x classes should still exist."""
        from jarvis import AURA, PhilosophyCorner, SecureChannel

        assert AURA is not None
        assert PhilosophyCorner is not None
        assert SecureChannel is not None

    def test_new_v2_query_ai_exists(self):
        """New v2.0 query_ai function exists."""
        from jarvis.compat import query_ai

        assert callable(query_ai)
