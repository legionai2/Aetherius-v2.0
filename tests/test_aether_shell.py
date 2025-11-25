"""
Aether Shell Test Suite
Phase: v1.4.4 Feature Addition
Tests for sandboxed command execution, security, and history.
"""

import pytest
import os
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock

from jarvis.classes.shell_handler import AetherShell, create_shell


class TestAetherShellSecurity:
    """Test command security and whitelist enforcement."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_whitelisted_command_allowed(self, shell):
        """Test that whitelisted commands pass validation."""
        safe_commands = ['ls', 'pwd', 'echo hello', 'date', 'whoami']
        for cmd in safe_commands:
            is_safe, reason = shell.is_command_safe(cmd)
            assert is_safe, f"Command '{cmd}' should be safe: {reason}"
    
    def test_blocked_sudo_command(self, shell):
        """Test that sudo commands are blocked."""
        is_safe, reason = shell.is_command_safe('sudo rm -rf /')
        assert not is_safe
        assert 'sudo' in reason.lower() or 'blocked' in reason.lower()
    
    def test_blocked_rm_rf_root(self, shell):
        """Test that destructive rm commands are blocked."""
        dangerous = ['rm -rf /', 'rm -rf ~', 'rm -rf *']
        for cmd in dangerous:
            is_safe, reason = shell.is_command_safe(cmd)
            assert not is_safe, f"Command '{cmd}' should be blocked"
    
    def test_blocked_system_commands(self, shell):
        """Test that system administration commands are blocked."""
        blocked = ['shutdown now', 'reboot', 'passwd', 'useradd test']
        for cmd in blocked:
            is_safe, reason = shell.is_command_safe(cmd)
            assert not is_safe, f"Command '{cmd}' should be blocked"
    
    def test_unknown_command_blocked(self, shell):
        """Test that unknown commands are blocked."""
        is_safe, reason = shell.is_command_safe('malicious_script')
        assert not is_safe
        assert 'whitelist' in reason.lower()
    
    def test_command_injection_blocked(self, shell):
        """Test that command injection attempts are blocked."""
        injections = [
            'ls; rm -rf /',
            'echo hello | sudo rm -rf /',
            'ls `rm -rf /`',
            'echo $(rm -rf /)',
        ]
        for cmd in injections:
            is_safe, reason = shell.is_command_safe(cmd)
            assert not is_safe, f"Injection '{cmd}' should be blocked"
    
    def test_path_traversal_blocked(self, shell):
        """Test that path traversal attempts are blocked."""
        is_safe, reason = shell.is_command_safe('cat ../../../etc/passwd')
        assert not is_safe
    
    def test_empty_command_rejected(self, shell):
        """Test that empty commands are rejected."""
        is_safe, reason = shell.is_command_safe('')
        assert not is_safe
        is_safe, reason = shell.is_command_safe('   ')
        assert not is_safe


class TestAetherShellExecution:
    """Test command execution functionality."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_execute_echo(self, shell):
        """Test executing echo command."""
        result = shell.execute('echo "Hello Aether"')
        assert result['success']
        assert result['returncode'] == 0
        assert 'Hello Aether' in result['stdout']
    
    def test_execute_pwd(self, shell):
        """Test executing pwd command."""
        result = shell.execute('pwd')
        assert result['success']
        assert result['returncode'] == 0
        assert result['stdout'].strip()
    
    def test_execute_blocked_command(self, shell):
        """Test that blocked commands don't execute."""
        result = shell.execute('sudo ls')
        assert not result['success']
        assert result['error']
        assert 'Security block' in result['error'] or 'Blocked' in result['error']
    
    def test_execute_with_timeout(self, shell):
        """Test command timeout handling."""
        result = shell.execute('sleep 5', timeout=1)
        assert not result['success']
        assert ('timeout' in str(result.get('error', '')).lower() or 
                'timeout' in str(result.get('stderr', '')).lower() or
                result.get('returncode') != 0)
    
    def test_cd_command(self, shell):
        """Test changing directory."""
        result = shell.execute('cd /tmp')
        assert result['success']
        assert '/tmp' in result['stdout']
        assert shell.get_working_dir() == '/tmp'
    
    def test_cd_nonexistent_directory(self, shell):
        """Test cd to non-existent directory."""
        result = shell.execute('cd /nonexistent_dir_12345')
        assert not result['success']
        assert 'not found' in result['error'].lower()
    
    def test_execution_time_tracked(self, shell):
        """Test that execution time is tracked."""
        result = shell.execute('echo test')
        assert 'execution_time_ms' in result
        assert isinstance(result['execution_time_ms'], int)
        assert result['execution_time_ms'] >= 0


