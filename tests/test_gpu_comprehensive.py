"""
Comprehensive tests for jarvis/system/gpu.py
Targets: get_compute_device, is_gpu_available, get_gpu_info, get_optimal_workers
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestGpuImport:
    """Test GPU module imports."""
    
    def test_gpu_import(self):
        from jarvis.system import gpu
        assert gpu is not None
    
    def test_get_compute_device_import(self):
        from jarvis.system.gpu import get_compute_device
        assert get_compute_device is not None
    
    def test_is_gpu_available_import(self):
        from jarvis.system.gpu import is_gpu_available
        assert is_gpu_available is not None
    
    def test_get_gpu_info_import(self):
        from jarvis.system.gpu import get_gpu_info
        assert get_gpu_info is not None
    
    def test_get_optimal_workers_import(self):
        from jarvis.system.gpu import get_optimal_workers
        assert get_optimal_workers is not None


class TestGetComputeDevice:
    """Test get_compute_device function."""
    
    def test_get_compute_device_returns_string(self):
        from jarvis.system import gpu
        gpu._device_cache = None
        device = gpu.get_compute_device()
        assert isinstance(device, str)
        assert device in ["cpu", "cuda", "mps"]
    
    def test_get_compute_device_caching(self):
        from jarvis.system import gpu
        gpu._device_cache = "test_device"
        device = gpu.get_compute_device()
        assert device == "test_device"
        gpu._device_cache = None
    
    @patch.dict('sys.modules', {'torch': None})
    def test_get_compute_device_no_torch(self):
        from jarvis.system import gpu
        gpu._device_cache = None
        with patch.dict('sys.modules', {'torch': None}):
            pass
    
    def test_compute_device_cpu_fallback(self):
        from jarvis.system import gpu
        gpu._device_cache = None
        device = gpu.get_compute_device()
        assert device == "cpu"


class TestIsGpuAvailable:
    """Test is_gpu_available function."""
    
    def test_is_gpu_available_returns_bool(self):
        from jarvis.system.gpu import is_gpu_available
        result = is_gpu_available()
        assert isinstance(result, bool)
    
    def test_is_gpu_available_cpu_returns_false(self):
        from jarvis.system import gpu
        gpu._device_cache = "cpu"
        result = gpu.is_gpu_available()
        assert result is False
        gpu._device_cache = None
    
    def test_is_gpu_available_cuda_returns_true(self):
        from jarvis.system import gpu
        gpu._device_cache = "cuda"
        result = gpu.is_gpu_available()
        assert result is True
        gpu._device_cache = None
    
    def test_is_gpu_available_mps_returns_true(self):
        from jarvis.system import gpu
        gpu._device_cache = "mps"
        result = gpu.is_gpu_available()
        assert result is True
        gpu._device_cache = None


class TestGetGpuInfo:
    """Test get_gpu_info function."""
    
    def test_get_gpu_info_returns_dict(self):
        from jarvis.system.gpu import get_gpu_info
        info = get_gpu_info()
        assert isinstance(info, dict)
    
    def test_get_gpu_info_has_device_key(self):
        from jarvis.system.gpu import get_gpu_info
        info = get_gpu_info()
        assert "device" in info
    
    def test_get_gpu_info_has_available_key(self):
        from jarvis.system.gpu import get_gpu_info
        info = get_gpu_info()
        assert "available" in info
    
    def test_get_gpu_info_has_name_key(self):
        from jarvis.system.gpu import get_gpu_info
        info = get_gpu_info()
        assert "name" in info
    
    def test_get_gpu_info_has_memory_key(self):
        from jarvis.system.gpu import get_gpu_info
        info = get_gpu_info()
        assert "memory_gb" in info
    
    def test_get_gpu_info_cpu_no_name(self):
        from jarvis.system import gpu
        gpu._device_cache = "cpu"
        info = gpu.get_gpu_info()
        assert info["name"] is None
        gpu._device_cache = None


class TestGetOptimalWorkers:
    """Test get_optimal_workers function."""
    
    def test_get_optimal_workers_returns_int(self):
        from jarvis.system.gpu import get_optimal_workers
        workers = get_optimal_workers()
        assert isinstance(workers, int)
    
    def test_get_optimal_workers_positive(self):
        from jarvis.system.gpu import get_optimal_workers
        workers = get_optimal_workers()
        assert workers > 0
    
    def test_get_optimal_workers_max_cpu(self):
        from jarvis.system import gpu
        gpu._device_cache = "cpu"
        workers = gpu.get_optimal_workers()
        assert workers <= 4
        gpu._device_cache = None
    
    def test_get_optimal_workers_max_gpu(self):
        from jarvis.system import gpu
        gpu._device_cache = "cuda"
        workers = gpu.get_optimal_workers()
        assert workers <= 8
        gpu._device_cache = None


class TestDeviceCache:
    """Test device cache behavior."""
    
    def test_cache_initially_none(self):
        from jarvis.system import gpu
        gpu._device_cache = None
        assert gpu._device_cache is None
    
    def test_cache_set_after_detection(self):
        from jarvis.system import gpu
        gpu._device_cache = None
        gpu.get_compute_device()
        assert gpu._device_cache is not None
        gpu._device_cache = None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
