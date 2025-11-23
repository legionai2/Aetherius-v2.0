"""
Error handling utilities for safe tool execution and error tracking.
"""

from functools import wraps
from .logger import get_logger

logger = get_logger(__name__)


def safe_tool_call(tool_name: str, default_error_msg: str = "Tool execution failed"):
    """
    Decorator for safe tool execution with error logging and graceful fallback.
    
    Args:
        tool_name: Name of the tool for logging
        default_error_msg: Default error message to return on failure
        
    Returns:
        Decorated function with error handling
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                logger.info(f"{tool_name} executed successfully")
                return result
            except AttributeError as e:
                logger.error(f"{tool_name} AttributeError: {e} - module may not be initialized")
                return f"❌ {tool_name}: Feature not available (initialization error)"
            except TypeError as e:
                logger.error(f"{tool_name} TypeError: {e} - invalid parameters")
                return f"❌ {tool_name}: Invalid parameters provided"
            except ValueError as e:
                logger.error(f"{tool_name} ValueError: {e} - invalid value")
                return f"❌ {tool_name}: Invalid value - {str(e)}"
            except FileNotFoundError as e:
                logger.error(f"{tool_name} FileNotFoundError: {e}")
                return f"❌ {tool_name}: Required file not found"
            except PermissionError as e:
                logger.error(f"{tool_name} PermissionError: {e}")
                return f"❌ {tool_name}: Permission denied"
            except Exception as e:
                logger.error(f"{tool_name} unexpected error: {type(e).__name__}: {e}", exc_info=True)
                return f"❌ {default_error_msg}: {str(e)}"
        
        return wrapper
    return decorator


def validate_module(module, module_name: str):
    """
    Validate that a module is properly initialized.
    
    Args:
        module: Module instance to validate
        module_name: Name for error messages
        
    Returns:
        bool: True if valid, False otherwise
    """
    if module is None:
        logger.warning(f"{module_name} module not initialized")
        return False
    return True


def log_tool_error(tool_name: str, error: Exception, context: dict = None):
    """
    Log tool execution error with context.
    
    Args:
        tool_name: Name of the tool that failed
        error: Exception that occurred
        context: Optional context dict for debugging
    """
    error_data = {
        "tool": tool_name,
        "error_type": type(error).__name__,
        "error_message": str(error),
        "context": context or {}
    }
    
    logger.error(f"Tool execution failed: {error_data}", exc_info=True)
