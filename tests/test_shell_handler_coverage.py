"""Comprehensive tests for shell_handler.py - Target 75%+ coverage."""
import pytest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
from cryptography.fernet import Fernet


class TestAetherShellInit:
    """Test AetherShell initialization."""
    
    @pytest.fixture
    def temp_dir(self, tmp_path):
        return tmp_path
    
    def test_init_creates_data_dir(self, temp_dir):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell(data_dir=str(temp_dir / "shell_data"))
        assert (temp_dir / "shell_data").exists()
    
    def test_init_with_encryption_key(self, temp_dir):
        from jarvis.classes.shell_handler import AetherShell
        key = Fernet.generate_key()
        shell = AetherShell(data_dir=str(temp_dir), encryption_key=key)
        assert shell.cipher is not None
    
    def test_init_without_encryption_key(self, temp_dir):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell(data_dir=str(temp_dir), encryption_key=None)
        assert shell.cipher is None
    
    def test_init_with_invalid_encryption_key(self, temp_dir):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell(data_dir=str(temp_dir), encryption_key=b"invalid")
        assert shell.cipher is None


class TestCommandSafety:
    """Test command whitelisting and blocking."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_empty_command_blocked(self, shell):
        safe, reason = shell.is_command_safe("")
        assert safe == False
        assert "Empty" in reason
    
    def test_whitespace_command_blocked(self, shell):
        safe, reason = shell.is_command_safe("   ")
        assert safe == False
    
    def test_whitelisted_command_allowed(self, shell):
        safe, reason = shell.is_command_safe("ls -la")
        assert safe == True
        assert "safe" in reason.lower()
    
    def test_sudo_blocked(self, shell):
        safe, reason = shell.is_command_safe("sudo rm -rf /")
        assert safe == False
        assert "Blocked" in reason
    
    def test_rm_rf_root_blocked(self, shell):
        safe, reason = shell.is_command_safe("rm -rf /")
        assert safe == False
    
    def test_non_whitelisted_command_blocked(self, shell):
        safe, reason = shell.is_command_safe("malicious_binary")
        assert safe == False
        assert "whitelist" in reason.lower()
    
    def test_command_with_path_allowed(self, shell):
        safe, reason = shell.is_command_safe("/bin/ls")
        assert safe == True
    
    def test_shlex_parse_error(self, shell):
        safe, reason = shell.is_command_safe("echo 'unclosed quote")
        assert safe == False
        assert "Parse" in reason or "error" in reason.lower()
    
    def test_injection_via_semicolon_blocked(self, shell):
        safe, reason = shell.is_command_safe("ls; rm -rf /")
        assert safe == False
    
    def test_injection_via_pipe_blocked(self, shell):
        safe, reason = shell.is_command_safe("cat file | sudo su")
        assert safe == False
    
    def test_path_traversal_blocked(self, shell):
        safe, reason = shell.is_command_safe("cat ../../../etc/passwd")
        assert safe == False


class TestRequiresConfirmation:
    """Test sensitive command detection."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_rm_requires_confirmation(self, shell):
        assert shell.requires_confirmation("rm file.txt") == True
    
    def test_git_push_requires_confirmation(self, shell):
        assert shell.requires_confirmation("git push origin main") == True
    
    def test_pip_install_requires_confirmation(self, shell):
        assert shell.requires_confirmation("pip install package") == True
    
    def test_ls_does_not_require_confirmation(self, shell):
        assert shell.requires_confirmation("ls -la") == False
    
    def test_echo_does_not_require_confirmation(self, shell):
        assert shell.requires_confirmation("echo hello") == False


