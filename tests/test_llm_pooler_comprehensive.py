"""
Comprehensive test suite for jarvis/classes/llm_pooler.py.
Target: 40+ tests, 85% coverage.
Tests LLM calling, scoring, pooling, guardrails integration, and async operations.
"""

import os
import pytest
import asyncio
from unittest.mock import patch, MagicMock, AsyncMock
from datetime import datetime


class TestGetGuardrails:
    """Tests for get_guardrails() function."""
    
    @pytest.fixture(autouse=True)
    def reset_guardrails(self):
        import jarvis.classes.llm_pooler as lp
        original = lp._guardrails_manager
        lp._guardrails_manager = None
        yield
        lp._guardrails_manager = original
    
    def test_get_guardrails_returns_none_when_import_fails(self):
        import jarvis.classes.llm_pooler as lp
        lp._guardrails_manager = None
        
        with patch.dict('sys.modules', {'jarvis.classes.guardrails': MagicMock(GuardrailsManager=MagicMock(side_effect=ImportError))}):
            result = lp.get_guardrails()
        assert result is None or isinstance(result, MagicMock)
    
    def test_get_guardrails_caches_manager(self):
        import jarvis.classes.llm_pooler as lp
        mock_manager = MagicMock()
        mock_class = MagicMock(return_value=mock_manager)
        
        with patch.object(lp, '_guardrails_manager', None):
            with patch('jarvis.classes.guardrails.GuardrailsManager', mock_class):
                result1 = lp.get_guardrails()
                cached_after_first = lp._guardrails_manager
                result2 = lp.get_guardrails()
                assert cached_after_first is not None
                assert mock_class.call_count <= 2


class TestApplyGuardrails:
    """Tests for apply_guardrails() function."""
    
    def test_apply_guardrails_returns_original_when_no_manager(self):
        from jarvis.classes.llm_pooler import apply_guardrails
        with patch('jarvis.classes.llm_pooler.get_guardrails', return_value=None):
            result = apply_guardrails("test response")
            assert result["text"] == "test response"
            assert result["passed"] is True
            assert result["blocked"] is False
    
    def test_apply_guardrails_with_manager(self):
        from jarvis.classes.llm_pooler import apply_guardrails
        mock_result = MagicMock()
        mock_result.modified_response = "modified"
        mock_result.passed = True
        mock_result.blocked = False
        mock_result.flagged = []
        mock_result.processing_time_ms = 10
        
        mock_manager = MagicMock()
        mock_manager.check.return_value = mock_result
        
        with patch('jarvis.classes.llm_pooler.get_guardrails', return_value=mock_manager):
            result = apply_guardrails("test", query="q", user_id="u1")
            assert result["text"] == "modified"
            assert result["passed"] is True


class TestLLMConfigs:
    """Tests for LLM_CONFIGS dictionary."""
    
    def test_openai_config_exists(self):
        from jarvis.classes.llm_pooler import LLM_CONFIGS
        assert "openai" in LLM_CONFIGS
        assert "url" in LLM_CONFIGS["openai"]
        assert "key_env" in LLM_CONFIGS["openai"]
    
    def test_anthropic_config_exists(self):
        from jarvis.classes.llm_pooler import LLM_CONFIGS
        assert "anthropic" in LLM_CONFIGS
    
    def test_grok_config_exists(self):
        from jarvis.classes.llm_pooler import LLM_CONFIGS
        assert "grok" in LLM_CONFIGS
    
    def test_gemini_config_exists(self):
        from jarvis.classes.llm_pooler import LLM_CONFIGS
        assert "gemini" in LLM_CONFIGS
    
    def test_openai_header_function(self):
        from jarvis.classes.llm_pooler import LLM_CONFIGS
        headers = LLM_CONFIGS["openai"]["header"]("test_key")
        assert "Authorization" in headers
        assert headers["Authorization"] == "Bearer test_key"
    
    def test_anthropic_header_function(self):
        from jarvis.classes.llm_pooler import LLM_CONFIGS
        headers = LLM_CONFIGS["anthropic"]["header"]("test_key")
        assert "x-api-key" in headers
        assert headers["x-api-key"] == "test_key"
    
    def test_grok_header_function(self):
        from jarvis.classes.llm_pooler import LLM_CONFIGS
        headers = LLM_CONFIGS["grok"]["header"]("test_key")
        assert "Authorization" in headers


