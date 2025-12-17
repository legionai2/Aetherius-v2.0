"""
Comprehensive tests for jarvis/utils.py
Targets: Core utility functions
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestUtilsImport:
    """Test utils module imports."""
    
    def test_utils_import(self):
        from jarvis import utils
        assert utils is not None
    
    def test_constants_import(self):
        from jarvis.utils import COMPAT_MODE, XAI_API_KEY
        assert isinstance(COMPAT_MODE, bool)
    
    def test_config_constants(self):
        from jarvis.utils import USE_OLLAMA, OLLAMA_MODEL, OLLAMA_HOST, GROK_MODEL
        assert isinstance(USE_OLLAMA, bool)
        assert isinstance(OLLAMA_MODEL, str)
        assert isinstance(OLLAMA_HOST, str)
        assert isinstance(GROK_MODEL, str)
    
    def test_user_config_constants(self):
        from jarvis.utils import AETHERIUS_USERNAME, AETHERIUS_LOCATION, AETHERIUS_FORMALITY
        assert isinstance(AETHERIUS_FORMALITY, str)


class TestRetryDecorator:
    """Test retry_with_exponential_backoff decorator."""
    
    def test_retry_decorator_success(self):
        from jarvis.utils import retry_with_exponential_backoff
        
        @retry_with_exponential_backoff(max_retries=3, initial_delay=0.01)
        def success_func():
            return "success"
        
        result = success_func()
        assert result == "success"
    
    def test_retry_decorator_eventual_success(self):
        from jarvis.utils import retry_with_exponential_backoff
        
        call_count = [0]
        
        @retry_with_exponential_backoff(max_retries=3, initial_delay=0.01)
        def eventual_success():
            call_count[0] += 1
            if call_count[0] < 2:
                raise ValueError("Temporary error")
            return "success"
        
        result = eventual_success()
        assert result == "success"
        assert call_count[0] == 2


class TestGetKey:
    """Test get_key function."""
    
    def test_get_key(self):
        from jarvis.utils import get_key
        key = get_key()
        assert key is not None
        assert len(key) > 0


class TestMemoryFile:
    """Test memory file configuration."""
    
    def test_memory_file_constants(self):
        from jarvis.utils import MEMORY_FILE_NEW, MEMORY_FILE_LEGACY, MEMORY_FILE
        assert MEMORY_FILE_NEW == "aetherius_memory.enc"
        assert MEMORY_FILE_LEGACY == "jarvis_memory.enc"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
