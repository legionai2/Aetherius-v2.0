"""
Comprehensive tests for jarvis/classes/privacy_proxy.py
Targets: RateLimiter, GLOBAL_RATE_LIMITER
"""

import pytest
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestPrivacyProxyImport:
    """Test privacy_proxy module imports."""
    
    def test_privacy_proxy_import(self):
        from jarvis.classes import privacy_proxy
        assert privacy_proxy is not None
    
    def test_rate_limiter_import(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        assert RateLimiter is not None
    
    def test_global_rate_limiter_import(self):
        from jarvis.classes.privacy_proxy import GLOBAL_RATE_LIMITER
        assert GLOBAL_RATE_LIMITER is not None
    
    def test_constants_import(self):
        from jarvis.classes.privacy_proxy import FHE_ENABLED, PRIVACY_STRICT, DEFAULT_RATE_LIMIT
        assert isinstance(FHE_ENABLED, bool)
        assert isinstance(PRIVACY_STRICT, bool)
        assert DEFAULT_RATE_LIMIT > 0


class TestRateLimiterInit:
    """Test RateLimiter initialization."""
    
    def test_init_default(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter()
        assert rl.default_limit > 0
        assert rl.window_seconds == 60
    
    def test_init_custom(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(default_limit=50, window_seconds=30)
        assert rl.default_limit == 50
        assert rl.window_seconds == 30


class TestRateLimiterSetLimit:
    """Test set_limit and get_limit."""
    
    def test_set_and_get_limit(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(default_limit=100)
        rl.set_limit("openai", 10)
        assert rl.get_limit("openai") == 10
    
    def test_get_default_limit(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(default_limit=100)
        assert rl.get_limit("unknown_provider") == 100


class TestRateLimiterCheck:
    """Test check method."""
    
    def test_check_allowed(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(default_limit=10)
        assert rl.check("test_provider") is True
    
    def test_check_blocked(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(default_limit=2, window_seconds=60)
        rl.record("test_provider")
        rl.record("test_provider")
        assert rl.check("test_provider") is False


class TestRateLimiterRecord:
    """Test record method."""
    
    def test_record_call(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter()
        initial = rl.remaining("test")
        rl.record("test")
        assert rl.remaining("test") == initial - 1


class TestRateLimiterRemaining:
    """Test remaining method."""
    
    def test_remaining_initial(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(default_limit=100)
        assert rl.remaining("fresh_provider") == 100
    
    def test_remaining_after_calls(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(default_limit=10)
        rl.record("test")
        rl.record("test")
        assert rl.remaining("test") == 8


class TestRateLimiterResetIn:
    """Test reset_in method."""
    
    def test_reset_in_no_calls(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter()
        assert rl.reset_in("fresh_provider") == 0
    
    def test_reset_in_after_call(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(window_seconds=60)
        rl.record("test")
        reset_time = rl.reset_in("test")
        assert 0 <= reset_time <= 60


class TestRateLimiterWait:
    """Test wait_if_needed method."""
    
    def test_wait_not_needed(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(default_limit=100)
        result = rl.wait_if_needed("test", timeout=0.1)
        assert result is True


class TestCleanupOldCalls:
    """Test _cleanup_old_calls method."""
    
    def test_cleanup(self):
        from jarvis.classes.privacy_proxy import RateLimiter
        rl = RateLimiter(window_seconds=1)
        rl.record("test")
        time.sleep(1.1)
        rl._cleanup_old_calls("test", time.time())
        assert rl.remaining("test") == rl.default_limit


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