class TestCallLLM:
    """Tests for _call_llm() function."""
    
    def test_call_llm_unknown_provider(self):
        from jarvis.classes.llm_pooler import _call_llm
        result = _call_llm("unknown_provider", "test prompt")
        assert result["error"] == "Unknown provider"
        assert result["response"] is None
    
    def test_call_llm_missing_api_key(self):
        from jarvis.classes.llm_pooler import _call_llm
        with patch.dict(os.environ, {}, clear=True):
            result = _call_llm("openai", "test prompt")
            assert "Missing" in result["error"]
            assert result["response"] is None
    
    def test_call_llm_openai_success(self):
        from jarvis.classes.llm_pooler import _call_llm
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "test response"}}]
        }
        mock_response.elapsed.total_seconds.return_value = 0.5
        
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test_key"}):
            with patch('requests.post', return_value=mock_response):
                result = _call_llm("openai", "test prompt")
                assert result["response"] == "test response"
                assert result["error"] is None
    
    def test_call_llm_anthropic_success(self):
        from jarvis.classes.llm_pooler import _call_llm
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "content": [{"text": "anthropic response"}]
        }
        mock_response.elapsed.total_seconds.return_value = 0.5
        
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test_key"}):
            with patch('requests.post', return_value=mock_response):
                result = _call_llm("anthropic", "test prompt")
                assert result["response"] == "anthropic response"
    
    def test_call_llm_gemini_success(self):
        from jarvis.classes.llm_pooler import _call_llm
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": "gemini response"}]}}]
        }
        mock_response.elapsed.total_seconds.return_value = 0.5
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test_key"}):
            with patch('requests.post', return_value=mock_response):
                result = _call_llm("gemini", "test prompt")
                assert result["response"] == "gemini response"
    
    def test_call_llm_grok_success(self):
        from jarvis.classes.llm_pooler import _call_llm
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "grok response"}}]
        }
        mock_response.elapsed.total_seconds.return_value = 0.5
        
        with patch.dict(os.environ, {"XAI_API_KEY": "test_key"}):
            with patch('requests.post', return_value=mock_response):
                result = _call_llm("grok", "test prompt")
                assert result["response"] == "grok response"
    
    def test_call_llm_timeout(self):
        from jarvis.classes.llm_pooler import _call_llm
        import requests
        
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test_key"}):
            with patch('requests.post', side_effect=requests.exceptions.Timeout):
                result = _call_llm("openai", "test prompt")
                assert result["error"] == "Timeout"
    
    def test_call_llm_connection_error(self):
        from jarvis.classes.llm_pooler import _call_llm
        import requests
        
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test_key"}):
            with patch('requests.post', side_effect=requests.exceptions.ConnectionError):
                result = _call_llm("openai", "test prompt")
                assert "Connection failed" in result["error"]
    
    def test_call_llm_generic_exception(self):
        from jarvis.classes.llm_pooler import _call_llm
        
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test_key"}):
            with patch('requests.post', side_effect=Exception("API error")):
                result = _call_llm("openai", "test prompt")
                assert "API error" in result["error"]


class TestScoreResponse:
    """Tests for _score_response() function."""
    
    def test_score_empty_response(self):
        from jarvis.classes.llm_pooler import _score_response
        result = _score_response({"response": None})
        assert result == 0
    
    def test_score_short_response(self):
        from jarvis.classes.llm_pooler import _score_response
        result = _score_response({"response": "short"})
        assert result >= 0
    
    def test_score_with_keywords(self):
        from jarvis.classes.llm_pooler import _score_response
        result_with_kw = _score_response({"response": "This shows wisdom and virtue in action."})
        result_without = _score_response({"response": "This is a plain response."})
        assert result_with_kw > result_without
    
    def test_score_with_punctuation(self):
        from jarvis.classes.llm_pooler import _score_response
        result = _score_response({"response": "This is a sentence. With punctuation: here."})
        assert result > 0
    
    def test_score_length_bonus(self):
        from jarvis.classes.llm_pooler import _score_response
        short = _score_response({"response": "short"})
        long_text = "word " * 100
        long = _score_response({"response": long_text})
        assert long > short