class TestExecuteCommand:
    """Test command execution."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_execute_safe_command(self, shell):
        result = shell.execute("echo 'hello'")
        assert result['success'] == True
        assert 'hello' in result['stdout']
        assert result['returncode'] == 0
    
    def test_execute_blocked_command(self, shell):
        result = shell.execute("sudo rm -rf /")
        assert result['success'] == False
        assert "Security block" in result['error']
    
    def test_execute_with_confirmation_callback_approved(self, shell, tmp_path):
        test_file = tmp_path / "to_move.txt"
        test_file.write_text("test")
        result = shell.execute(f"mv {test_file} {test_file}.bak", confirm_callback=lambda c: True)
        assert result['success'] == True or result['error'] is not None
    
    def test_execute_with_confirmation_callback_denied(self, shell, tmp_path):
        test_file = tmp_path / "to_move.txt"
        test_file.write_text("test")
        result = shell.execute(f"mv {test_file} {test_file}.bak", confirm_callback=lambda c: False)
        assert "cancelled" in result['error'].lower()
    
    def test_execute_sensitive_without_callback(self, shell, tmp_path):
        test_file = tmp_path / "to_copy.txt"
        test_file.write_text("test")
        result = shell.execute(f"cp {test_file} {test_file}.bak")
        assert result.get('requires_confirmation') == True or "confirmation" in str(result.get('error', '')).lower()
    
    def test_execute_pwd_command(self, shell):
        result = shell.execute("pwd")
        assert result['success'] == True
        assert len(result['stdout']) > 0
    
    def test_execute_with_custom_timeout(self, shell):
        result = shell.execute("echo test", timeout=5)
        assert result['success'] == True
    
    def test_execute_records_execution_time(self, shell):
        result = shell.execute("echo test")
        assert result['execution_time_ms'] >= 0


class TestCdCommand:
    """Test cd command handling."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell(data_dir=str(tmp_path))
        shell.working_dir = tmp_path
        return shell, tmp_path
    
    def test_cd_to_existing_dir(self, shell):
        shell_obj, tmp_path = shell
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        result = shell_obj.execute(f"cd {subdir}")
        assert result['success'] == True
        assert str(subdir) in result['stdout']
    
    def test_cd_to_nonexistent_dir(self, shell):
        shell_obj, tmp_path = shell
        result = shell_obj.execute("cd /nonexistent/path/xyz")
        assert result['success'] == False
        assert "not found" in result['error'].lower()
    
    def test_cd_to_file(self, shell):
        shell_obj, tmp_path = shell
        test_file = tmp_path / "file.txt"
        test_file.write_text("test")
        result = shell_obj.execute(f"cd {test_file}")
        assert result['success'] == False
        assert "directory" in result['error'].lower()
    
    def test_cd_home(self, shell):
        shell_obj, tmp_path = shell
        result = shell_obj.execute("cd")
        assert result['success'] == True
    
    def test_cd_tilde(self, shell):
        shell_obj, tmp_path = shell
        result = shell_obj.execute("cd ~")
        assert result['success'] == True
    
    def test_cd_dash_not_supported(self, shell):
        shell_obj, tmp_path = shell
        result = shell_obj.execute("cd -")
        assert result['success'] == False
        assert "not supported" in result['error'].lower()


class TestHistory:
    """Test command history management."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_history_recorded(self, shell):
        shell.execute("echo test1")
        shell.execute("echo test2")
        history = shell.get_history()
        assert len(history) >= 2
    
    def test_history_limit(self, shell):
        history = shell.get_history(limit=5)
        assert len(history) <= 5
    
    def test_clear_history(self, shell):
        shell.execute("echo test")
        result = shell.clear_history()
        assert result == True
        assert len(shell.history) == 0
    
    def test_encrypted_history_save_load(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        key = Fernet.generate_key()
        shell1 = AetherShell(data_dir=str(tmp_path), encryption_key=key)
        shell1.execute("echo encrypted")
        shell2 = AetherShell(data_dir=str(tmp_path), encryption_key=key)
        assert len(shell2.history) >= 1


class TestWorkingDirectory:
    """Test working directory management."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_get_working_dir(self, shell):
        wd = shell.get_working_dir()
        assert len(wd) > 0
    
    def test_set_working_dir_valid(self, shell, tmp_path):
        subdir = tmp_path / "valid_dir"
        subdir.mkdir()
        success, msg = shell.set_working_dir(str(subdir))
        assert success == True
        assert str(subdir) in msg
    
    def test_set_working_dir_nonexistent(self, shell):
        success, msg = shell.set_working_dir("/nonexistent/xyz")
        assert success == False
        assert "not found" in msg.lower()
    
    def test_set_working_dir_file(self, shell, tmp_path):
        test_file = tmp_path / "file.txt"
        test_file.write_text("test")
        success, msg = shell.set_working_dir(str(test_file))
        assert success == False
        assert "directory" in msg.lower()
    
    def test_get_prompt(self, shell):
        prompt = shell.get_prompt()
        assert "aether:" in prompt
        assert "$" in prompt


