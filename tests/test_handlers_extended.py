"""
Extended tests for jarvis/handlers.py
"""

import pytest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestHandlerRouting:
    """Test handler routing logic."""
    
    def test_import_handlers(self):
        from jarvis import handlers
        assert handlers is not None
    
    def test_handle_command_exists(self):
        from jarvis.handlers import handle_command
        assert callable(handle_command)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
