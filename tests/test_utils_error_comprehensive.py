"""
Comprehensive tests for jarvis/utils_error.py
Targets: safe_tool_call decorator, validate_module, log_tool_error, meme errors
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestUtilsErrorImport:
    """Test utils_error module imports."""
    
    def test_utils_error_import(self):
        from jarvis import utils_error
        assert utils_error is not None
    
    def test_safe_tool_call_import(self):
        from jarvis.utils_error import safe_tool_call
        assert safe_tool_call is not None
    
    def test_validate_module_import(self):
        from jarvis.utils_error import validate_module
        assert validate_module is not None
    
    def test_log_tool_error_import(self):
        from jarvis.utils_error import log_tool_error
        assert log_tool_error is not None


class TestSafeToolCall:
    """Test safe_tool_call decorator."""
    
    def test_decorator_on_success(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool")
        def success_func():
            return "Success!"
        
        result = success_func()
        assert result == "Success!"
    
    def test_decorator_catches_attribute_error(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool")
        def attr_error_func():
            raise AttributeError("Test error")
        
        result = attr_error_func()
        assert "TestTool" in result
        assert "not available" in result.lower() or "error" in result.lower()
    
    def test_decorator_catches_type_error(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool")
        def type_error_func():
            raise TypeError("Invalid type")
        
        result = type_error_func()
        assert "TestTool" in result
        assert "parameter" in result.lower() or "invalid" in result.lower()
    
    def test_decorator_catches_value_error(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool")
        def value_error_func():
            raise ValueError("Bad value")
        
        result = value_error_func()
        assert "TestTool" in result
        assert "value" in result.lower() or "invalid" in result.lower()
    
    def test_decorator_catches_file_not_found(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool")
        def fnf_error_func():
            raise FileNotFoundError("Missing file")
        
        result = fnf_error_func()
        assert "TestTool" in result
        assert "file" in result.lower() or "not found" in result.lower()
    
    def test_decorator_catches_permission_error(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool")
        def perm_error_func():
            raise PermissionError("Access denied")
        
        result = perm_error_func()
        assert "TestTool" in result
        assert "permission" in result.lower() or "denied" in result.lower()
    
    def test_decorator_catches_generic_exception(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool", "Custom error message")
        def generic_error_func():
            raise RuntimeError("Something went wrong")
        
        result = generic_error_func()
        assert "Custom error message" in result or "Something went wrong" in result
    
    def test_decorator_preserves_function_name(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool")
        def my_function():
            return "result"
        
        assert my_function.__name__ == "my_function"
    
    def test_decorator_with_args(self):
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("TestTool")
        def func_with_args(a, b, c=3):
            return a + b + c
        
        result = func_with_args(1, 2, c=4)
        assert result == 7


class TestValidateModule:
    """Test validate_module function."""
    
    def test_validate_none_module(self):
        from jarvis.utils_error import validate_module
        result = validate_module(None, "TestModule")
        assert result is False
    
    def test_validate_valid_module(self):
        from jarvis.utils_error import validate_module
        mock_module = Mock()
        result = validate_module(mock_module, "TestModule")
        assert result is True
    
    def test_validate_empty_object(self):
        from jarvis.utils_error import validate_module
        result = validate_module({}, "TestModule")
        assert result is True
    
    def test_validate_string(self):
        from jarvis.utils_error import validate_module
        result = validate_module("not_none", "TestModule")
        assert result is True


class TestLogToolError:
    """Test log_tool_error function."""
    
    def test_log_basic_error(self):
        from jarvis.utils_error import log_tool_error
        error = Exception("Test error")
        log_tool_error("TestTool", error)
    
    def test_log_error_with_context(self):
        from jarvis.utils_error import log_tool_error
        error = ValueError("Bad value")
        context = {"input": "test", "user": "admin"}
        log_tool_error("TestTool", error, context)
    
    def test_log_error_empty_context(self):
        from jarvis.utils_error import log_tool_error
        error = RuntimeError("Failure")
        log_tool_error("TestTool", error, {})


class TestVoidPupConstants:
    """Test Void Pup meme constants."""
    
    def test_void_pup_ascii_exists(self):
        from jarvis.utils_error import VOID_PUP_ASCII
        assert isinstance(VOID_PUP_ASCII, str)
        assert len(VOID_PUP_ASCII) > 0
    
    def test_void_pup_phrases_exists(self):
        from jarvis.utils_error import VOID_PUP_PHRASES
        assert isinstance(VOID_PUP_PHRASES, dict)
        assert "minor" in VOID_PUP_PHRASES
        assert "medium" in VOID_PUP_PHRASES
        assert "serious" in VOID_PUP_PHRASES
    
    def test_phrases_are_lists(self):
        from jarvis.utils_error import VOID_PUP_PHRASES
        assert isinstance(VOID_PUP_PHRASES["minor"], list)
        assert isinstance(VOID_PUP_PHRASES["medium"], list)
        assert isinstance(VOID_PUP_PHRASES["serious"], list)


class TestGetMemeError:
    """Test get_meme_error function."""
    
    def test_get_meme_error_minor(self):
        from jarvis.utils_error import get_meme_error
        result = get_meme_error("minor")
        assert isinstance(result, str)
    
    def test_get_meme_error_medium(self):
        from jarvis.utils_error import get_meme_error
        result = get_meme_error("medium")
        assert isinstance(result, str)
    
    def test_get_meme_error_serious(self):
        from jarvis.utils_error import get_meme_error
        result = get_meme_error("serious")
        assert isinstance(result, str)
    
    def test_get_meme_error_with_pup(self):
        from jarvis.utils_error import get_meme_error, VOID_PUP_ASCII
        result = get_meme_error("minor", include_pup=True)
        assert VOID_PUP_ASCII in result
    
    def test_get_meme_error_without_pup(self):
        from jarvis.utils_error import get_meme_error, VOID_PUP_ASCII
        result = get_meme_error("medium", include_pup=False)
        assert VOID_PUP_ASCII not in result
    
    def test_get_meme_error_invalid_severity(self):
        from jarvis.utils_error import get_meme_error
        result = get_meme_error("invalid_severity")
        assert isinstance(result, str)


class TestFormatMemeError:
    """Test format_meme_error function."""
    
    def test_format_minor_error(self):
        from jarvis.utils_error import format_meme_error
        result = format_meme_error("Connection failed", "minor")
        assert "Connection failed" in result
        assert "Details" in result
    
    def test_format_medium_error(self):
        from jarvis.utils_error import format_meme_error
        result = format_meme_error("Database error", "medium")
        assert "Database error" in result
    
    def test_format_serious_error(self):
        from jarvis.utils_error import format_meme_error
        result = format_meme_error("Critical failure", "serious")
        assert "Critical failure" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
