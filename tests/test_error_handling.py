"""Tests for Aetherius error handling and logging (spiderweb module)."""

import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

os.environ.setdefault("AETHERIUS_LOG_LEVEL", "DEBUG")

from jarvis.logger import (
    LOGS_DIR,
    decrypt_logs,
    get_logger,
    log_debug,
    log_error,
    log_info,
    log_warning,
    ooda_retry,
    safe_execute,
    setup_logger,
)


class TestLoggerSetup:
    def test_get_logger_returns_logger(self):
        logger = get_logger("test_module")
        assert logger is not None
        assert hasattr(logger, "info")

    def test_log_level_from_env(self):
        with patch.dict(os.environ, {"AETHERIUS_LOG_LEVEL": "WARNING"}):
            logger = get_logger("env_test")
            assert logger is not None

    def test_logs_directory_exists(self):
        assert LOGS_DIR.exists()


class TestConvenienceFunctions:
    def test_log_info(self):
        log_info("Test info message")

    def test_log_warning(self):
        log_warning("Test warning")

    def test_log_error(self):
        log_error("Test error")

    def test_log_debug(self):
        log_debug("Debug message")


class TestOODARetry:
    def test_ooda_retry_success_first_try(self):
        @ooda_retry(max_attempts=3)
        def always_succeeds():
            return "success"

        assert always_succeeds() == "success"

    def test_ooda_retry_fails_then_succeeds(self):
        attempt_count = {"count": 0}

        @ooda_retry(max_attempts=3, delay=0.01)
        def fails_twice():
            attempt_count["count"] += 1
            if attempt_count["count"] < 3:
                raise ValueError("Simulated failure")
            return "recovered"

        assert fails_twice() == "recovered"
        assert attempt_count["count"] == 3

    def test_ooda_retry_exhausts_retries_with_fallback(self):
        @ooda_retry(max_attempts=2, delay=0.01, fallback="fallback_value")
        def always_fails():
            raise RuntimeError("Always fails")

        assert always_fails() == "fallback_value"

    def test_ooda_retry_raises_without_fallback(self):
        @ooda_retry(max_attempts=2, delay=0.01)
        def always_fails():
            raise RuntimeError("No fallback")

        with pytest.raises(RuntimeError):
            always_fails()


class TestSafeExecute:
    def test_safe_execute_success(self):
        def good_func(x):
            return x * 2

        success, result = safe_execute(good_func, 5)
        assert success is True
        assert result == 10

    def test_safe_execute_failure(self):
        def bad_func():
            raise ValueError("Intentional error")

        success, error = safe_execute(bad_func, log_errors=False)
        assert success is False
        assert "Intentional error" in error

    def test_safe_execute_with_kwargs(self):
        def func_with_kwargs(a, b=10):
            return a + b

        success, result = safe_execute(func_with_kwargs, 5, b=20)
        assert success is True
        assert result == 25


class TestEncryptedLogs:
    def test_decrypt_logs_empty_file(self):
        result = decrypt_logs("/nonexistent/path.log")
        assert result == []

    def test_encrypted_handler_writes_logs(self):
        import logging

        from cryptography.fernet import Fernet

        from jarvis.logger import EncryptedFileHandler, _get_encryption_key

        with tempfile.NamedTemporaryFile(delete=False, suffix=".log") as f:
            handler = EncryptedFileHandler(f.name, maxBytes=1024 * 1024, backupCount=1)
            record = logging.LogRecord("test", logging.WARNING, "test.py", 1, "test msg", (), None)
            handler.emit(record)
            handler.close()
            with open(f.name, "rb") as rf:
                encrypted = rf.read().strip()
            fernet = Fernet(_get_encryption_key())
            decrypted = fernet.decrypt(encrypted).decode()
            assert "test msg" in decrypted
            os.unlink(f.name)


class TestOfflineFallback:
    def test_llm_pooler_offline_mode(self):
        from jarvis.classes.llm_pooler import pool_llms

        with patch.dict(os.environ, {}, clear=True):
            result = pool_llms("test prompt", providers=[])
        assert "error" in result or "responses" in result

    def test_llm_pooler_no_keys(self):
        from jarvis.classes.llm_pooler import pool_llms

        with patch.dict(os.environ, {"XAI_API_KEY": "", "OPENAI_API_KEY": ""}, clear=True):
            result = pool_llms("test")
        assert result.get("offline") or "error" in result or result.get("responses") == []
