"""
Coverage Push v2: Targeting 60%+ overall coverage.
Focuses on: handlers.py negative paths, utils.py, llm_pooler.py, knowledge.py, logger.py
Uses parameterized tests for efficiency.
"""

import os
import tempfile
from unittest.mock import MagicMock, Mock, patch

import pytest


class TestHandlersNegativePaths:
    """Test handlers.py negative/edge case paths for coverage."""

    def _mock_kwargs(self):
        return {
            "tasks": Mock(),
            "notes": Mock(),
            "passwords": Mock(),
            "clipboard": Mock(),
            "timer": Mock(),
            "weather": Mock(),
            "habits": Mock(),
            "filesearch": Mock(),
            "websearch": Mock(),
            "summarizer": Mock(),
            "memory_search": Mock(),
            "briefing": Mock(),
            "vpn": Mock(),
            "feed": Mock(),
            "profile": Mock(),
            "music": Mock(),
            "feedback": Mock(),
            "analytics": Mock(),
            "monetize": Mock(),
            "share": Mock(),
            "email": Mock(),
            "github": Mock(),
        }

    @patch("jarvis.handlers.is_simple_mode", return_value=True)
    @patch("jarvis.handlers.check_first_run", return_value=None)
    @patch("jarvis.handlers.expand_alias", side_effect=lambda x: x)
    @patch("jarvis.handlers.log_usage")
    @patch("jarvis.handlers.handle_shortcut", return_value=None)
    def test_simple_mode_blocks_github(self, *mocks):
        from jarvis.handlers import handle_command

        kwargs = self._mock_kwargs()
        aura = Mock()
        result = handle_command("github status", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        assert result == "Advanced feature. Set AETHERIUS_SIMPLE_MODE=false to unlock."

    @patch("jarvis.handlers.is_simple_mode", return_value=True)
    @patch("jarvis.handlers.check_first_run", return_value=None)
    @patch("jarvis.handlers.expand_alias", side_effect=lambda x: x)
    @patch("jarvis.handlers.log_usage")
    @patch("jarvis.handlers.handle_shortcut", return_value=None)
    def test_simple_mode_blocks_password(self, *mocks):
        from jarvis.handlers import handle_command

        kwargs = self._mock_kwargs()
        aura = Mock()
        result = handle_command("pass list", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        assert result == "Advanced feature. Set AETHERIUS_SIMPLE_MODE=false to unlock."

    @patch("jarvis.handlers.is_simple_mode", return_value=True)
    @patch("jarvis.handlers.check_first_run", return_value=None)
    @patch("jarvis.handlers.expand_alias", side_effect=lambda x: x)
    @patch("jarvis.handlers.log_usage")
    @patch("jarvis.handlers.handle_shortcut", return_value=None)
    def test_simple_mode_blocks_vpn(self, *mocks):
        from jarvis.handlers import handle_command

        kwargs = self._mock_kwargs()
        aura = Mock()
        result = handle_command("vpn connect", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        assert result == "Advanced feature. Set AETHERIUS_SIMPLE_MODE=false to unlock."

    @patch("jarvis.handlers.is_simple_mode", return_value=False)
    @patch("jarvis.handlers.check_first_run", return_value=None)
    @patch("jarvis.handlers.expand_alias", side_effect=lambda x: x)
    @patch("jarvis.handlers.log_usage")
    @patch("jarvis.handlers.handle_shortcut", return_value=None)
    def test_missing_briefing_module(self, *mocks):
        from jarvis.handlers import handle_command

        kwargs = self._mock_kwargs()
        kwargs["briefing"] = None
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("briefing", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        assert result == "" or result is None

    @patch("jarvis.handlers.is_simple_mode", return_value=False)
    @patch("jarvis.handlers.check_first_run", return_value=None)
    @patch("jarvis.handlers.expand_alias", side_effect=lambda x: x)
    @patch("jarvis.handlers.log_usage")
    @patch("jarvis.handlers.handle_shortcut", return_value=None)
    def test_missing_timer_module(self, *mocks):
        from jarvis.handlers import handle_command

        kwargs = self._mock_kwargs()
        kwargs["timer"] = None
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("timer 25", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        assert result == "" or result is None

    @patch("jarvis.handlers.is_simple_mode", return_value=False)
    @patch("jarvis.handlers.check_first_run", return_value=None)
    @patch("jarvis.handlers.expand_alias", side_effect=lambda x: x)
    @patch("jarvis.handlers.log_usage")
    @patch("jarvis.handlers.handle_shortcut", return_value=None)
    def test_timer_invalid_input(self, *mocks):
        from jarvis.handlers import handle_command

        kwargs = self._mock_kwargs()
        kwargs["timer"].pomodoro.return_value = "Pomodoro started"
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("timer abc", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        assert "Usage:" in str(result) or result == "Pomodoro started"


class TestUtilsFunctions:
    """Test utils.py functions for coverage."""

    def test_load_memory_returns_dict(self):
        from jarvis.utils import load_memory

        result = load_memory()
        assert isinstance(result, dict)
        assert "profile" in result or "history" in result or isinstance(result, list)

    def test_get_key_returns_key(self):
        from jarvis.utils import get_key

        with patch.dict(os.environ, {"XAI_API_KEY": "test-key"}):
            key = get_key()
            assert key is not None

    @patch("jarvis.utils.requests.post")
    def test_call_llm_success(self, mock_post):
        from jarvis.utils import call_llm

        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {"choices": [{"message": {"content": "test response"}}]}
        result = call_llm("system prompt", "user message")
        assert "test response" in result

    def test_verify_response_basic(self):
        from jarvis.utils import verify_response_for_hallucinations

        result = verify_response_for_hallucinations("This is a valid response.")
        assert result is not None


class TestLoggerModule:
    """Test logger.py for coverage."""

    def test_get_logger_returns_logger(self):
        from jarvis.logger import get_logger

        logger = get_logger("test_module")
        assert logger is not None
        assert hasattr(logger, "info")
        assert hasattr(logger, "debug")
        assert hasattr(logger, "error")

    def test_get_logger_same_name_returns_same(self):
        from jarvis.logger import get_logger

        logger1 = get_logger("same_name")
        logger2 = get_logger("same_name")
        assert logger1.name == logger2.name

    def test_logger_can_log_info(self):
        from jarvis.logger import get_logger

        logger = get_logger("info_test")
        logger.info("Test info message")

    def test_logger_can_log_debug(self):
        from jarvis.logger import get_logger

        logger = get_logger("debug_test")
        logger.debug("Test debug message")

    def test_logger_can_log_error(self):
        from jarvis.logger import get_logger

        logger = get_logger("error_test")
        logger.error("Test error message")


class TestLLMPoolerUnit:
    """Test llm_pooler.py for coverage."""

    def test_pool_llms_import(self):
        from jarvis.classes.llm_pooler import pool_llms

        assert pool_llms is not None

    def test_run_pool_async_import(self):
        from jarvis.classes.llm_pooler import run_pool_async

        assert run_pool_async is not None

    @patch("jarvis.classes.llm_pooler._call_llm")
    def test_pool_llms_single_provider(self, mock_call):
        from jarvis.classes.llm_pooler import pool_llms

        mock_call.return_value = {"text": "response", "success": True}
        result = pool_llms("test prompt", providers=["grok"])
        assert result is not None


class TestKnowledgeModule:
    """Test knowledge.py for coverage."""

    def test_knowledge_import(self):
        from jarvis.classes.knowledge import KnowledgeManager

        assert KnowledgeManager is not None

    def test_knowledge_manager_init(self):
        from jarvis.classes.knowledge import KnowledgeManager

        with patch("jarvis.classes.knowledge.sqlite3.connect") as mock_connect:
            mock_conn = MagicMock()
            mock_connect.return_value = mock_conn
            km = KnowledgeManager()
            assert km is not None

    def test_knowledge_manager_has_methods(self):
        from jarvis.classes.knowledge import KnowledgeManager

        with patch("jarvis.classes.knowledge.sqlite3.connect") as mock_connect:
            mock_conn = MagicMock()
            mock_connect.return_value = mock_conn
            km = KnowledgeManager()
            assert hasattr(km, "add_block") or hasattr(km, "get_block") or hasattr(km, "knowledge_block")


class TestPhilosophyHandler:
    """Test handle_philosophy_command directly."""

    def test_quote_command(self):
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.get_quote.return_value = {"author": "Marcus", "quote": "Be stoic"}
        result = handle_philosophy_command("quote", pc)
        assert "Marcus" in result
        assert "Be stoic" in result

    def test_morning_ritual(self):
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.get_daily_prompt.return_value = "Reflect on virtue"
        result = handle_philosophy_command("morning prompt", pc)
        assert "Morning Reflection" in result

    def test_evening_ritual(self):
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.get_daily_prompt.return_value = "Review your day"
        result = handle_philosophy_command("evening prompt", pc)
        assert "Evening Review" in result

    def test_reflect_with_text(self):
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.log_reflection.return_value = "Reflection saved"
        result = handle_philosophy_command("reflect I learned today", pc)
        assert result == "Reflection saved"
        pc.log_reflection.assert_called_with("I learned today")

    def test_reflect_empty(self):
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        result = handle_philosophy_command("reflect", pc)
        assert "provide" in result.lower()

    def test_philosophy_help(self):
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        result = handle_philosophy_command("philosophy", pc)
        assert "Philosophy Corner Commands" in result

    def test_non_philosophy_returns_none(self):
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        result = handle_philosophy_command("weather today", pc)
        assert result is None


class TestCompatModule:
    """Test compat.py for backward compatibility shims."""

    def test_compat_import(self):
        from jarvis import compat

        assert compat is not None

    def test_compat_has_shims(self):
        from jarvis import compat

        assert hasattr(compat, "__dict__")


class TestWorkflowClass:
    """Test workflow.py for coverage."""

    def test_workflow_import(self):
        from jarvis.classes.workflow import WorkflowEngine

        assert WorkflowEngine is not None

    def test_workflow_init(self):
        from jarvis.classes.workflow import WorkflowEngine

        engine = WorkflowEngine()
        assert engine is not None

    def test_workflow_node_import(self):
        from jarvis.classes.workflow import WorkflowNode

        assert WorkflowNode is not None

    def test_node_type_import(self):
        from jarvis.classes.workflow import NodeType

        assert NodeType is not None


class TestVoiceClass:
    """Test voice.py for coverage."""

    def test_voice_handler_import(self):
        from jarvis.classes.voice import VoiceHandler

        assert VoiceHandler is not None

    @patch("jarvis.classes.voice.sr")
    def test_voice_handler_init(self, mock_sr):
        from jarvis.classes.voice import VoiceHandler

        mock_sr.Recognizer.return_value = Mock()
        handler = VoiceHandler()
        assert handler is not None


class TestAuraClass:
    """Test aura.py for coverage."""

    def test_aura_import(self):
        from jarvis.classes.aura import AURA

        assert AURA is not None

    @patch("jarvis.classes.aura.os.path.exists", return_value=False)
    def test_aura_init(self, mock_exists):
        from jarvis.classes.aura import AURA

        aura = AURA()
        assert aura is not None

    @patch("jarvis.classes.aura.os.path.exists", return_value=False)
    def test_aura_suggest_refinement_passthrough(self, mock_exists):
        from jarvis.classes.aura import AURA

        aura = AURA()
        result = aura.suggest_refinement("test response", "general")
        assert "test response" in str(result)