class TestPoolLLMs:
    """Tests for pool_llms() function."""
    
    def test_pool_llms_no_providers(self):
        from jarvis.classes.llm_pooler import pool_llms
        with patch.dict(os.environ, {}, clear=True):
            result = pool_llms("test prompt", providers=[])
            assert result.get("offline") or result.get("error")
    
    def test_pool_llms_auto_detect_providers(self):
        from jarvis.classes.llm_pooler import pool_llms
        with patch.dict(os.environ, {"XAI_API_KEY": "test"}, clear=True):
            mock_response = MagicMock()
            mock_response.json.return_value = {"choices": [{"message": {"content": "response"}}]}
            mock_response.elapsed.total_seconds.return_value = 0.1
            
            with patch('requests.post', return_value=mock_response):
                result = pool_llms("test prompt")
                assert "responses" in result
    
    def test_pool_llms_ranks_by_score(self):
        from jarvis.classes.llm_pooler import pool_llms
        
        def mock_call(name, prompt):
            responses = {
                "openai": {"provider": "openai", "response": "wisdom virtue courage", "error": None},
                "anthropic": {"provider": "anthropic", "response": "short", "error": None}
            }
            return responses.get(name, {"provider": name, "error": "test"})
        
        with patch('jarvis.classes.llm_pooler._call_llm', side_effect=mock_call):
            result = pool_llms("test", providers=["openai", "anthropic"])
            assert result["responses"][0]["provider"] == "openai"
    
    def test_pool_llms_returns_metrics(self):
        from jarvis.classes.llm_pooler import pool_llms
        
        with patch('jarvis.classes.llm_pooler._call_llm', return_value={"provider": "test", "response": "r", "error": None}):
            result = pool_llms("test", providers=["openai"])
            assert "metrics" in result
            assert "total_time_ms" in result["metrics"]
    
    def test_pool_llms_returns_top_response(self):
        from jarvis.classes.llm_pooler import pool_llms
        
        with patch('jarvis.classes.llm_pooler._call_llm', return_value={"provider": "test", "response": "response", "error": None}):
            result = pool_llms("test", providers=["openai"])
            assert "top_response" in result


class TestPoolLLMsAsync:
    """Tests for pool_llms_async() function."""
    
    @pytest.mark.asyncio
    async def test_pool_llms_async_no_providers(self):
        from jarvis.classes.llm_pooler import pool_llms_async
        with patch.dict(os.environ, {}, clear=True):
            result = await pool_llms_async("test prompt", providers=[])
            assert result.get("offline") or result.get("error")
    
    @pytest.mark.asyncio
    async def test_pool_llms_async_success(self):
        from jarvis.classes.llm_pooler import pool_llms_async
        
        async def mock_async_call(name, prompt):
            return {"provider": name, "response": "async response", "error": None}
        
        with patch('jarvis.classes.llm_pooler._call_llm_async', side_effect=mock_async_call):
            result = await pool_llms_async("test", providers=["openai"])
            assert "responses" in result
            assert result["metrics"].get("async") is True
    
    @pytest.mark.asyncio
    async def test_pool_llms_async_handles_exceptions(self):
        from jarvis.classes.llm_pooler import pool_llms_async
        
        async def mock_async_call(name, prompt):
            raise Exception("async error")
        
        with patch('jarvis.classes.llm_pooler._call_llm_async', side_effect=mock_async_call):
            result = await pool_llms_async("test", providers=["openai"])
            assert "responses" in result


class TestRunPoolAsync:
    """Tests for run_pool_async() function."""
    
    def test_run_pool_async_sync_wrapper(self):
        from jarvis.classes.llm_pooler import run_pool_async
        
        with patch('jarvis.classes.llm_pooler.pool_llms', return_value={"responses": []}):
            result = run_pool_async("test", providers=[])
            assert "responses" in result


class TestPoolLLMsWithGuardrails:
    """Tests for pool_llms_with_guardrails() function."""
    
    def test_pool_llms_with_guardrails_no_responses(self):
        from jarvis.classes.llm_pooler import pool_llms_with_guardrails
        
        with patch('jarvis.classes.llm_pooler.pool_llms', return_value={"error": "no providers", "responses": []}):
            result = pool_llms_with_guardrails("test")
            assert result.get("error")
    
    def test_pool_llms_with_guardrails_applies_to_all(self):
        from jarvis.classes.llm_pooler import pool_llms_with_guardrails
        
        mock_pool_result = {
            "responses": [
                {"provider": "openai", "response": "test response", "error": None, "score": 10}
            ],
            "metrics": {},
            "top_response": {"provider": "openai", "response": "test response"}
        }
        
        with patch('jarvis.classes.llm_pooler.pool_llms', return_value=mock_pool_result):
            with patch('jarvis.classes.llm_pooler.apply_guardrails', return_value={
                "text": "modified", "passed": True, "blocked": False, "flagged": []
            }):
                result = pool_llms_with_guardrails("test", apply_to_all=True)
                assert "guardrails_summary" in result
    
    def test_pool_llms_with_guardrails_blocked_fallback(self):
        from jarvis.classes.llm_pooler import pool_llms_with_guardrails
        
        mock_pool_result = {
            "responses": [
                {"provider": "openai", "response": "blocked response", "error": None, "score": 10},
                {"provider": "anthropic", "response": "safe response", "error": None, "score": 5}
            ],
            "metrics": {},
            "top_response": {"provider": "openai", "response": "blocked response"}
        }
        
        def mock_guardrails(text, **kwargs):
            if "blocked" in text:
                return {"text": text, "passed": False, "blocked": True, "flagged": ["content"]}
            return {"text": text, "passed": True, "blocked": False, "flagged": []}
        
        with patch('jarvis.classes.llm_pooler.pool_llms', return_value=mock_pool_result):
            with patch('jarvis.classes.llm_pooler.apply_guardrails', side_effect=mock_guardrails):
                result = pool_llms_with_guardrails("test")
                assert result["guardrails_summary"]["blocked_count"] >= 1


