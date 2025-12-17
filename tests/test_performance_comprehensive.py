"""
Comprehensive tests for jarvis/classes/performance.py
Targets: HardwareProfiler, QuantizationType, DeviceCapabilities, ModelConfig
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestPerformanceImport:
    """Test performance module imports."""
    
    def test_performance_import(self):
        from jarvis.classes import performance
        assert performance is not None
    
    def test_quantization_type_import(self):
        from jarvis.classes.performance import QuantizationType
        assert QuantizationType is not None
    
    def test_device_capabilities_import(self):
        from jarvis.classes.performance import DeviceCapabilities
        assert DeviceCapabilities is not None
    
    def test_model_config_import(self):
        from jarvis.classes.performance import ModelConfig
        assert ModelConfig is not None
    
    def test_hardware_profiler_import(self):
        from jarvis.classes.performance import HardwareProfiler
        assert HardwareProfiler is not None


class TestQuantizationType:
    """Test QuantizationType enum."""
    
    def test_fp32(self):
        from jarvis.classes.performance import QuantizationType
        assert QuantizationType.FP32.value == "fp32"
    
    def test_fp16(self):
        from jarvis.classes.performance import QuantizationType
        assert QuantizationType.FP16.value == "fp16"
    
    def test_int8(self):
        from jarvis.classes.performance import QuantizationType
        assert QuantizationType.INT8.value == "int8"
    
    def test_int4(self):
        from jarvis.classes.performance import QuantizationType
        assert QuantizationType.INT4.value == "int4"
    
    def test_mxfp4(self):
        from jarvis.classes.performance import QuantizationType
        assert QuantizationType.MXFP4.value == "mxfp4"
    
    def test_gguf_types(self):
        from jarvis.classes.performance import QuantizationType
        assert QuantizationType.GGUF_Q4.value == "gguf_q4"
        assert QuantizationType.GGUF_Q5.value == "gguf_q5"
        assert QuantizationType.GGUF_Q8.value == "gguf_q8"


class TestDeviceCapabilities:
    """Test DeviceCapabilities dataclass."""
    
    def test_default_values(self):
        from jarvis.classes.performance import DeviceCapabilities
        caps = DeviceCapabilities()
        assert caps.device_type == "cpu"
        assert caps.device_name == "Unknown"
        assert caps.memory_gb == 0.0
    
    def test_custom_values(self):
        from jarvis.classes.performance import DeviceCapabilities
        caps = DeviceCapabilities(
            device_type="cuda",
            device_name="RTX 4090",
            memory_gb=24.0,
            supports_fp16=True
        )
        assert caps.device_type == "cuda"
        assert caps.device_name == "RTX 4090"
        assert caps.memory_gb == 24.0
        assert caps.supports_fp16 is True


class TestModelConfig:
    """Test ModelConfig dataclass."""
    
    def test_default_values(self):
        from jarvis.classes.performance import ModelConfig, QuantizationType
        config = ModelConfig(model_name="test-model")
        assert config.model_name == "test-model"
        assert config.quantization == QuantizationType.FP16
        assert config.max_memory_gb == 8.0
    
    def test_custom_values(self):
        from jarvis.classes.performance import ModelConfig, QuantizationType
        config = ModelConfig(
            model_name="large-model",
            quantization=QuantizationType.INT8,
            max_memory_gb=16.0,
            offload_to_cpu=True
        )
        assert config.model_name == "large-model"
        assert config.quantization == QuantizationType.INT8
        assert config.max_memory_gb == 16.0
        assert config.offload_to_cpu is True


class TestHardwareProfiler:
    """Test HardwareProfiler class."""
    
    def test_init(self):
        from jarvis.classes.performance import HardwareProfiler
        profiler = HardwareProfiler()
        assert profiler._capabilities is None
    
    def test_get_capabilities(self):
        from jarvis.classes.performance import HardwareProfiler
        profiler = HardwareProfiler()
        caps = profiler.get_capabilities()
        assert caps is not None
        assert caps.device_type in ["cpu", "cuda", "mps"]
    
    def test_get_capabilities_cached(self):
        from jarvis.classes.performance import HardwareProfiler
        profiler = HardwareProfiler()
        caps1 = profiler.get_capabilities()
        caps2 = profiler.get_capabilities()
        assert caps1 is caps2
    
    def test_get_capabilities_refresh(self):
        from jarvis.classes.performance import HardwareProfiler
        profiler = HardwareProfiler()
        caps1 = profiler.get_capabilities()
        caps2 = profiler.get_capabilities(refresh=True)
        assert caps1.device_type == caps2.device_type


class TestDetectCapabilities:
    """Test capability detection."""
    
    def test_detect_returns_capabilities(self):
        from jarvis.classes.performance import HardwareProfiler
        profiler = HardwareProfiler()
        caps = profiler._detect_capabilities()
        assert caps is not None
        assert caps.device_type in ["cpu", "cuda", "mps"]
    
    def test_detect_cpu_fallback(self):
        from jarvis.classes.performance import HardwareProfiler, DeviceCapabilities
        profiler = HardwareProfiler()
        with patch.object(profiler, '_detect_capabilities') as mock_detect:
            mock_detect.return_value = DeviceCapabilities(device_type="cpu")
            caps = profiler.get_capabilities(refresh=True)
            assert caps.device_type == "cpu"


class TestMemoryManagement:
    """Test memory management utilities."""
    
    def test_get_system_memory(self):
        from jarvis.classes.performance import HardwareProfiler
        profiler = HardwareProfiler()
        if hasattr(profiler, '_get_system_memory'):
            memory = profiler._get_system_memory()
            assert memory > 0
    
    def test_compute_optimal_batch(self):
        from jarvis.classes.performance import HardwareProfiler
        profiler = HardwareProfiler()
        if hasattr(profiler, '_compute_optimal_batch'):
            batch = profiler._compute_optimal_batch(8.0)
            assert batch > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
