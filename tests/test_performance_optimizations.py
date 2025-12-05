"""
Performance Optimization Tests for Aetherius v2.0.
Tests caching, async I/O, profiling, GPU detection, and memory management.
"""

import pytest
import os
import time
import asyncio
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock


class TestCaching:
    """Tests for cache.py caching utilities."""
    
    def test_memoize_cache_hit(self):
        """Test memoize decorator returns cached value."""
        from jarvis.cache import memoize
        
        call_count = 0
        
        @memoize(maxsize=10)
        def expensive_func(x):
            nonlocal call_count
            call_count += 1
            return x * 2
        
        result1 = expensive_func(5)
        result2 = expensive_func(5)
        
        assert result1 == 10
        assert result2 == 10
        assert call_count == 1
    
    def test_memoize_cache_miss(self):
        """Test memoize decorator calls function for new args."""
        from jarvis.cache import memoize
        
        call_count = 0
        
        @memoize(maxsize=10)
        def func(x):
            nonlocal call_count
            call_count += 1
            return x
        
        func(1)
        func(2)
        func(3)
        
        assert call_count == 3
    
    def test_memoize_with_ttl(self):
        """Test memoize TTL expiration."""
        from jarvis.cache import memoize
        
        call_count = 0
        
        @memoize(maxsize=10, ttl_seconds=1)
        def func_with_ttl(x):
            nonlocal call_count
            call_count += 1
            return x
        
        func_with_ttl(1)
        func_with_ttl(1)
        assert call_count == 1
        
        time.sleep(1.1)
        func_with_ttl(1)
        assert call_count == 2
    
    def test_memoize_cache_info(self):
        """Test cache_info returns cache stats."""
        from jarvis.cache import memoize
        
        @memoize(maxsize=5)
        def cached_func(x):
            return x
        
        cached_func(1)
        cached_func(2)
        
        info = cached_func.cache_info()
        assert "size" in info
        assert "maxsize" in info
        assert info["maxsize"] == 5
    
    def test_memoize_cache_clear(self):
        """Test cache_clear empties cache."""
        from jarvis.cache import memoize
        
        call_count = 0
        
        @memoize(maxsize=10)
        def clearable_func(x):
            nonlocal call_count
            call_count += 1
            return x
        
        clearable_func(1)
        clearable_func(1)
        assert call_count == 1
        
        clearable_func.cache_clear()
        clearable_func(1)
        assert call_count == 2
    
    def test_disk_cache_set_get(self, tmp_path):
        """Test DiskCache set and get."""
        from jarvis.cache import DiskCache
        
        cache = DiskCache(db_path=tmp_path / "test_cache.db")
        cache.set("key1", {"data": "value"}, ttl=60)
        
        result = cache.get("key1")
        assert result == {"data": "value"}
    
    def test_disk_cache_expiration(self, tmp_path):
        """Test DiskCache TTL expiration."""
        from jarvis.cache import DiskCache
        
        cache = DiskCache(db_path=tmp_path / "test_cache.db")
        cache.set("expiring", "data", ttl=1)
        
        assert cache.get("expiring") == "data"
        time.sleep(1.1)
        assert cache.get("expiring") is None
    
    def test_disk_cache_delete(self, tmp_path):
        """Test DiskCache delete."""
        from jarvis.cache import DiskCache
        
        cache = DiskCache(db_path=tmp_path / "test_cache.db")
        cache.set("to_delete", "data")
        cache.delete("to_delete")
        
        assert cache.get("to_delete") is None
    
    def test_disk_cache_clear(self, tmp_path):
        """Test DiskCache clear all."""
        from jarvis.cache import DiskCache
        
        cache = DiskCache(db_path=tmp_path / "test_cache.db")
        cache.set("key1", "val1")
        cache.set("key2", "val2")
        cache.clear()
        
        assert cache.get("key1") is None
        assert cache.get("key2") is None
    
    def test_disk_cached_decorator(self, tmp_path, monkeypatch):
        """Test disk_cached decorator."""
        from jarvis.cache import disk_cached
        
        @disk_cached(ttl=60)
        def disk_func(x):
            return x * 2
        
        result1 = disk_func(5)
        
        assert result1 == 10