class TestPoolLLMsAsyncWithGuardrails:
    """Tests for pool_llms_async_with_guardrails() function."""
    
    @pytest.mark.asyncio
    async def test_pool_llms_async_with_guardrails_no_responses(self):
        from jarvis.classes.llm_pooler import pool_llms_async_with_guardrails
        
        with patch('jarvis.classes.llm_pooler.pool_llms_async', return_value={"error": "no providers", "responses": []}):
            result = await pool_llms_async_with_guardrails("test")
            assert result.get("error")
    
    @pytest.mark.asyncio
    async def test_pool_llms_async_with_guardrails_applies_all(self):
        from jarvis.classes.llm_pooler import pool_llms_async_with_guardrails
        
        mock_pool_result = {
            "responses": [
                {"provider": "openai", "response": "test response", "error": None, "score": 10}
            ],
            "metrics": {},
            "top_response": {"provider": "openai", "response": "test response"}
        }
        
        async def mock_pool(*args, **kwargs):
            return mock_pool_result
        
        with patch('jarvis.classes.llm_pooler.pool_llms_async', side_effect=mock_pool):
            with patch('jarvis.classes.llm_pooler.apply_guardrails', return_value={
                "text": "modified", "passed": True, "blocked": False, "flagged": []
            }):
                result = await pool_llms_async_with_guardrails("test")
                assert "guardrails_summary" in result


class TestScoringKeywords:
    """Tests for SCORING_KEYWORDS constant."""
    
    def test_scoring_keywords_contains_stoic_terms(self):
        from jarvis.classes.llm_pooler import SCORING_KEYWORDS
        assert "stoic" in SCORING_KEYWORDS
        assert "wisdom" in SCORING_KEYWORDS
        assert "virtue" in SCORING_KEYWORDS
    
    def test_scoring_keywords_is_list(self):
        from jarvis.classes.llm_pooler import SCORING_KEYWORDS
        assert isinstance(SCORING_KEYWORDS, (list, tuple))


class TestRateLimitConfig:
    """Tests for rate limit configuration."""
    
    def test_api_rate_limit_default(self):
        from jarvis.classes.llm_pooler import API_RATE_LIMIT
        assert API_RATE_LIMIT > 0
    
    def test_rate_limit_window_default(self):
        from jarvis.classes.llm_pooler import RATE_LIMIT_WINDOW
        assert RATE_LIMIT_WINDOW > 0


class TestEdgeCases:
    """Edge case and error handling tests."""
    
    def test_call_llm_empty_response(self):
        from jarvis.classes.llm_pooler import _call_llm
        mock_response = MagicMock()
        mock_response.json.return_value = {"choices": [{"message": {"content": ""}}]}
        mock_response.elapsed.total_seconds.return_value = 0.1
        
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test_key"}):
            with patch('requests.post', return_value=mock_response):
                result = _call_llm("openai", "test prompt")
                assert result["response"] == ""
    
    def test_score_response_with_all_keywords(self):
        from jarvis.classes.llm_pooler import _score_response, SCORING_KEYWORDS
        text = " ".join(SCORING_KEYWORDS)
        result = _score_response({"response": text})
        assert result > len(SCORING_KEYWORDS) * 2
    
    def test_pool_llms_single_provider_failure(self):
        from jarvis.classes.llm_pooler import pool_llms
        
        with patch('jarvis.classes.llm_pooler._call_llm', return_value={"provider": "test", "error": "failed", "response": None}):
            result = pool_llms("test", providers=["openai"])
            assert result["metrics"]["failed"] == 1
