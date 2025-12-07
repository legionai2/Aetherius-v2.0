"""
Tests for jarvis/utils.py
"""

import pytest
import os
import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestUtilsImport:
    """Test utils module import."""
    
    def test_import_utils(self):
        from jarvis import utils
        assert utils is not None
    
    def test_has_retry_decorator(self):
        from jarvis.utils import retry_with_exponential_backoff
        assert callable(retry_with_exponential_backoff)
    
    def test_has_get_key(self):
        from jarvis.utils import get_key
        assert callable(get_key)
    
    def test_has_load_memory(self):
        from jarvis.utils import load_memory
        assert callable(load_memory)
    
    def test_has_save_memory(self):
        from jarvis.utils import save_memory
        assert callable(save_memory)
    
    def test_has_call_llm(self):
        from jarvis.utils import call_llm
        assert callable(call_llm)


class TestRetryDecorator:
    """Test retry_with_exponential_backoff decorator."""
    
    def test_retry_success_first_try(self):
        from jarvis.utils import retry_with_exponential_backoff
        
        @retry_with_exponential_backoff(max_retries=3)
        def good_func():
            return "success"
        
        result = good_func()
        assert result == "success"
    
    def test_retry_eventual_success(self):
        from jarvis.utils import retry_with_exponential_backoff
        
        attempts = [0]
        
        @retry_with_exponential_backoff(max_retries=3, initial_delay=0.01)
        def flaky_func():
            attempts[0] += 1
            if attempts[0] < 2:
                raise ValueError("Not yet")
            return "success"
        
        result = flaky_func()
        assert result == "success"
        assert attempts[0] == 2


class TestMemoryFunctions:
    """Test memory functions."""
    
    def test_get_key(self):
        from jarvis.utils import get_key
        key = get_key()
        assert key is not None
        assert isinstance(key, bytes)


class TestConstants:
    """Test configuration constants."""
    
    def test_has_xai_api_key(self):
        from jarvis.utils import XAI_API_KEY
        assert XAI_API_KEY is not None or XAI_API_KEY == ""
    
    def test_has_use_ollama(self):
        from jarvis.utils import USE_OLLAMA
        assert isinstance(USE_OLLAMA, bool)
    
    def test_has_grok_model(self):
        from jarvis.utils import GROK_MODEL
        assert isinstance(GROK_MODEL, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