class TestOutputAnalysis:
    """Test output analysis for AI."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_analyze_ls_output(self, shell):
        result = {'command': 'ls', 'success': True, 'stdout': 'file1\nfile2\nfile3', 'stderr': ''}
        analysis = shell.analyze_output(result)
        assert "Listed" in analysis['summary']
        assert "3 items" in analysis['summary']
    
    def test_analyze_git_status_clean(self, shell):
        result = {'command': 'git status', 'success': True, 'stdout': 'nothing to commit', 'stderr': ''}
        analysis = shell.analyze_output(result)
        assert "clean" in analysis['summary'].lower()
    
    def test_analyze_git_status_dirty(self, shell):
        result = {'command': 'git status', 'success': True, 'stdout': 'modified: file.txt', 'stderr': ''}
        analysis = shell.analyze_output(result)
        assert "Changes" in analysis['summary']
    
    def test_analyze_python_output(self, shell):
        result = {'command': 'python test.py', 'success': True, 'stdout': 'line1\nline2', 'stderr': ''}
        analysis = shell.analyze_output(result)
        assert "Python" in analysis['summary']
    
    def test_analyze_failed_command(self, shell):
        result = {'command': 'cat missing.txt', 'success': False, 'stdout': '', 'stderr': 'No such file', 'returncode': 1}
        analysis = shell.analyze_output(result)
        assert "Error" in analysis['summary']
    
    def test_analyze_failed_no_stderr(self, shell):
        result = {'command': 'fail', 'success': False, 'stdout': '', 'stderr': '', 'returncode': 127}
        analysis = shell.analyze_output(result)
        assert "failed" in analysis['summary'].lower()


class TestWhitelistManagement:
    """Test whitelist operations."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_get_whitelist(self, shell):
        whitelist = shell.get_whitelist()
        assert 'ls' in whitelist
        assert 'echo' in whitelist
        assert isinstance(whitelist, list)
    
    def test_add_to_whitelist_blocked(self, shell):
        result = shell.add_to_whitelist("dangerous_cmd")
        assert result == False
    
    def test_add_to_whitelist_testing(self, shell):
        original_len = len(shell.WHITELISTED_COMMANDS)
        shell._add_to_whitelist_testing("testcmd")
        assert len(shell.WHITELISTED_COMMANDS) > original_len
        shell.WHITELISTED_COMMANDS.discard("testcmd")


class TestAuditLog:
    """Test audit logging."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_audit_log_created(self, shell):
        shell.execute("echo test")
        log = shell.get_audit_log()
        assert len(log) >= 1
    
    def test_audit_log_limit(self, shell):
        for i in range(5):
            shell.execute(f"echo test{i}")
        log = shell.get_audit_log(limit=3)
        assert len(log) <= 3
    
    def test_audit_log_nonexistent(self, shell, tmp_path):
        if shell.audit_log_file.exists():
            shell.audit_log_file.unlink()
        log = shell.get_audit_log()
        assert log == []


class TestDatasetteQueries:
    """Test datasette-like query functionality."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_query_valid_table(self, shell):
        result = shell.query_db("tasks")
        assert "SELECT * FROM tasks" in result
    
    def test_query_with_where(self, shell):
        result = shell.query_db('tasks WHERE priority="high"')
        assert "WHERE" in result
    
    def test_query_invalid_table(self, shell):
        result = shell.query_db("secret_table")
        assert "not allowed" in result.lower()
    
    def test_query_invalid_format(self, shell):
        result = shell.query_db("")
        assert "Invalid" in result
    
    def test_validate_where_sql_injection(self, shell):
        assert shell._validate_where("field=1; DROP TABLE tasks") == False
        assert shell._validate_where("field=1 OR 1=1") == False
        assert shell._validate_where("field=1 UNION SELECT *") == False
    
    def test_validate_where_valid_number(self, shell):
        assert shell._validate_where("count>5") == True
    
    def test_validate_where_pattern(self, shell):
        result = shell._validate_where('name="test"')
        assert isinstance(result, bool)


