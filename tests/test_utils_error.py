"""
Tests for jarvis/utils_error.py - Error handling utilities.
"""
import pytest
from unittest.mock import MagicMock, patch


class TestSafeToolCall:
    """Test safe_tool_call decorator."""
    
    def test_decorator_returns_function(self):
        """Test decorator returns callable."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool")
        def my_func():
            return "success"
        
        assert callable(my_func)
    
    def test_successful_execution(self):
        """Test successful tool execution returns result."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool")
        def my_func():
            return "result"
        
        result = my_func()
        assert result == "result"
    
    def test_attribute_error_handled(self):
        """Test AttributeError returns friendly message."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool")
        def my_func():
            raise AttributeError("missing attribute")
        
        result = my_func()
        assert "not available" in result.lower() or "initialization" in result.lower()
    
    def test_type_error_handled(self):
        """Test TypeError returns friendly message."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool")
        def my_func():
            raise TypeError("bad type")
        
        result = my_func()
        assert "invalid" in result.lower() or "parameters" in result.lower()
    
    def test_value_error_handled(self):
        """Test ValueError returns friendly message."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool")
        def my_func():
            raise ValueError("bad value")
        
        result = my_func()
        assert "invalid" in result.lower() or "value" in result.lower()
    
    def test_file_not_found_handled(self):
        """Test FileNotFoundError returns friendly message."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool")
        def my_func():
            raise FileNotFoundError("file missing")
        
        result = my_func()
        assert "not found" in result.lower() or "file" in result.lower()
    
    def test_permission_error_handled(self):
        """Test PermissionError returns friendly message."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool")
        def my_func():
            raise PermissionError("access denied")
        
        result = my_func()
        assert "denied" in result.lower() or "permission" in result.lower()
    
    def test_generic_exception_handled(self):
        """Test generic exceptions are caught."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool", "Custom error")
        def my_func():
            raise RuntimeError("unexpected")
        
        result = my_func()
        assert isinstance(result, str)
    
    def test_preserves_function_args(self):
        """Test decorated function receives args correctly."""
        from jarvis.utils_error import safe_tool_call
        
        @safe_tool_call("test_tool")
        def my_func(a, b, c=None):
            return f"{a}-{b}-{c}"
        
        result = my_func(1, 2, c=3)
        assert result == "1-2-3"


class TestValidateModule:
    """Test validate_module function."""
    
    def test_none_module_returns_false(self):
        """Test None module returns False."""
        from jarvis.utils_error import validate_module
        
        result = validate_module(None, "test_module")
        assert result is False
    
    def test_valid_module_returns_true(self):
        """Test valid module returns True."""
        from jarvis.utils_error import validate_module
        
        mock_module = MagicMock()
        result = validate_module(mock_module, "test_module")
        assert result is True


class TestLogToolError:
    """Test log_tool_error function."""
    
    def test_logs_error_without_context(self):
        """Test logging error without context."""
        from jarvis.utils_error import log_tool_error
        
        error = ValueError("test error")
        log_tool_error("my_tool", error)
        assert True
    
    def test_logs_error_with_context(self):
        """Test logging error with context dict."""
        from jarvis.utils_error import log_tool_error
        
        error = RuntimeError("test error")
        context = {"user_id": 123, "action": "test"}
        log_tool_error("my_tool", error, context)
        assert True


class TestModuleImports:
    """Test module imports work correctly."""
    
    def test_import_all_functions(self):
        """Test all documented functions are importable."""
        from jarvis.utils_error import safe_tool_call, validate_module, log_tool_error
        assert callable(safe_tool_call)
        assert callable(validate_module)
        assert callable(log_tool_error)
