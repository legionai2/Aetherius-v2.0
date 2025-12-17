"""
Cross-Platform Tests for Aetherius Auto-Setup Module

Tests OS detection, platform-specific handlers, and OODA resolution.
"""

import os
import sys
from unittest.mock import MagicMock, patch

import pytest


class TestOSDetection:
    """Test detect_os() across platforms."""

    def test_detect_os_returns_dict(self):
        """detect_os should return a dictionary with required keys."""
        from jarvis.classes.auto_setup import detect_os

        result = detect_os()
        assert isinstance(result, dict)
        assert "platform" in result
        assert "os_name" in result
        assert "package_manager" in result
        assert "arch" in result

    @patch("sys.platform", "darwin")
    def test_detect_macos(self):
        """Detect macOS correctly."""
        import importlib

        from jarvis.classes import auto_setup

        importlib.reload(auto_setup)
        result = auto_setup.detect_os()
        assert result["os_name"] == "macOS"
        assert result["package_manager"] == "brew"

    @patch("sys.platform", "linux")
    def test_detect_linux(self):
        """Detect Linux correctly."""
        import importlib

        from jarvis.classes import auto_setup

        importlib.reload(auto_setup)
        result = auto_setup.detect_os()
        assert result["os_name"] == "Linux"

    @patch("sys.platform", "win32")
    def test_detect_windows(self):
        """Detect Windows correctly."""
        import importlib

        from jarvis.classes import auto_setup

        importlib.reload(auto_setup)
        result = auto_setup.detect_os()
        assert result["os_name"] == "Windows"
        assert result["package_manager"] == "winget"

    @patch("sys.platform", "freebsd")
    def test_detect_unknown(self):
        """Unknown platform falls back gracefully."""
        import importlib

        from jarvis.classes import auto_setup

        importlib.reload(auto_setup)
        result = auto_setup.detect_os()
        assert result["os_name"] == "Unknown"
        assert result["package_manager"] == "manual"


class TestLinuxPackageManager:
    """Test Linux package manager detection."""

    @patch("subprocess.run")
    def test_detect_apt(self, mock_run):
        """Detect apt on Debian/Ubuntu."""
        from jarvis.classes.auto_setup import _detect_linux_package_manager

        mock_run.return_value = MagicMock(returncode=0)
        result = _detect_linux_package_manager()
        assert result == "apt"

    @patch("subprocess.run")
    def test_detect_no_manager(self, mock_run):
        """Fallback to manual when no package manager found."""
        from jarvis.classes.auto_setup import _detect_linux_package_manager

        mock_run.return_value = MagicMock(returncode=1)
        result = _detect_linux_package_manager()
        assert result == "manual"


class TestPlatformInstallHints:
    """Test platform-specific install hints."""

    def test_macos_hints(self):
        """macOS should suggest brew."""
        from jarvis.classes.auto_setup import AutoSetup

        with patch.object(AutoSetup, "__init__", lambda x, **kw: None):
            setup = AutoSetup()
            setup.platform = "darwin"
            setup.offline_mode = False
            setup.auto_confirm = False
            hint = setup.get_install_hint("python")
            assert "brew" in hint.lower()

    def test_linux_hints(self):
        """Linux should suggest apt."""
        from jarvis.classes.auto_setup import AutoSetup

        with patch.object(AutoSetup, "__init__", lambda x, **kw: None):
            setup = AutoSetup()
            setup.platform = "linux"
            setup.offline_mode = False
            hint = setup.get_install_hint("git")
            assert "apt" in hint.lower()

    def test_windows_hints(self):
        """Windows should suggest winget."""
        from jarvis.classes.auto_setup import AutoSetup

        with patch.object(AutoSetup, "__init__", lambda x, **kw: None):
            setup = AutoSetup()
            setup.platform = "win32"
            setup.offline_mode = False
            hint = setup.get_install_hint("python")
            assert "winget" in hint.lower()

    def test_unknown_tool_hint(self):
        """Unknown tools get generic hint."""
        from jarvis.classes.auto_setup import AutoSetup

        with patch.object(AutoSetup, "__init__", lambda x, **kw: None):
            setup = AutoSetup()
            setup.platform = "darwin"
            hint = setup.get_install_hint("unknowntool")
            assert "manually" in hint.lower()


class TestPlatformWarnings:
    """Test platform-specific security warnings."""

    def test_linux_sudo_warning(self):
        """Linux should warn about sudo."""
        from jarvis.classes.auto_setup import AutoSetup

        with patch.object(AutoSetup, "__init__", lambda x, **kw: None):
            setup = AutoSetup()
            setup.platform = "linux"
            warning = setup.get_platform_warning()
            assert warning is not None
            assert "sudo" in warning.lower()

    def test_macos_brew_warning(self):
        """macOS should mention Homebrew."""
        from jarvis.classes.auto_setup import AutoSetup

        with patch.object(AutoSetup, "__init__", lambda x, **kw: None):
            setup = AutoSetup()
            setup.platform = "darwin"
            warning = setup.get_platform_warning()
            assert warning is not None
            assert "homebrew" in warning.lower()

    def test_windows_no_warning(self):
        """Windows has no special warning."""
        from jarvis.classes.auto_setup import AutoSetup

        with patch.object(AutoSetup, "__init__", lambda x, **kw: None):
            setup = AutoSetup()
            setup.platform = "win32"
            warning = setup.get_platform_warning()
            assert warning is None


class TestOODAResolution:
    """Test OODA-based resolution workflow."""

    def test_ooda_tool_found(self):
        """OODA should observe when tool is found."""
        from jarvis.classes.auto_setup import AutoSetup

        setup = AutoSetup(offline_mode=True)
        ok, msg = setup.ooda_resolve("python")
        assert ok is True
        assert "[OBSERVE]" in msg

    def test_ooda_offline_fallback(self):
        """OODA should orient to manual install offline."""
        from jarvis.classes.auto_setup import AutoSetup

        setup = AutoSetup(offline_mode=True)
        with patch.object(setup, "check_tool_installed", return_value=(False, "not found")):
            ok, msg = setup.ooda_resolve("missingtool")
            assert ok is False
            assert "[ORIENT]" in msg
            assert "Manual install" in msg


class TestAetheriusPlatformEnv:
    """Test AETHERIUS_PLATFORM environment variable."""

    def test_env_override(self, monkeypatch):
        """AETHERIUS_PLATFORM should override detection."""
        monkeypatch.setenv("AETHERIUS_PLATFORM", "darwin")
        from jarvis.classes.auto_setup import AutoSetup

        setup = AutoSetup()
        assert setup.platform == "darwin"

    def test_default_to_detected(self, monkeypatch):
        """Without env var, use detected platform."""
        monkeypatch.delenv("AETHERIUS_PLATFORM", raising=False)
        from jarvis.classes.auto_setup import AutoSetup

        setup = AutoSetup()
        assert setup.platform == setup.os_info["platform"]


class TestSetupReportPlatform:
    """Test setup report includes platform info."""

    def test_report_includes_platform(self):
        """Setup report should show platform details."""
        from jarvis.classes.auto_setup import get_setup_report

        report = get_setup_report()
        assert "Platform:" in report
        assert "Package Manager:" in report