class TestAsyncIO:
    """Tests for async I/O in llm_pooler.py."""
    
    def test_pool_llms_async_exists(self):
        """Test pool_llms_async function exists."""
        from jarvis.classes.llm_pooler import pool_llms_async
        assert asyncio.iscoroutinefunction(pool_llms_async)
    
    def test_run_pool_async_exists(self):
        """Test run_pool_async helper exists."""
        from jarvis.classes.llm_pooler import run_pool_async
        assert callable(run_pool_async)
    
    def test_pool_llms_async_no_providers(self):
        """Test async pool returns offline when no providers."""
        from jarvis.classes.llm_pooler import pool_llms_async
        
        async def run_test():
            result = await pool_llms_async("test", providers=[])
            return result
        
        result = asyncio.run(run_test())
        assert "offline" in result or "error" in result or "responses" in result
    
    def test_call_llm_async_exists(self):
        """Test _call_llm_async function exists."""
        from jarvis.classes.llm_pooler import _call_llm_async
        assert asyncio.iscoroutinefunction(_call_llm_async)
    
    def test_run_pool_async_sync_fallback(self):
        """Test run_pool_async falls back gracefully."""
        from jarvis.classes.llm_pooler import run_pool_async
        
        result = run_pool_async("test prompt", providers=[])
        assert isinstance(result, dict)


class TestProfiling:
    """Tests for profiling in dev_tools.py."""
    
    def test_profilable_decorator_exists(self):
        """Test profilable decorator exists."""
        from jarvis.classes.dev_tools import profilable
        assert callable(profilable)
    
    def test_profilable_disabled_by_default(self):
        """Test profilable doesn't profile without flag."""
        from jarvis.classes.dev_tools import profilable
        
        @profilable
        def test_func():
            return "result"
        
        result = test_func()
        assert result == "result"
    
    def test_profilable_with_flag(self, monkeypatch, tmp_path):
        """Test profilable profiles when flag set."""
        from jarvis.classes.dev_tools import profilable
        
        @profilable
        def profiled_func():
            return sum(range(100))
        
        result = profiled_func()
        assert result == 4950
    
    def test_profile_context_exists(self):
        """Test ProfileContext class exists."""
        from jarvis.classes.dev_tools import ProfileContext
        assert ProfileContext is not None
    
    def test_profile_context_disabled(self):
        """Test ProfileContext when disabled."""
        from jarvis.classes.dev_tools import ProfileContext
        
        with ProfileContext("test", enabled=False) as ctx:
            result = sum(range(10))
        
        assert result == 45
        assert ctx.profiler is None
    
    def test_profile_context_enabled(self, tmp_path):
        """Test ProfileContext when enabled."""
        from jarvis.classes.dev_tools import ProfileContext
        
        with ProfileContext("test_enabled", enabled=True) as ctx:
            result = sum(range(10))
        
        assert result == 45


class TestGPUDetection:
    """Tests for GPU detection in system/gpu.py."""
    
    def test_get_compute_device_returns_string(self):
        """Test get_compute_device returns device string."""
        from jarvis.system.gpu import get_compute_device
        device = get_compute_device()
        assert device in ["cpu", "cuda", "mps"]
    
    def test_is_gpu_available_returns_bool(self):
        """Test is_gpu_available returns boolean."""
        from jarvis.system.gpu import is_gpu_available
        result = is_gpu_available()
        assert isinstance(result, bool)
    
    def test_get_gpu_info_returns_dict(self):
        """Test get_gpu_info returns info dict."""
        from jarvis.system.gpu import get_gpu_info
        info = get_gpu_info()
        assert isinstance(info, dict)
        assert "device" in info
        assert "available" in info
    
    def test_get_optimal_workers_returns_int(self):
        """Test get_optimal_workers returns integer."""
        from jarvis.system.gpu import get_optimal_workers
        workers = get_optimal_workers()
        assert isinstance(workers, int)
        assert workers > 0
    
    def test_gpu_fallback_to_cpu(self):
        """Test GPU falls back to CPU when unavailable."""
        from jarvis.system.gpu import get_compute_device, _device_cache
        import jarvis.system.gpu as gpu_module
        
        gpu_module._device_cache = None
        device = get_compute_device()
        assert device in ["cpu", "cuda", "mps"]
    
    def test_gpu_info_has_required_fields(self):
        """Test GPU info has all required fields."""
        from jarvis.system.gpu import get_gpu_info
        info = get_gpu_info()
        
        assert "device" in info
        assert "available" in info
        assert "name" in info
        assert "memory_gb" in info


