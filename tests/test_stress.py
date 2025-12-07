"""
Stress Testing for Aetherius v2.0.
Simulates load testing for key endpoints and modules.
"""

import pytest
import time
import threading
import sys
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jarvis.classes.keybindings import KeyBindingsManager
from jarvis.classes.shell_handler import AetherShell
from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext, RiskLevel


class TestLoadSimulation:
    """Simulate concurrent load on key components."""
    
    @pytest.fixture
    def keybinds_manager(self, tmp_path):
        return KeyBindingsManager(str(tmp_path / "data"))
    
    @pytest.fixture
    def shell_handler(self, tmp_path):
        return AetherShell(str(tmp_path / "data"))
    
    def test_concurrent_keybind_reads(self, keybinds_manager):
        """Simulate 50 concurrent reads to keybindings."""
        results = []
        errors = []
        
        def read_bindings():
            try:
                bindings = keybinds_manager.get_all()
                results.append(len(bindings))
            except Exception as e:
                errors.append(str(e))
        
        threads = [threading.Thread(target=read_bindings) for _ in range(50)]
        start = time.time()
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        elapsed = time.time() - start
        
        assert len(errors) == 0, f"Errors: {errors}"
        assert len(results) == 50
        assert elapsed < 5.0, f"50 concurrent reads took {elapsed:.2f}s (>5s is too slow)"
        print(f"Stress test: 50 concurrent keybind reads in {elapsed:.3f}s ({50/elapsed:.1f} RPS)")
    
    def test_concurrent_keybind_writes(self, keybinds_manager):
        """Simulate 20 concurrent writes to keybindings."""
        results = []
        errors = []
        
        def write_binding(i):
            try:
                success, msg = keybinds_manager.set(f"stress_action_{i}", f"Ctrl+Shift+{i % 10}")
                results.append(success)
            except Exception as e:
                errors.append(str(e))
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            start = time.time()
            futures = [executor.submit(write_binding, i) for i in range(20)]
            for f in as_completed(futures):
                pass
            elapsed = time.time() - start
        
        assert len(errors) == 0, f"Errors: {errors}"
        assert elapsed < 10.0, f"20 concurrent writes took {elapsed:.2f}s"
        print(f"Stress test: 20 concurrent keybind writes in {elapsed:.3f}s ({20/elapsed:.1f} RPS)")
    
    def test_shell_command_safety_validation_load(self, shell_handler):
        """Stress test shell command safety validation."""
        test_commands = [
            "ls -la",
            "echo hello",
            "pwd",
            "cat file.txt",
            "grep pattern file",
            "sudo rm -rf /",
            "rm -rf /*",
            "ls && rm -rf /",
            "echo $(whoami)",
        ]
        
        results = []
        start = time.time()
        
        for _ in range(100):
            for cmd in test_commands:
                is_safe, reason = shell_handler.is_command_safe(cmd)
                results.append((cmd, is_safe))
        
        elapsed = time.time() - start
        total_checks = len(results)
        
        assert elapsed < 2.0, f"{total_checks} safety checks took {elapsed:.2f}s"
        print(f"Stress test: {total_checks} shell safety checks in {elapsed:.3f}s ({total_checks/elapsed:.0f}/s)")
        
        safe_count = sum(1 for _, safe in results if safe)
        blocked_count = total_checks - safe_count
        print(f"  Safe: {safe_count}, Blocked: {blocked_count}")
    
    def test_ooda_loop_performance(self):
        """Stress test OODA loop reasoning."""
        context = ReasoningContext(
            query="Test performance",
            tools=["search", "analyze"],
            constraints=["be fast"],
            risk_level=RiskLevel.LOW
        )
        
        start = time.time()
        results = []
        
        for i in range(100):
            result = OODA_loop(f"Test query {i}", context)
            results.append(result)
        
        elapsed = time.time() - start
        
        assert len(results) == 100
        assert elapsed < 1.0, f"100 OODA loops took {elapsed:.2f}s"
        print(f"Stress test: 100 OODA loops in {elapsed:.3f}s ({100/elapsed:.0f}/s)")


class TestMemoryLeakDetection:
    """Check for memory leaks during repeated operations."""
    
    def test_keybind_memory_stability(self, tmp_path):
        """Ensure keybind operations don't leak memory."""
        import gc
        
        gc.collect()
        initial_objects = len(gc.get_objects())
        
        for _ in range(50):
            manager = KeyBindingsManager(str(tmp_path / f"data_{_}"))
            manager.set("test_action", "Ctrl+T")
            manager.get_all()
            del manager
        
        gc.collect()
        final_objects = len(gc.get_objects())
        growth = final_objects - initial_objects
        
        assert growth < 5000, f"Object count grew by {growth} (possible memory leak)"
        print(f"Memory test: Object growth after 50 cycles: {growth}")


class TestLatencyBenchmarks:
    """Measure latency for critical operations."""
    
    def test_keybind_get_latency(self, tmp_path):
        """Benchmark keybind retrieval latency."""
        manager = KeyBindingsManager(str(tmp_path / "data"))
        manager.set("bench_action", "Ctrl+B")
        
        latencies = []
        for _ in range(1000):
            start = time.perf_counter()
            manager.get_all()
            latencies.append((time.perf_counter() - start) * 1000)
        
        avg = sum(latencies) / len(latencies)
        p99 = sorted(latencies)[int(len(latencies) * 0.99)]
        
        assert avg < 10, f"Average latency {avg:.2f}ms is too high"
        assert p99 < 50, f"P99 latency {p99:.2f}ms is too high"
        print(f"Latency test: get_all avg={avg:.2f}ms, p99={p99:.2f}ms")
    
    def test_shell_safety_check_latency(self, tmp_path):
        """Benchmark shell safety check latency."""
        shell = AetherShell(str(tmp_path / "data"))
        
        latencies = []
        for _ in range(1000):
            start = time.perf_counter()
            shell.is_command_safe("ls -la /home/user")
            latencies.append((time.perf_counter() - start) * 1000)
        
        avg = sum(latencies) / len(latencies)
        p99 = sorted(latencies)[int(len(latencies) * 0.99)]
        
        assert avg < 1, f"Average latency {avg:.2f}ms is too high"
        print(f"Latency test: safety_check avg={avg:.3f}ms, p99={p99:.3f}ms")


class TestEndpointStress:
    """Simulate API endpoint stress testing."""
    
    def test_api_endpoint_simulation(self, tmp_path):
        """Simulate rapid API calls."""
        manager = KeyBindingsManager(str(tmp_path / "data"))
        
        operations = [
            lambda: manager.get_all(),
            lambda: manager.set("test_action", "Ctrl+T"),
            lambda: manager.validate_bind("Ctrl+X"),
            lambda: manager.export_json(),
        ]
        
        start = time.time()
        results = []
        
        for _ in range(100):
            for op in operations:
                try:
                    result = op()
                    results.append(True)
                except Exception as e:
                    results.append(False)
        
        elapsed = time.time() - start
        success_rate = sum(results) / len(results) * 100
        rps = len(results) / elapsed
        
        assert success_rate > 95, f"Success rate {success_rate:.1f}% is too low"
        print(f"API stress: {len(results)} ops in {elapsed:.2f}s ({rps:.0f} RPS), {success_rate:.1f}% success")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