class TestAetherShellConfirmation:
    """Test sensitive command confirmation."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_rm_requires_confirmation(self, shell):
        """Test that rm command requires confirmation."""
        assert shell.requires_confirmation('rm test.txt')
    
    def test_git_push_requires_confirmation(self, shell):
        """Test that git push requires confirmation."""
        assert shell.requires_confirmation('git push origin main')
    
    def test_pip_install_requires_confirmation(self, shell):
        """Test that pip install requires confirmation."""
        assert shell.requires_confirmation('pip install requests')
    
    def test_echo_does_not_require_confirmation(self, shell):
        """Test that safe commands don't require confirmation."""
        assert not shell.requires_confirmation('echo hello')
        assert not shell.requires_confirmation('ls -la')
    
    def test_sensitive_command_without_confirm(self, shell, tmp_path):
        """Test sensitive command without confirmation callback."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("test")
        
        result = shell.execute(f'rm {test_file}')
        assert 'requires_confirmation' in result or 'error' in result
    
    def test_sensitive_command_with_confirm(self, shell, tmp_path):
        """Test sensitive command with confirmation callback."""
        shell._add_to_whitelist_testing('rm')
        test_file = tmp_path / "testfile.txt"
        test_file.write_text("test content")
        
        shell.set_working_dir(str(tmp_path))
        result = shell.execute('rm testfile.txt', confirm_callback=lambda cmd: True)
        assert result['success'] or not test_file.exists()


class TestAetherShellHistory:
    """Test command history functionality."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_history_recorded(self, shell):
        """Test that commands are recorded in history."""
        shell.execute('echo test1')
        shell.execute('echo test2')
        
        history = shell.get_history()
        assert len(history) >= 2
        commands = [h['command'] for h in history]
        assert 'echo test1' in commands
        assert 'echo test2' in commands
    
    def test_history_limit(self, shell):
        """Test history respects limit parameter."""
        for i in range(10):
            shell.execute(f'echo test{i}')
        
        history = shell.get_history(limit=5)
        assert len(history) == 5
    
    def test_history_clear(self, shell):
        """Test clearing history."""
        shell.execute('echo test')
        assert len(shell.get_history()) >= 1
        
        success = shell.clear_history()
        assert success
        assert len(shell.get_history()) == 0
    
    def test_history_persistence(self, tmp_path):
        """Test history persists across instances."""
        shell1 = AetherShell(data_dir=str(tmp_path))
        shell1.execute('echo persistent')
        
        shell2 = AetherShell(data_dir=str(tmp_path))
        history = shell2.get_history()
        commands = [h['command'] for h in history]
        assert 'echo persistent' in commands


class TestAetherShellAnalysis:
    """Test output analysis for AI integration."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_analyze_ls_output(self, shell):
        """Test analysis of ls command."""
        result = shell.execute('ls')
        analysis = shell.analyze_output(result)
        
        assert 'command' in analysis
        assert 'success' in analysis
        assert 'summary' in analysis
        assert 'Listed' in analysis['summary'] or 'lines' in analysis['summary']
    
    def test_analyze_failed_command(self, shell):
        """Test analysis of failed command."""
        result = shell.execute('ls /nonexistent_path_12345')
        analysis = shell.analyze_output(result)
        
        assert not analysis['success']
        assert 'Error' in analysis['summary'] or 'failed' in analysis['summary'].lower()
    
    def test_analyze_git_status(self, shell):
        """Test analysis of git status output."""
        result = {
            'command': 'git status',
            'stdout': 'nothing to commit, working tree clean',
            'stderr': '',
            'returncode': 0,
            'success': True,
        }
        analysis = shell.analyze_output(result)
        assert 'clean' in analysis['summary'].lower()


class TestAetherShellWorkingDirectory:
    """Test working directory management."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_get_working_dir(self, shell):
        """Test getting current working directory."""
        cwd = shell.get_working_dir()
        assert cwd
        assert os.path.isdir(cwd)
    
    def test_set_working_dir(self, shell):
        """Test setting working directory."""
        success, result = shell.set_working_dir('/tmp')
        assert success
        assert shell.get_working_dir() == '/tmp'
    
    def test_set_invalid_working_dir(self, shell):
        """Test setting invalid working directory."""
        success, result = shell.set_working_dir('/nonexistent_12345')
        assert not success
        assert 'not found' in result.lower()
    
    def test_get_prompt(self, shell):
        """Test shell prompt generation."""
        prompt = shell.get_prompt()
        assert 'aether:' in prompt
        assert '$' in prompt


