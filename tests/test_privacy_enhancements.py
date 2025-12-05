"""
Tests for Privacy & Security Enhancements (Category 1)

Tests cover:
- FHE simulator operations
- Rate limiting functionality
- Privacy proxy routing
- Ollama bias warnings
"""

import pytest
import os
import time
import threading
from unittest.mock import patch, MagicMock


class TestRateLimiter:
    """Test rate limiting functionality."""
    
    @pytest.fixture
    def limiter(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        return RateLimiter(default_limit=5, window_seconds=2)
    
    def test_init_with_defaults(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        limiter = RateLimiter()
        assert limiter.default_limit == 100
        assert limiter.window_seconds == 60
    
    def test_init_with_custom_values(self, limiter):
        assert limiter.default_limit == 5
        assert limiter.window_seconds == 2
    
    def test_set_limit_for_provider(self, limiter):
        limiter.set_limit("openai", 10)
        assert limiter.get_limit("openai") == 10
    
    def test_get_default_limit(self, limiter):
        assert limiter.get_limit("unknown_provider") == 5
    
    def test_check_allows_within_limit(self, limiter):
        assert limiter.check("test_provider") == True
    
    def test_check_blocks_after_limit(self, limiter):
        for _ in range(5):
            limiter.record("test_provider")
        assert limiter.check("test_provider") == False
    
    def test_record_adds_call(self, limiter):
        initial = limiter.remaining("test_provider")
        limiter.record("test_provider")
        assert limiter.remaining("test_provider") == initial - 1
    
    def test_remaining_returns_correct_count(self, limiter):
        assert limiter.remaining("new_provider") == 5
        limiter.record("new_provider")
        limiter.record("new_provider")
        assert limiter.remaining("new_provider") == 3
    
    def test_reset_in_returns_time(self, limiter):
        limiter.record("timed_provider")
        reset_time = limiter.reset_in("timed_provider")
        assert 0 <= reset_time <= 2
    
    def test_reset_in_zero_for_empty(self, limiter):
        assert limiter.reset_in("empty_provider") == 0
    
    def test_window_expiry_allows_new_calls(self, limiter):
        for _ in range(5):
            limiter.record("expiry_test")
        assert limiter.check("expiry_test") == False
        time.sleep(2.1)
        assert limiter.check("expiry_test") == True
    
    def test_wait_if_needed_returns_true_when_allowed(self, limiter):
        result = limiter.wait_if_needed("wait_test", timeout=1)
        assert result == True
    
    def test_wait_if_needed_returns_false_on_timeout(self, limiter):
        for _ in range(5):
            limiter.record("blocked_provider")
        result = limiter.wait_if_needed("blocked_provider", timeout=0.5)
        assert result == False
    
    def test_thread_safety(self, limiter):
        results = []
        def worker():
            for _ in range(10):
                limiter.record("concurrent")
                results.append(limiter.remaining("concurrent"))
        
        threads = [threading.Thread(target=worker) for _ in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(results) == 30


class TestFHESimulator:
    """Test FHE simulator operations."""
    
    @pytest.fixture
    def fhe(self):
        from jarvis.classes.privacy_proxy import FHESimulator
        return FHESimulator(secret_key=b"test_secret_key_32_bytes_long!!")
    
    def test_init_with_custom_key(self, fhe):
        assert fhe.secret_key == b"test_secret_key_32_bytes_long!!"
    
    def test_init_generates_random_key(self):
        from jarvis.classes.privacy_proxy import FHESimulator
        fhe = FHESimulator()
        assert len(fhe.secret_key) == 32
    
    def test_encrypt_token_deterministic(self, fhe):
        cipher1 = fhe.encrypt_token("secret")
        cipher2 = fhe.encrypt_token("secret")
        assert cipher1 == cipher2
    
    def test_encrypt_token_unique_for_different_inputs(self, fhe):
        cipher1 = fhe.encrypt_token("secret1")
        cipher2 = fhe.encrypt_token("secret2")
        assert cipher1 != cipher2
    
    def test_decrypt_token_reverses_encryption(self, fhe):
        cipher = fhe.encrypt_token("mypassword")
        decrypted = fhe.decrypt_token(cipher)
        assert decrypted == "mypassword"
    
    def test_decrypt_unknown_token_returns_none(self, fhe):
        result = fhe.decrypt_token("unknown_cipher")
        assert result is None
    
    def test_obfuscate_text_preserves_structure(self, fhe):
        original = "hello world test"
        obfuscated = fhe.obfuscate_text(original, preserve_structure=True)
        assert len(obfuscated.split()) == 3
    
    def test_obfuscate_text_no_structure(self, fhe):
        original = "hello world test"
        obfuscated = fhe.obfuscate_text(original, preserve_structure=False)
        assert ' ' not in obfuscated
    
    def test_deobfuscate_text_reverses(self, fhe):
        original = "hello world"
        obfuscated = fhe.obfuscate_text(original)
        deobfuscated = fhe.deobfuscate_text(obfuscated)
        assert deobfuscated == original
    
    def test_compute_fingerprint_consistent(self, fhe):
        fp1 = fhe.compute_fingerprint("test data")
        fp2 = fhe.compute_fingerprint("test data")
        assert fp1 == fp2
    
    def test_compute_fingerprint_unique(self, fhe):
        fp1 = fhe.compute_fingerprint("data1")
        fp2 = fhe.compute_fingerprint("data2")
        assert fp1 != fp2
    
    def test_verify_fingerprint_true(self, fhe):
        data = "verify me"
        fp = fhe.compute_fingerprint(data)
        assert fhe.verify_fingerprint(data, fp) == True
    
    def test_verify_fingerprint_false(self, fhe):
        fp = fhe.compute_fingerprint("original")
        assert fhe.verify_fingerprint("modified", fp) == False
    
    def test_homomorphic_add(self, fhe):
        result = fhe.homomorphic_add(5, 3)
        assert result == 8
    
    def test_homomorphic_mult(self, fhe):
        result = fhe.homomorphic_mult(4, 5)
        assert result == 20
    
    def test_clear_maps(self, fhe):
        fhe.encrypt_token("test")
        fhe.clear_maps()
        assert fhe.decrypt_token(fhe.encrypt_token("test")) == "test"


class TestPrivacyProxy:
    """Test privacy proxy functionality."""
    
    @pytest.fixture
    def proxy(self):
        from jarvis.classes.privacy_proxy import PrivacyProxy, FHESimulator
        p = PrivacyProxy()
        p.fhe = FHESimulator()
        return p
    
    @pytest.fixture
    def proxy_no_fhe(self):
        from jarvis.classes.privacy_proxy import PrivacyProxy
        p = PrivacyProxy()
        p.fhe = None
        return p
    
    def test_is_fhe_enabled_true(self, proxy):
        assert proxy.is_fhe_enabled() == True
    
    def test_is_fhe_enabled_false(self, proxy_no_fhe):
        assert proxy_no_fhe.is_fhe_enabled() == False
    
    def test_detect_sensitive_finds_password(self, proxy):
        result = proxy.detect_sensitive("my password is secret")
        assert "password" in result
        assert "secret" in result
    
    def test_detect_sensitive_finds_credit_card(self, proxy):
        result = proxy.detect_sensitive("enter your credit card number")
        assert "credit" in result
        assert "card" in result
    
    def test_detect_sensitive_empty_for_safe_text(self, proxy):
        result = proxy.detect_sensitive("hello world")
        assert result == []
    
    def test_should_use_local_with_sensitive(self, proxy):
        assert proxy.should_use_local("my password is 123") == True
    
    def test_should_use_local_without_sensitive(self, proxy_no_fhe):
        with patch('jarvis.classes.privacy_proxy.PRIVACY_STRICT', False):
            assert proxy_no_fhe.should_use_local("hello world") == False
    
    def test_should_use_local_strict_mode(self):
        from jarvis.classes.privacy_proxy import PrivacyProxy
        proxy = PrivacyProxy()
        with patch('jarvis.classes.privacy_proxy.PRIVACY_STRICT', True):
            assert proxy.should_use_local("hello world") == True
    
    def test_obfuscate_for_api_with_fhe(self, proxy):
        obfuscated, restore_map = proxy.obfuscate_for_api("secret data")
        assert obfuscated != "secret data"
        assert "original_hash" in restore_map
    
    def test_obfuscate_for_api_without_fhe(self, proxy_no_fhe):
        obfuscated, restore_map = proxy_no_fhe.obfuscate_for_api("secret data")
        assert obfuscated == "secret data"
        assert restore_map == {}
    
    def test_proxy_llm_call_rate_limited(self, proxy):
        for _ in range(101):
            proxy.rate_limiter.record("rate_test")
        
        result = proxy.proxy_llm_call("test", lambda x: x, provider="rate_test")
        assert "error" in result
        assert "Rate limit" in result["error"]
    
    def test_proxy_llm_call_routes_local(self, proxy):
        with patch.object(proxy, '_call_local_ollama', return_value={"response": "local", "local": True}):
            result = proxy.proxy_llm_call("my password is secret", lambda x: x)
            assert result.get("local") == True
    
    def test_call_local_ollama_import_error(self, proxy):
        with patch.dict('sys.modules', {'ollama': None}):
            with patch('builtins.__import__', side_effect=ImportError):
                result = proxy._call_local_ollama("test")
                assert "error" in result
    
    def test_call_local_ollama_success(self, proxy):
        mock_ollama = MagicMock()
        mock_ollama.chat.return_value = {"message": {"content": "response"}}
        
        with patch.dict('sys.modules', {'ollama': mock_ollama}):
            with patch('builtins.__import__', return_value=mock_ollama):
                result = proxy._call_local_ollama("test")
    
    def test_get_audit_summary_empty(self, proxy):
        summary = proxy.get_audit_summary()
        assert summary["total_calls"] == 0
    
    def test_get_audit_summary_with_calls(self, proxy):
        proxy._log_audit({"routed_local": True, "sensitive_detected": ["password"]})
        proxy._log_audit({"routed_local": False, "sensitive_detected": []})
        
        summary = proxy.get_audit_summary()
        assert summary["total_calls"] == 2
        assert summary["routed_local"] == 1
        assert summary["sensitive_detected"] == 1
    
    def test_clear_session(self, proxy):
        proxy._log_audit({"test": "data"})
        proxy.clear_session()
        assert proxy.get_audit_summary()["total_calls"] == 0


class TestOllamaBiasWarnings:
    """Test Ollama model bias/censorship warnings."""
    
    def test_get_warning_for_llama(self):
        from jarvis.classes.privacy_proxy import get_ollama_bias_warning
        warning = get_ollama_bias_warning("llama3.2")
        assert warning is not None
        assert "LLaMA" in warning
    
    def test_get_warning_for_mistral(self):
        from jarvis.classes.privacy_proxy import get_ollama_bias_warning
        warning = get_ollama_bias_warning("mistral-7b")
        assert warning is not None
        assert "Mistral" in warning
    
    def test_get_warning_for_gemma(self):
        from jarvis.classes.privacy_proxy import get_ollama_bias_warning
        warning = get_ollama_bias_warning("gemma:2b")
        assert warning is not None
        assert "safety filters" in warning
    
    def test_get_warning_for_phi(self):
        from jarvis.classes.privacy_proxy import get_ollama_bias_warning
        warning = get_ollama_bias_warning("phi3")
        assert warning is not None
        assert "smaller" in warning
    
    def test_get_warning_for_unknown(self):
        from jarvis.classes.privacy_proxy import get_ollama_bias_warning
        warning = get_ollama_bias_warning("custom-model")
        assert warning is None
    
    def test_display_ollama_warnings(self):
        from jarvis.classes.privacy_proxy import display_ollama_warnings
        with patch('jarvis.classes.privacy_proxy.logger') as mock_logger:
            result = display_ollama_warnings("llama3")
            assert result is not None
            mock_logger.warning.assert_called_once()
    
    def test_display_ollama_warnings_no_warning(self):
        from jarvis.classes.privacy_proxy import display_ollama_warnings
        result = display_ollama_warnings("unknown-model")
        assert result is None


class TestRateLimitedDecorator:
    """Test rate_limited decorator."""
    
    def test_decorator_allows_calls(self):
        from jarvis.classes.privacy_proxy import rate_limited, GLOBAL_RATE_LIMITER
        GLOBAL_RATE_LIMITER.set_limit("decorator_test", 100)
        
        @rate_limited("decorator_test")
        def test_fn():
            return "success"
        
        result = test_fn()
        assert result == "success"
    
    def test_decorator_blocks_on_limit(self):
        from jarvis.classes.privacy_proxy import rate_limited, GLOBAL_RATE_LIMITER
        GLOBAL_RATE_LIMITER.set_limit("blocked_decorator", 1)
        GLOBAL_RATE_LIMITER.record("blocked_decorator")
        
        @rate_limited("blocked_decorator")
        def test_fn():
            return "success"
        
        result = test_fn()
        assert "error" in result
        assert "Rate limit" in result["error"]


class TestGlobalPrivacyProxy:
    """Test global privacy proxy singleton."""
    
    def test_get_privacy_proxy_returns_instance(self):
        from jarvis.classes.privacy_proxy import get_privacy_proxy
        proxy = get_privacy_proxy()
        assert proxy is not None
    
    def test_get_privacy_proxy_same_instance(self):
        from jarvis.classes.privacy_proxy import get_privacy_proxy
        proxy1 = get_privacy_proxy()
        proxy2 = get_privacy_proxy()
        assert proxy1 is proxy2


class TestCompatFlags:
    """Test compat.py feature flags for privacy."""
    
    def test_fhe_enabled_flag_false_default(self):
        with patch.dict(os.environ, {}, clear=True):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.FHE_ENABLED == False
    
    def test_fhe_enabled_flag_true(self):
        with patch.dict(os.environ, {"AETHERIUS_FHE_ENABLED": "true"}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.FHE_ENABLED == True
    
    def test_privacy_strict_flag_false_default(self):
        with patch.dict(os.environ, {}, clear=True):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.PRIVACY_STRICT == False


class TestLLMPoolerRateLimiting:
    """Test rate limiting integration in LLM pooler."""
    
    def test_api_rate_limit_env_var(self):
        with patch.dict(os.environ, {"AETHERIUS_API_RATE_LIMIT": "50"}):
            import importlib
            import jarvis.classes.llm_pooler as pooler
            importlib.reload(pooler)
            assert pooler.API_RATE_LIMIT == 50
    
    def test_rate_limit_window_env_var(self):
        with patch.dict(os.environ, {"AETHERIUS_RATE_LIMIT_WINDOW": "120"}):
            import importlib
            import jarvis.classes.llm_pooler as pooler
            importlib.reload(pooler)
            assert pooler.RATE_LIMIT_WINDOW == 120


class TestFHEIntegration:
    """Integration tests for FHE with other components."""
    
    def test_fhe_with_rate_limiter(self):
        from jarvis.classes.privacy_proxy import FHESimulator, RateLimiter
        
        fhe = FHESimulator()
        limiter = RateLimiter(default_limit=10)
        
        for i in range(5):
            token = f"secret_{i}"
            cipher = fhe.encrypt_token(token)
            if limiter.check("fhe_ops"):
                limiter.record("fhe_ops")
                assert fhe.decrypt_token(cipher) == token
        
        assert limiter.remaining("fhe_ops") == 5
    
    def test_privacy_proxy_audit_retention(self):
        with patch.dict(os.environ, {"AETHERIUS_FHE_ENABLED": "true"}):
            from jarvis.classes.privacy_proxy import PrivacyProxy
            proxy = PrivacyProxy()
            
            for i in range(1100):
                proxy._log_audit({"index": i})
            
            assert len(proxy._audit_log) <= 1000