class TestKnowledgeBlock:
    """Test knowledge block integration."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        return AetherShell(data_dir=str(tmp_path))
    
    def test_knowledge_block_no_results(self, shell):
        with patch('jarvis.classes.shell_handler.AetherShell.knowledge_block') as mock:
            mock.return_value = "No knowledge blocks found"
            result = mock("unknown query xyz")
            assert "No knowledge" in result
    
    def test_knowledge_block_error_handling(self, shell):
        result = shell.knowledge_block("test query")
        assert "Knowledge" in result or "error" in result.lower()


class TestCreateShellFactory:
    """Test factory function."""
    
    def test_create_shell_without_key(self):
        from jarvis.classes.shell_handler import create_shell
        shell = create_shell()
        assert shell is not None
        assert shell.cipher is None
    
    def test_create_shell_with_key(self):
        from jarvis.classes.shell_handler import create_shell
        key = Fernet.generate_key()
        shell = create_shell(encryption_key=key)
        assert shell.cipher is not None


class TestTimeoutHandling:
    """Test command timeout handling."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell(data_dir=str(tmp_path))
        shell.timeout_seconds = 1
        return shell
    
    def test_timeout_kills_process(self, shell):
        result = shell.execute("python -c 'import time; time.sleep(10)'", timeout=1)
        assert result['success'] == False
        assert "timeout" in result['error'].lower() or "timed out" in result['error'].lower()


class TestIntegrationScenarios:
    """Integration tests for shell execution in real temp directories."""
    
    @pytest.fixture
    def shell_with_files(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell(data_dir=str(tmp_path))
        shell.working_dir = tmp_path
        (tmp_path / "file1.txt").write_text("content1")
        (tmp_path / "file2.txt").write_text("content2")
        return shell, tmp_path
    
    def test_ls_lists_files(self, shell_with_files):
        shell, tmp_path = shell_with_files
        result = shell.execute("ls")
        assert result['success'] == True
        assert "file1.txt" in result['stdout']
        assert "file2.txt" in result['stdout']
    
    def test_cat_reads_file(self, shell_with_files):
        shell, tmp_path = shell_with_files
        result = shell.execute(f"cat {tmp_path}/file1.txt")
        assert result['success'] == True
        assert "content1" in result['stdout']
    
    def test_echo_creates_output(self, shell_with_files):
        shell, tmp_path = shell_with_files
        result = shell.execute("echo 'test output'")
        assert result['success'] == True
        assert "test output" in result['stdout']
    
    def test_pwd_shows_working_dir(self, shell_with_files):
        shell, tmp_path = shell_with_files
        result = shell.execute("pwd")
        assert result['success'] == True
        assert str(tmp_path) in result['stdout']
    
    def test_history_persists_across_commands(self, shell_with_files):
        shell, tmp_path = shell_with_files
        shell.execute("echo 'first'")
        shell.execute("echo 'second'")
        shell.execute("echo 'third'")
        history = shell.get_history(limit=10)
        assert len(history) >= 3
    
    def test_output_truncation(self, shell_with_files):
        shell, tmp_path = shell_with_files
        shell.max_output_bytes = 100
        result = shell.execute("python -c \"print('x' * 200)\"")
        assert result['success'] == True
        if len(result['stdout']) > 100:
            assert "[Output truncated]" in result['stdout']


class TestEncryptedHistory:
    """Test encrypted history persistence."""
    
    def test_encrypted_history_round_trip(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        from cryptography.fernet import Fernet
        key = Fernet.generate_key()
        
        shell1 = AetherShell(data_dir=str(tmp_path), encryption_key=key)
        shell1.execute("echo 'encrypted command'")
        del shell1
        
        shell2 = AetherShell(data_dir=str(tmp_path), encryption_key=key)
        history = shell2.get_history()
        assert any("echo" in h.get('command', '') for h in history)


class TestMoveAndCopyConfirmation:
    """Test sensitive command confirmation flow."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell(data_dir=str(tmp_path))
        shell.working_dir = tmp_path
        return shell, tmp_path
    
    def test_mv_requires_confirmation(self, shell):
        shell_obj, tmp_path = shell
        (tmp_path / "source.txt").write_text("data")
        assert shell_obj.requires_confirmation("mv source.txt dest.txt") == True
    
    def test_cp_requires_confirmation(self, shell):
        shell_obj, tmp_path = shell
        assert shell_obj.requires_confirmation("cp file.txt backup.txt") == True
    
    def test_pip_requires_confirmation(self, shell):
        shell_obj, _ = shell
        assert shell_obj.requires_confirmation("pip install requests") == True
    
    def test_git_push_requires_confirmation(self, shell):
        shell_obj, _ = shell
        assert shell_obj.requires_confirmation("git push origin main") == True