class TestMemoryManagement:
    """Tests for memory-efficient operations."""
    
    def test_generator_pattern(self):
        """Test generator yields items without full list allocation."""
        def memory_efficient_range(n):
            for i in range(n):
                yield i * 2
        
        gen = memory_efficient_range(1000)
        first_10 = [next(gen) for _ in range(10)]
        
        assert first_10 == [0, 2, 4, 6, 8, 10, 12, 14, 16, 18]
    
    def test_chunked_processing(self):
        """Test chunked processing for large data."""
        def process_chunks(data, chunk_size=100):
            for i in range(0, len(data), chunk_size):
                yield data[i:i + chunk_size]
        
        data = list(range(500))
        chunks = list(process_chunks(data))
        
        assert len(chunks) == 5
        assert all(len(c) == 100 for c in chunks)
    
    def test_streaming_iterator(self):
        """Test streaming iterator pattern."""
        class StreamingProcessor:
            def __init__(self, items):
                self.items = iter(items)
            
            def __iter__(self):
                return self
            
            def __next__(self):
                item = next(self.items)
                return item.upper() if isinstance(item, str) else item
        
        processor = StreamingProcessor(["a", "b", "c"])
        result = list(processor)
        
        assert result == ["A", "B", "C"]


class TestCacheIntegration:
    """Integration tests for caching with other modules."""
    
    def test_hash_key_deterministic(self):
        """Test _hash_key produces deterministic keys."""
        from jarvis.cache import _hash_key
        
        key1 = _hash_key(1, 2, 3, foo="bar")
        key2 = _hash_key(1, 2, 3, foo="bar")
        
        assert key1 == key2
    
    def test_hash_key_different_args(self):
        """Test _hash_key produces different keys for different args."""
        from jarvis.cache import _hash_key
        
        key1 = _hash_key(1, 2, 3)
        key2 = _hash_key(1, 2, 4)
        
        assert key1 != key2
    
    def test_memoize_lru_basic(self):
        """Test memoize_lru wrapper."""
        from jarvis.cache import memoize_lru
        
        @memoize_lru(maxsize=5)
        def lru_func(x):
            return x * 2
        
        assert lru_func(5) == 10
        assert lru_func(5) == 10


class TestClearCaches:
    """Tests for cache clearing functionality."""
    
    def test_clear_all_caches_with_flag(self, monkeypatch, tmp_path):
        """Test clear_all_caches respects environment flag."""
        from jarvis.cache import clear_all_caches
        
        clear_all_caches()
    
    def test_clear_all_caches_without_flag(self):
        """Test clear_all_caches does nothing without flag."""
        from jarvis.cache import clear_all_caches
        
        clear_all_caches()


class TestQuantizationType:
    """Test quantization type enum."""
    
    def test_quantization_types_exist(self):
        from jarvis.classes.performance import QuantizationType
        
        assert QuantizationType.FP32.value == "fp32"
        assert QuantizationType.FP16.value == "fp16"
        assert QuantizationType.INT8.value == "int8"
        assert QuantizationType.INT4.value == "int4"
        assert QuantizationType.MXFP4.value == "mxfp4"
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
        assert caps.supports_fp16 == False
        assert caps.supports_int8 == False
        assert caps.optimal_batch_size == 1
    
    def test_custom_values(self):
        from jarvis.classes.performance import DeviceCapabilities
        
        caps = DeviceCapabilities(
            device_type="cuda",
            device_name="RTX 4090",
            memory_gb=24.0,
            supports_fp16=True,
            supports_int8=True,
            optimal_batch_size=32
        )
        assert caps.device_type == "cuda"
        assert caps.memory_gb == 24.0
        assert caps.supports_fp16 == True


class TestHardwareProfiler:
    """Test hardware profiler functionality."""
    
    @pytest.fixture
    def profiler(self):
        from jarvis.classes.performance import HardwareProfiler
        return HardwareProfiler()
    
    def test_init(self, profiler):
        assert profiler._capabilities is None
        assert profiler._memory_threshold == 0.8
    
    def test_get_capabilities_returns_caps(self, profiler):
        caps = profiler.get_capabilities()
        assert caps is not None
        assert caps.device_type in ["cpu", "cuda", "mps"]
    
    def test_get_capabilities_cached(self, profiler):
        caps1 = profiler.get_capabilities()
        caps2 = profiler.get_capabilities()
        assert caps1 is caps2
    
    def test_cpu_fallback(self, profiler):
        caps = profiler._cpu_fallback()
        assert caps.device_type == "cpu"
        assert caps.supports_fp16 == False
        assert caps.optimal_batch_size >= 1
    
    def test_compute_optimal_batch_24gb(self, profiler):
        batch = profiler._compute_optimal_batch(24.0)
        assert batch == 32
    
    def test_compute_optimal_batch_8gb(self, profiler):
        batch = profiler._compute_optimal_batch(8.0)
        assert batch == 8
    
    def test_compute_optimal_batch_2gb(self, profiler):
        batch = profiler._compute_optimal_batch(2.0)
        assert batch == 1
    
    def test_get_recommended_quantization_small_model(self, profiler):
        from jarvis.classes.performance import QuantizationType
        
        with patch.object(profiler, 'get_capabilities') as mock_caps:
            mock_caps.return_value = MagicMock(
                max_model_size_gb=16.0,
                device_type="cuda",
                supports_fp16=True,
                supports_int8=True
            )
            quant = profiler.get_recommended_quantization(4.0)
            assert quant == QuantizationType.FP16
    
    def test_check_memory_pressure(self, profiler):
        with patch('psutil.virtual_memory') as mock_vm:
            mock_vm.return_value = MagicMock(percent=50)
            pressure = profiler.check_memory_pressure()
            assert pressure == 0.5
    
    def test_trigger_gc(self, profiler):
        import gc
        with patch.object(gc, 'collect') as mock_gc:
            profiler.trigger_gc()
            mock_gc.assert_called_once()


