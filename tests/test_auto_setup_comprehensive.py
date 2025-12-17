"""
Comprehensive tests for jarvis/classes/auto_setup.py
Targets: AutoSetup, detect_os, check_cryptography
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestAutoSetupImport:
    """Test auto_setup module imports."""
    
    def test_auto_setup_import(self):
        from jarvis.classes import auto_setup
        assert auto_setup is not None
    
    def test_auto_setup_class_import(self):
        from jarvis.classes.auto_setup import AutoSetup
        assert AutoSetup is not None
    
    def test_detect_os_import(self):
        from jarvis.classes.auto_setup import detect_os
        assert detect_os is not None


class TestDetectOs:
    """Test detect_os function."""
    
    def test_detect_os_returns_dict(self):
        from jarvis.classes.auto_setup import detect_os
        result = detect_os()
        assert isinstance(result, dict)
        assert 'platform' in result
        assert 'os_name' in result
        assert 'package_manager' in result


class TestCheckCryptography:
    """Test check_cryptography function."""
    
    def test_check_cryptography(self):
        from jarvis.classes.auto_setup import check_cryptography
        success, msg = check_cryptography()
        assert isinstance(success, bool)
        assert isinstance(msg, str)


class TestAutoSetupInit:
    """Test AutoSetup initialization."""
    
    def test_init_defaults(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup()
        assert setup.offline_mode is False
        assert setup.auto_confirm is False
        assert isinstance(setup.results, dict)
    
    def test_init_offline(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup(offline_mode=True)
        assert setup.offline_mode is True


class TestCheckPythonVersion:
    """Test check_python_version method."""
    
    def test_check_python_version(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup()
        success, msg = setup.check_python_version((3, 9))
        assert success is True
        assert "Python" in msg
    
    def test_check_python_version_fail(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup()
        success, msg = setup.check_python_version((99, 0))
        assert success is False


class TestCheckToolInstalled:
    """Test check_tool_installed method."""
    
    def test_check_python_installed(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup()
        success, msg = setup.check_tool_installed("python")
        assert isinstance(success, bool)
        assert isinstance(msg, str)


class TestVerifyHash:
    """Test verify_hash method."""
    
    def test_verify_hash_nonexistent(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup()
        result = setup.verify_hash("/nonexistent/path", "abc123")
        assert result is False
    
    def test_verify_hash_existing(self):
        from jarvis.classes.auto_setup import AutoSetup
        import hashlib
        setup = AutoSetup()
        with tempfile.NamedTemporaryFile(delete=False) as f:
            f.write(b"test content")
            f.flush()
            expected = hashlib.sha256(b"test content").hexdigest()
            result = setup.verify_hash(f.name, expected)
            os.unlink(f.name)
            assert result is True


class TestAddToPath:
    """Test add_to_path method."""
    
    def test_add_to_path_invalid(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup()
        success, msg = setup.add_to_path("/nonexistent/path")
        assert success is False
    
    def test_add_to_path_valid(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup()
        success, msg = setup.add_to_path("/tmp")
        assert success is True


class TestInstallPipPackage:
    """Test install_pip_package method."""
    
    def test_install_offline_mode(self):
        from jarvis.classes.auto_setup import AutoSetup
        setup = AutoSetup(offline_mode=True)
        success, msg = setup.install_pip_package("some-package")
        assert success is False
        assert "Offline" in msg


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