class TestAetherShellWhitelist:
    """Test whitelist management."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_get_whitelist(self, shell):
        """Test getting whitelist."""
        whitelist = shell.get_whitelist()
        assert isinstance(whitelist, list)
        assert 'ls' in whitelist
        assert 'echo' in whitelist
        assert 'python' in whitelist
    
    def test_add_to_whitelist_blocked(self, shell):
        """Test that public whitelist modification is always blocked."""
        success = shell.add_to_whitelist('customcmd')
        assert not success
        success = shell.add_to_whitelist('customcmd', _internal=True)
        assert not success
    
    def test_private_whitelist_testing_only(self, shell):
        """Test private method for testing can add to whitelist."""
        success = shell._add_to_whitelist_testing('testcmd')
        assert success
        assert 'testcmd' in shell.get_whitelist()
    
    def test_add_invalid_to_whitelist(self, shell):
        """Test adding invalid command to whitelist."""
        success = shell._add_to_whitelist_testing('invalid command with spaces')
        assert not success


class TestAetherShellAudit:
    """Test audit logging functionality."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_audit_log_created(self, shell):
        """Test that audit log is created on execution."""
        shell.execute('echo audit test')
        audit = shell.get_audit_log()
        assert len(audit) >= 1
    
    def test_audit_log_contains_command(self, shell):
        """Test that audit log contains command info."""
        shell.execute('echo unique_audit_test_12345')
        audit = shell.get_audit_log()
        audit_text = ''.join(audit)
        assert 'unique_audit_test' in audit_text
    
    def test_blocked_commands_logged(self, shell):
        """Test that blocked commands are logged."""
        shell.execute('sudo rm -rf /')
        audit = shell.get_audit_log()
        audit_text = ''.join(audit)
        assert 'BLOCKED' in audit_text


class TestAetherShellFactory:
    """Test factory function."""
    
    def test_create_shell(self, tmp_path):
        """Test factory function creates shell."""
        shell = create_shell()
        assert isinstance(shell, AetherShell)
    
    def test_create_shell_with_key(self, tmp_path):
        """Test factory function with encryption key."""
        from cryptography.fernet import Fernet
        key = Fernet.generate_key()
        shell = create_shell(encryption_key=key)
        assert shell.cipher is not None


class TestAetherShellEdgeCases:
    """Test edge cases and error handling."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create shell instance with temp directory."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_malformed_command(self, shell):
        """Test handling of malformed command."""
        result = shell.execute("echo 'unclosed quote")
        assert 'error' in result or result['returncode'] != 0
    
    def test_unicode_in_command(self, shell):
        """Test handling of unicode in command."""
        result = shell.execute('echo "Hello 世界 🌍"')
        assert result['success']
    
    def test_very_long_command(self, shell):
        """Test handling of very long command."""
        long_arg = 'a' * 10000
        result = shell.execute(f'echo {long_arg}')
        assert result['success']
    
    def test_special_characters(self, shell):
        """Test handling of special characters."""
        result = shell.execute('echo "test$HOME"')
        assert result['success']
    
    def test_python_execution(self, shell):
        """Test Python script execution."""
        result = shell.execute('python3 -c "print(2+2)"')
        if result['success']:
            assert '4' in result['stdout']