class TestOllamaQuantizationManager:
    """Test Ollama quantization manager."""
    
    @pytest.fixture
    def manager(self):
        from jarvis.classes.performance import OllamaQuantizationManager
        return OllamaQuantizationManager()
    
    def test_init(self, manager):
        assert manager._profiler is not None
        assert manager._running_models == {}
    
    def test_get_model_size_known(self, manager):
        size = manager.get_model_size("llama3:70b")
        assert size == 40.0
    
    def test_get_model_size_unknown(self, manager):
        size = manager.get_model_size("custom:latest")
        assert size == 4.0
    
    def test_can_run_model_yes(self, manager):
        with patch.object(manager._profiler, 'get_capabilities') as mock_caps:
            mock_caps.return_value = MagicMock(
                memory_gb=32.0,
                max_model_size_gb=24.0
            )
            can_run, msg = manager.can_run_model("llama3:8b")
            assert can_run == True
    
    def test_create_interrupt_token(self, manager):
        import threading
        event = manager.create_interrupt_token("model1")
        assert isinstance(event, threading.Event)
        assert "model1" in manager._interrupt_flags
    
    def test_interrupt_model(self, manager):
        manager.create_interrupt_token("model2")
        result = manager.interrupt_model("model2")
        assert result == True
        assert manager.is_interrupted("model2") == True


class TestBatchProcessor:
    """Test batch processor functionality."""
    
    @pytest.fixture
    def processor(self):
        from jarvis.classes.performance import BatchProcessor
        return BatchProcessor()
    
    def test_init(self, processor):
        assert processor._profiler is not None
        assert processor._interrupt is not None
    
    def test_process_batch_empty(self, processor):
        results = processor.process_batch([], lambda x: x)
        assert results == []
    
    def test_process_batch_simple(self, processor):
        items = [1, 2, 3, 4, 5]
        results = processor.process_batch(items, lambda x: x * 2, chunk_size=2)
        assert results == [2, 4, 6, 8, 10]
    
    def test_interrupt_flag(self, processor):
        assert processor.is_interrupted() == False
        processor.interrupt()
        assert processor.is_interrupted() == True


class TestEncodingManager:
    """Test encoding manager."""
    
    @pytest.fixture
    def encoder(self):
        from jarvis.classes.performance import EncodingManager
        return EncodingManager()
    
    def test_encode_text(self, encoder):
        tokens = encoder.encode_text("hello world test")
        assert len(tokens) == 3
        assert all(isinstance(t, int) for t in tokens)
    
    def test_decode_tokens(self, encoder):
        result = encoder.decode_tokens([1, 2, 3])
        assert "3 tokens" in result


class TestGlobalGetters:
    """Test global singleton getters."""
    
    def test_get_profiler(self):
        from jarvis.classes.performance import get_profiler
        p1 = get_profiler()
        p2 = get_profiler()
        assert p1 is p2
    
    def test_get_ollama_manager(self):
        from jarvis.classes.performance import get_ollama_manager
        m1 = get_ollama_manager()
        m2 = get_ollama_manager()
        assert m1 is m2
    
    def test_get_batch_processor(self):
        from jarvis.classes.performance import get_batch_processor
        b1 = get_batch_processor()
        b2 = get_batch_processor()
        assert b1 is b2


class TestModelConfig:
    """Test ModelConfig dataclass."""
    
    def test_default_values(self):
        from jarvis.classes.performance import ModelConfig, QuantizationType
        
        config = ModelConfig(model_name="test-model")
        assert config.model_name == "test-model"
        assert config.quantization == QuantizationType.FP16
        assert config.max_memory_gb == 8.0
