"""
Comprehensive tests for jarvis/cache.py
Targets: memoize, memoize_lru, DiskCache, _hash_key
"""

import pytest
import sys
import os
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestCacheImport:
    """Test cache module imports."""
    
    def test_cache_import(self):
        from jarvis import cache
        assert cache is not None
    
    def test_memoize_import(self):
        from jarvis.cache import memoize
        assert memoize is not None
    
    def test_memoize_lru_import(self):
        from jarvis.cache import memoize_lru
        assert memoize_lru is not None


class TestHashKey:
    """Test _hash_key function."""
    
    def test_hash_key_basic(self):
        from jarvis.cache import _hash_key
        key = _hash_key("arg1", "arg2")
        assert len(key) == 32
    
    def test_hash_key_same_args(self):
        from jarvis.cache import _hash_key
        key1 = _hash_key("test", 123)
        key2 = _hash_key("test", 123)
        assert key1 == key2
    
    def test_hash_key_different_args(self):
        from jarvis.cache import _hash_key
        key1 = _hash_key("test1")
        key2 = _hash_key("test2")
        assert key1 != key2
    
    def test_hash_key_with_kwargs(self):
        from jarvis.cache import _hash_key
        key = _hash_key("arg", key="value")
        assert len(key) == 32


class TestMemoize:
    """Test memoize decorator."""
    
    def test_memoize_caches_result(self):
        from jarvis.cache import memoize
        
        call_count = [0]
        
        @memoize(maxsize=128)
        def expensive_func(x):
            call_count[0] += 1
            return x * 2
        
        result1 = expensive_func(5)
        result2 = expensive_func(5)
        
        assert result1 == 10
        assert result2 == 10
        assert call_count[0] == 1
    
    def test_memoize_different_args(self):
        from jarvis.cache import memoize
        
        call_count = [0]
        
        @memoize()
        def func(x):
            call_count[0] += 1
            return x
        
        func(1)
        func(2)
        
        assert call_count[0] == 2
    
    def test_memoize_cache_clear(self):
        from jarvis.cache import memoize
        
        @memoize()
        def func(x):
            return x
        
        func(1)
        func.cache_clear()
        info = func.cache_info()
        assert info["size"] == 0
    
    def test_memoize_with_ttl(self):
        from jarvis.cache import memoize
        
        @memoize(ttl_seconds=0.1)
        def func(x):
            return x
        
        func(1)
        time.sleep(0.15)
        func(1)


class TestMemoizeLru:
    """Test memoize_lru decorator."""
    
    def test_memoize_lru_basic(self):
        from jarvis.cache import memoize_lru
        
        @memoize_lru(maxsize=10)
        def func(x):
            return x * 2
        
        result = func(5)
        assert result == 10


class TestCacheDir:
    """Test cache directory setup."""
    
    def test_cache_dir_exists(self):
        from jarvis.cache import CACHE_DIR
        assert CACHE_DIR is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
