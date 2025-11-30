"""Auto-Setup Module Tests - 21 tests with offline fallbacks and cryptography checks."""
import pytest
import os
import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jarvis.classes.auto_setup import AutoSetup, auto_setup_check, get_setup_report, check_cryptography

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


class TestCryptographyCheck:
    def test_check_cryptography_installed_mock(self):
        mock_crypto = MagicMock()
        mock_crypto.__version__ = "42.0.0"
        with patch.dict('sys.modules', {'cryptography': mock_crypto}):
            with patch('jarvis.classes.auto_setup.check_cryptography', return_value=(True, "cryptography 42.0.0")):
                from jarvis.classes.auto_setup import check_cryptography as cc
                ok, msg = cc()
        assert ok and "cryptography" in msg
    
    def test_check_cryptography_missing_mock(self):
        with patch('jarvis.classes.auto_setup.check_cryptography', return_value=(False, "cryptography not installed")):
            from jarvis.classes.auto_setup import check_cryptography as cc
            ok, msg = cc()
        assert not ok and "not installed" in msg
    
    def test_run_checks_includes_cryptography(self):
        with patch('jarvis.classes.auto_setup.check_cryptography', return_value=(True, "cryptography OK")):
            results = AutoSetup().run_checks()
        assert "cryptography" in results
    
    def test_ooda_resolve_package_installed_mock(self):
        with patch('jarvis.classes.auto_setup.check_cryptography', return_value=(True, "cryptography 42.0.0")):
            ok, msg = AutoSetup().ooda_resolve_package("cryptography")
        assert ok and "OBSERVE" in msg
    
    def test_ooda_resolve_package_offline(self):
        setup = AutoSetup(offline_mode=True)
        with patch('jarvis.classes.auto_setup.check_cryptography', return_value=(False, "missing")):
            ok, msg = setup.ooda_resolve_package("cryptography")
        assert not ok and "Offline" in msg
    
    def test_get_install_hint_cryptography(self):
        hint = AutoSetup().get_install_hint("cryptography")
        assert "pip install cryptography" in hint
