"""
Comprehensive tests for jarvis/classes/dev_tools.py
Targets: CodeAssistant
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestDevToolsImport:
    """Test dev_tools module imports."""
    
    def test_dev_tools_import(self):
        from jarvis.classes import dev_tools
        assert dev_tools is not None
    
    def test_code_assistant_import(self):
        from jarvis.classes.dev_tools import CodeAssistant
        assert CodeAssistant is not None


class TestStrategies:
    """Test STRATEGIES constant."""
    
    def test_strategies_exist(self):
        from jarvis.classes.dev_tools import CodeAssistant
        assert 'bug_fix' in CodeAssistant.STRATEGIES
        assert 'refactor' in CodeAssistant.STRATEGIES
        assert 'optimize' in CodeAssistant.STRATEGIES


class TestCodeAssistantInit:
    """Test CodeAssistant initialization."""
    
    def test_init(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant()
        assert ca.model == "llama2"
        assert ca.history == []
    
    def test_init_custom_model(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant(model="codellama")
        assert ca.model == "codellama"


class TestGetStrategy:
    """Test _get_strategy method."""
    
    def test_get_bug_fix_strategy(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant()
        strategy = ca._get_strategy("bug_fix")
        assert "OODA" in strategy
    
    def test_get_unknown_strategy(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant()
        strategy = ca._get_strategy("unknown")
        assert strategy == CodeAssistant.STRATEGIES["bug_fix"]


class TestCodeAssist:
    """Test code_assist method."""
    
    def test_code_assist_offline(self):
        from jarvis.classes.dev_tools import CodeAssistant
        with patch.object(CodeAssistant, '_ollama_complete', return_value=None):
            ca = CodeAssistant()
            result = ca.code_assist("How to fix this?")
            assert 'suggestion' in result
            assert 'strategy' in result
            assert result['source'] == 'offline_tactics'


class TestFindTacticalHint:
    """Test _find_tactical_hint method."""
    
    def test_find_hint(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant()
        hint = ca._find_tactical_hint("fix bug")
        assert isinstance(hint, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
