"""Auto-Setup Module Tests - 15 tests with offline fallbacks."""
import pytest
import os
import sys
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jarvis.classes.auto_setup import AutoSetup, auto_setup_check, get_setup_report

class TestAutoSetupChecks:
    def test_check_python_version_passes(self):
        ok, msg = AutoSetup().check_python_version((3, 10))
        assert ok and "OK" in msg

    def test_check_python_version_fails(self):
        ok, msg = AutoSetup().check_python_version((4, 0))
        assert not ok and "required" in msg

    def test_check_tool_installed_python(self):
        ok, msg = AutoSetup().check_tool_installed("python")
        assert ok and "python" in msg.lower()

    def test_check_tool_installed_missing(self):
        ok, msg = AutoSetup().check_tool_installed("nonexistent_xyz")
        assert not ok

class TestAutoSetupSecurity:
    def test_verify_hash_missing_file(self):
        assert AutoSetup().verify_hash("/nonexistent.txt", "abc") is False

    def test_prompt_user_offline_mode(self):
        assert AutoSetup(offline_mode=True).prompt_user("Install?") is False

    def test_prompt_user_auto_confirm(self):
        assert AutoSetup(auto_confirm=True).prompt_user("Install?") is True

class TestAutoSetupPath:
    def test_add_to_path_valid(self, tmp_path):
        ok, _ = AutoSetup().add_to_path(str(tmp_path))
        assert ok and str(tmp_path) in os.environ["PATH"]

    def test_add_to_path_invalid(self):
        ok, msg = AutoSetup().add_to_path("/nonexistent/dir")
        assert not ok and "not found" in msg.lower()

class TestAutoSetupIntegration:
    def test_run_checks_returns_dict(self):
        results = AutoSetup().run_checks()
        assert isinstance(results, dict) and "python_version" in results

    def test_tactical_status_format(self):
        status = AutoSetup().get_tactical_status()
        assert any(c in status for c in ["GREEN", "AMBER", "RED"])

    def test_auto_setup_check_function(self):
        assert isinstance(auto_setup_check(offline=True), bool)

    def test_get_setup_report_format(self):
        report = get_setup_report()
        assert "Auto-Setup" in report and "Status:" in report

class TestAutoSetupOffline:
    def test_install_pip_offline_skips(self):
        ok, msg = AutoSetup(offline_mode=True).install_pip_package("fake")
        assert not ok and "Offline" in msg

    def test_install_pip_timeout(self):
        import subprocess
        setup = AutoSetup(auto_confirm=True)
        original_run = subprocess.run
        def mock_run(*args, **kwargs):
            if args and args[0] and 'pip' in str(args[0]):
                raise subprocess.TimeoutExpired(cmd="pip", timeout=120)
            return original_run(*args, **kwargs)
        with patch.object(subprocess, 'run', side_effect=mock_run):
            ok, msg = setup.install_pip_package("test")
        assert not ok and "Timeout" in msg
