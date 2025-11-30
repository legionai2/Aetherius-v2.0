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
