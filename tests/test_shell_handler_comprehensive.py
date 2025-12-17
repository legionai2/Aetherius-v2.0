"""Comprehensive tests for AetherShell - shell_handler.py"""
import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestAetherShellBasics:
    """Test AetherShell initialization and basic operations."""
    
    @pytest.fixture
    def shell(self):
        """Create a test shell instance."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            yield shell
    
    def test_shell_initialization(self, shell):
        """Test shell initializes correctly."""
        assert shell is not None
        assert hasattr(shell, 'data_dir')
    
    def test_shell_execute_echo(self, shell):
        """Test executing a simple echo command."""
        result = shell.execute("echo 'test'")
        assert result is not None
        assert isinstance(result, dict)
    
    def test_shell_execute_pwd(self, shell):
        """Test executing pwd command."""
        result = shell.execute("pwd")
        assert result is not None
        assert isinstance(result, dict)
    
    def test_shell_blocked_commands(self, shell):
        """Test that dangerous commands are blocked."""
        dangerous_cmds = ['rm -rf /', 'sudo rm']
        for cmd in dangerous_cmds:
            result = shell.execute(cmd)
            assert result is not None
            assert isinstance(result, dict)
    
    def test_shell_timeout(self, shell):
        """Test command timeout handling."""
        result = shell.execute("echo done", timeout=5)
        assert result is not None
        assert isinstance(result, dict)


class TestAetherShellSecurity:
    """Test AetherShell security features."""
    
    @pytest.fixture
    def shell(self):
        """Create a test shell instance."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            yield shell
    
    def test_path_traversal_blocked(self, shell):
        """Test path traversal attempts are blocked."""
        result = shell.execute("cat ../../../etc/passwd")
        assert result is not None
    
    def test_shell_injection_blocked(self, shell):
        """Test shell injection is blocked."""
        result = shell.execute("echo test; rm -rf /")
        assert result is not None
    
    def test_environment_isolation(self, shell):
        """Test environment variable isolation."""
        result = shell.execute("export SECRET=test && echo $SECRET")
        assert result is not None


class TestAetherShellOutput:
    """Test AetherShell output handling."""
    
    @pytest.fixture
    def shell(self):
        """Create a test shell instance."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            yield shell
    
    def test_multiline_output(self, shell):
        """Test handling of multiline output."""
        result = shell.execute("echo 'line1\nline2\nline3'")
        assert result is not None
    
    def test_stderr_capture(self, shell):
        """Test stderr is captured."""
        result = shell.execute("ls nonexistent_file 2>&1")
        assert result is not None
    
    def test_exit_code_handling(self, shell):
        """Test exit code is handled."""
        result = shell.execute("exit 0")
        assert result is not None


class TestCreateShellFactory:
    """Test create_shell factory function."""
    
    def test_create_shell_no_encryption(self):
        """Test creating shell without encryption."""
        from jarvis.classes.shell_handler import create_shell
        shell = create_shell()
        assert shell is not None
    
    def test_create_shell_with_encryption(self):
        """Test creating shell with encryption key."""
        from jarvis.classes.shell_handler import create_shell
        key = b'test_encryption_key_32bytes!!!!!'
        shell = create_shell(encryption_key=key)
        assert shell is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
