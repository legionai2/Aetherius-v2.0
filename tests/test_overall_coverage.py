"""
Comprehensive tests targeting 0% coverage modules for 60%+ overall coverage.
Covers: storage.py, save_manager.py, compat.py, llm_pooler.py, samples.py, config.py, monitoring.py, auth.py
"""
import os
import json
import pytest
import tempfile
import threading
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock


class TestConnectionPool:
    """Tests for SQLite connection pool in storage.py."""
    
    @pytest.fixture
    def pool(self, tmp_path):
        """Create connection pool with temp database."""
        from jarvis.classes.storage import ConnectionPool
        db_path = str(tmp_path / "test.db")
        return ConnectionPool(db_path, pool_size=3, timeout=5.0)
    
    def test_init_creates_pool(self, pool):
        """Test pool initialization creates connections."""
        assert pool.pool_size == 3
        assert len(pool._pool) == 3
    
    def test_get_connection_returns_conn(self, pool):
        """Test getting connection from pool."""
        with pool.get_connection() as conn:
            assert conn is not None
            cursor = conn.execute("SELECT 1")
            assert cursor.fetchone()[0] == 1
    
    def test_connection_returned_to_pool(self, pool):
        """Test connection returned after context exit."""
        initial_size = len(pool._pool)
        with pool.get_connection():
            assert len(pool._pool) == initial_size - 1
        assert len(pool._pool) == initial_size
    
    def test_execute_uses_pooled_connection(self, pool):
        """Test execute method uses pool."""
        cursor = pool.execute("SELECT 42 as answer")
        assert cursor.fetchone()[0] == 42
    
    def test_pool_exhaustion_creates_temp_conn(self, tmp_path):
        """Test temporary connection when pool exhausted."""
        from jarvis.classes.storage import ConnectionPool
        db_path = str(tmp_path / "test2.db")
        small_pool = ConnectionPool(db_path, pool_size=1)
        with small_pool.get_connection() as c1:
            with small_pool.get_connection() as c2:
                assert c2 is not None
    
    def test_wal_mode_enabled(self, pool):
        """Test WAL mode is enabled."""
        with pool.get_connection() as conn:
            cursor = conn.execute("PRAGMA journal_mode")
            mode = cursor.fetchone()[0]
            assert mode.lower() == "wal"


class TestStorageManager:
    """Tests for StorageManager class."""
    
    @pytest.fixture
    def storage(self, tmp_path):
        """Create storage manager with temp database."""
        from jarvis.classes.storage import StorageManager
        db_path = str(tmp_path / "storage.db")
        return StorageManager(db_path)
    
    def test_init_creates_tables(self, storage):
        """Test storage initialization creates tables."""
        with storage.pool.get_connection() as conn:
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            assert 'conversations' in tables
    
    def test_set_preference(self, storage):
        """Test setting a preference."""
        storage.set_preference("theme", "dark")
        value = storage.get_preference("theme")
        assert value == "dark"
    
    def test_get_preference_default(self, storage):
        """Test getting preference with default."""
        value = storage.get_preference("nonexistent", "default_val")
        assert value == "default_val"
    
    def test_add_conversation(self, storage):
        """Test adding conversation."""
        conv_id = storage.add_conversation("user", "Hello", {"source": "test"})
        assert conv_id is not None
    
    def test_search_conversations(self, storage):
        """Test searching conversations."""
        storage.add_conversation("user", "Hello world test", {})
        results = storage.search_conversations("world")
        assert isinstance(results, list)
    
    def test_get_stats(self, storage):
        """Test getting storage stats."""
        stats = storage.get_stats()
        assert 'total_conversations' in stats


class TestSaveManager:
    """Tests for auto-save manager."""
    
    @pytest.fixture
    def save_mgr(self, tmp_path, monkeypatch):
        """Create save manager with temp directory."""
        monkeypatch.setenv("AETHERIUS_DATA_DIR", str(tmp_path))
        from jarvis.classes import save_manager
        save_manager.DATA_DIR = tmp_path
        save_manager.SAVE_FILE = tmp_path / "autosave.enc"
        save_manager.LOCK_FILE = tmp_path / ".autosave.lock"
        from jarvis.classes.save_manager import SaveManager
        return SaveManager(interval=1, enabled=True)
    
    def test_set_and_get(self, save_mgr):
        """Test setting and getting values."""
        save_mgr.set("test_key", "test_value")
        assert save_mgr.get("test_key") == "test_value"
    
    def test_get_default(self, save_mgr):
        """Test get with default value."""
        assert save_mgr.get("missing", "default") == "default"
    
    def test_delete(self, save_mgr):
        """Test deleting a key."""
        save_mgr.set("to_delete", "value")
        save_mgr.delete("to_delete")
        assert save_mgr.get("to_delete") is None
    
    def test_start_stop(self, save_mgr):
        """Test starting and stopping auto-save thread."""
        save_mgr.start()
        assert save_mgr._thread is not None
        save_mgr.stop()
    
    def test_save_now_encrypts(self, save_mgr, tmp_path):
        """Test immediate save encrypts data."""
        save_mgr.set("encrypted_key", "secret_data")
        save_mgr._save_now()
        save_file = tmp_path / "autosave.enc"
        if save_file.exists():
            raw = save_file.read_bytes()
            assert b"secret_data" not in raw
    
    def test_has_key(self, save_mgr):
        """Test checking if key exists."""
        save_mgr.set("exists", "value")
        assert save_mgr.get("exists") is not None
        assert save_mgr.get("missing") is None
    
    def test_dirty_flag(self, save_mgr):
        """Test dirty flag set on modification."""
        save_mgr.set("key", "value")
        assert save_mgr._dirty is True


class TestCompat:
    """Tests for backward compatibility module."""
    
    def test_deprecated_decorator(self):
        """Test deprecated function emits warning."""
        from jarvis.compat import deprecated
        
        @deprecated("new_func", "3.0.0")
        def old_func():
            return "result"
        
        with pytest.warns(DeprecationWarning, match="deprecated"):
            result = old_func()
        assert result == "result"
    
    def test_feature_flag_default(self):
        """Test feature flag with default."""
        from jarvis.compat import feature_flag
        result = feature_flag("NONEXISTENT_FLAG", False)
        assert result is False
    
    def test_feature_flag_enabled(self, monkeypatch):
        """Test feature flag when enabled."""
        monkeypatch.setenv("AETHERIUS_TEST_FLAG", "true")
        from jarvis.compat import feature_flag
        result = feature_flag("TEST_FLAG", False)
        assert result is True
    
    def test_check_compat_version_pass(self):
        """Test version check passes."""
        from jarvis.compat import check_compat_version
        assert check_compat_version("2.0.0", "2.1.0") is True
    
    def test_check_compat_version_fail(self):
        """Test version check fails."""
        from jarvis.compat import check_compat_version
        assert check_compat_version("3.0.0", "2.0.0") is False
    
    def test_get_ai_response_deprecated(self):
        """Test legacy get_ai_response emits warning."""
        from jarvis.compat import get_ai_response
        with patch('jarvis.utils.ask_grok', return_value="response"):
            with pytest.warns(DeprecationWarning):
                get_ai_response("test")
    
    def test_query_ai_modern(self):
        """Test modern query_ai interface."""
        from jarvis.compat import query_ai
        with patch('jarvis.utils.ask_grok', return_value="response"):
            result = query_ai("test prompt")
            assert result == "response"


class TestLLMPooler:
    """Tests for LLM pooling module."""
    
    def test_call_llm_unknown_provider(self):
        """Test calling unknown provider returns error."""
        from jarvis.classes.llm_pooler import _call_llm
        result = _call_llm("unknown_provider", "test")
        assert result["error"] == "Unknown provider"
    
    def test_call_llm_missing_api_key(self):
        """Test calling without API key returns error."""
        from jarvis.classes.llm_pooler import _call_llm
        with patch.dict(os.environ, {}, clear=True):
            result = _call_llm("grok", "test")
            assert "Missing" in result["error"]
    
    def test_score_response_empty(self):
        """Test scoring empty response."""
        from jarvis.classes.llm_pooler import _score_response
        score = _score_response({"response": None})
        assert score == 0
    
    def test_score_response_with_keywords(self):
        """Test scoring response with Stoic keywords."""
        from jarvis.classes.llm_pooler import _score_response
        score = _score_response({"response": "Practice stoic virtue with wisdom and courage."})
        assert score > 10
    
    def test_pool_llms_no_providers(self):
        """Test pooling with no configured providers."""
        from jarvis.classes.llm_pooler import pool_llms
        with patch.dict(os.environ, {}, clear=True):
            result = pool_llms("test", providers=[])
            assert result.get("offline") or result.get("error")
    
    @patch('jarvis.classes.llm_pooler.requests.post')
    def test_pool_llms_success(self, mock_post, monkeypatch):
        """Test successful LLM pool response."""
        monkeypatch.setenv("XAI_API_KEY", "test-key")
        mock_resp = Mock()
        mock_resp.elapsed.total_seconds.return_value = 0.5
        mock_resp.json.return_value = {"choices": [{"message": {"content": "Stoic wisdom response"}}]}
        mock_resp.raise_for_status = Mock()
        mock_post.return_value = mock_resp
        
        from jarvis.classes.llm_pooler import pool_llms
        result = pool_llms("test prompt", providers=["grok"])
        assert result.get("responses") or result.get("top_response")
    
    @patch('jarvis.classes.llm_pooler.requests.post')
    def test_call_llm_timeout(self, mock_post):
        """Test LLM call timeout handling."""
        import requests
        mock_post.side_effect = requests.exceptions.Timeout()
        from jarvis.classes.llm_pooler import _call_llm
        with patch.dict(os.environ, {"XAI_API_KEY": "test"}):
            result = _call_llm("grok", "test")
            assert result["error"] == "Timeout"


class TestSamplesManager:
    """Tests for sample commands manager."""
    
    @pytest.fixture
    def samples(self, tmp_path):
        """Create samples manager with temp file."""
        from jarvis.classes.samples import SamplesManager
        return SamplesManager(str(tmp_path / "samples.json"))
    
    def test_load_defaults(self, samples):
        """Test loading default samples."""
        assert "philosophy" in samples.samples
        assert "productivity" in samples.samples
    
    def test_get_random_any(self, samples):
        """Test getting random sample from any category."""
        sample = samples.get_random()
        assert isinstance(sample, str)
    
    def test_get_random_category(self, samples):
        """Test getting random sample from specific category."""
        sample = samples.get_random("philosophy")
        assert sample in samples.samples["philosophy"]
    
    def test_get_category_samples(self, samples):
        """Test getting multiple samples from category."""
        results = samples.get_category_samples("productivity", limit=3)
        assert len(results) <= 3
    
    def test_get_all_categories(self, samples):
        """Test getting all category names."""
        categories = samples.get_all_categories()
        assert "philosophy" in categories
        assert "creativity" in categories
    
    def test_get_onboarding_tour(self, samples):
        """Test getting onboarding tour steps."""
        tour = samples.get_onboarding_tour()
        assert isinstance(tour, list)
        assert all("step" in t for t in tour)
    
    def test_save_samples(self, samples, tmp_path):
        """Test saving samples to file."""
        samples.save_samples(samples.samples)
        assert (tmp_path / "samples.json").exists()


class TestConfigManager:
    """Tests for configuration manager."""
    
    @pytest.fixture
    def config(self, tmp_path):
        """Create config manager with temp file."""
        from jarvis.classes.config import ConfigManager
        return ConfigManager(str(tmp_path / "config.json"))
    
    def test_load_defaults(self, config):
        """Test loading default configuration."""
        assert "llm" in config.settings
        assert "features" in config.settings
    
    def test_get_nested_key(self, config):
        """Test getting nested configuration value."""
        provider = config.get("llm.provider")
        assert provider == "grok"
    
    def test_get_missing_key(self, config):
        """Test getting missing key returns default."""
        value = config.get("nonexistent.key", "default")
        assert value == "default"
    
    def test_set_nested_key(self, config):
        """Test setting nested configuration value."""
        config.set("llm.temperature", 0.5)
        assert config.get("llm.temperature") == 0.5
    
    def test_set_creates_path(self, config):
        """Test setting creates nested path."""
        config.set("new.nested.key", "value")
        assert config.get("new.nested.key") == "value"
    
    def test_export_config(self, config):
        """Test exporting configuration."""
        exported = config.export_config()
        assert isinstance(exported, str)
        assert "llm" in exported
    
    def test_save_persists(self, config, tmp_path):
        """Test save persists to disk."""
        config.set("test.key", "value")
        config.save()
        assert (tmp_path / "config.json").exists()


class TestMonitoring:
    """Tests for system monitoring module."""
    
    def test_monitor_init(self):
        """Test SystemMonitor initialization."""
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        assert monitor.enabled is False
    
    def test_start_monitoring(self):
        """Test starting monitoring."""
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        result = monitor.start_monitoring()
        assert "monitoring" in result.lower() or "activated" in result.lower()
        monitor.stop_monitoring()
    
    def test_stop_monitoring(self):
        """Test stopping monitoring."""
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        result = monitor.stop_monitoring()
        assert "deactivated" in result.lower() or "monitoring" in result.lower()
    
    def test_get_status(self):
        """Test getting system status."""
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        status = monitor.get_status()
        assert isinstance(status, str)
        assert "System" in status or "CPU" in status


class TestRBAC:
    """Tests for RBAC authentication module."""
    
    def test_rbac_init(self):
        """Test RBACManager initialization."""
        from jarvis.classes.auth import RBACManager
        rbac = RBACManager()
        assert rbac.users is not None
    
    def test_create_user(self):
        """Test creating a user."""
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        user = rbac.create_user("testuser", Role.USER)
        assert user.username == "testuser"
        assert user.role == Role.USER
    
    def test_get_user(self):
        """Test getting a user."""
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        rbac.create_user("findme", Role.USER)
        user = rbac.get_user("findme")
        assert user is not None
        assert user.username == "findme"
    
    def test_check_permission(self):
        """Test checking user permission."""
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        rbac.create_user("admin", Role.ADMIN)
        assert rbac.check_permission("admin", "admin") is True
        assert rbac.check_permission("admin", "read") is True
    
    def test_check_permission_denied(self):
        """Test permission denied for guest."""
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        rbac.create_user("guest", Role.GUEST)
        assert rbac.check_permission("guest", "admin") is False


class TestUtilsError:
    """Tests for error handling utilities."""
    
    def test_get_meme_error(self):
        """Test getting meme-style error message."""
        from jarvis.utils_error import get_meme_error
        error = get_meme_error("TestError")
        assert isinstance(error, str)
    
    def test_format_meme_error(self):
        """Test formatting error with meme."""
        from jarvis.utils_error import format_meme_error
        try:
            raise ValueError("test error")
        except Exception as e:
            formatted = format_meme_error(e)
            assert "error" in formatted.lower() or "value" in formatted.lower()
    
    def test_get_meme_for_exception(self):
        """Test getting meme for exception type."""
        from jarvis.utils_error import get_meme_error
        error = get_meme_error("ConnectionError")
        assert isinstance(error, str)
        assert len(error) > 0
    
    def test_format_with_different_errors(self):
        """Test formatting different error types."""
        from jarvis.utils_error import format_meme_error
        errors = [KeyError("missing"), TypeError("wrong type"), RuntimeError("failed")]
        for e in errors:
            formatted = format_meme_error(e)
            assert isinstance(formatted, str)
    
    def test_log_tool_error(self):
        """Test logging tool error."""
        from jarvis.utils_error import log_tool_error
        log_tool_error("test_tool", Exception("Test error"))


class TestVision:
    """Tests for vision module."""
    
    def test_vision_init(self):
        """Test VisionSystem class initialization."""
        from jarvis.classes.vision import VisionSystem
        vision = VisionSystem(ask_grok_func=Mock(), offline_mode=True)
        assert vision is not None
        assert vision.offline_mode is True
    
    def test_vision_give_consent(self):
        """Test giving consent for AI analysis."""
        from jarvis.classes.vision import VisionSystem
        vision = VisionSystem(ask_grok_func=Mock())
        result = vision.give_consent()
        assert vision.consent_given is True
        assert "consent" in result.lower()
    
    def test_vision_revoke_consent(self):
        """Test revoking consent."""
        from jarvis.classes.vision import VisionSystem
        vision = VisionSystem(ask_grok_func=Mock())
        vision.give_consent()
        result = vision.revoke_consent()
        assert vision.consent_given is False
    
    def test_analyze_image_not_found(self):
        """Test analyzing non-existent image."""
        from jarvis.classes.vision import VisionSystem
        vision = VisionSystem(ask_grok_func=Mock())
        result = vision.analyze_image("nonexistent.jpg")
        assert "not found" in result.lower() or "error" in result.lower()


class TestUnifiedSearch:
    """Tests for unified search module."""
    
    def test_search_init(self):
        """Test UnifiedSearch initialization."""
        from jarvis.unified_search import UnifiedSearch
        search = UnifiedSearch()
        assert search is not None
    
    def test_search_all(self):
        """Test search_all method."""
        from jarvis.unified_search import UnifiedSearch
        search = UnifiedSearch()
        results = search.search_all("test query")
        assert isinstance(results, dict)
        assert "summary" in results
    
    def test_search_all_with_limit(self):
        """Test search with limit parameter."""
        from jarvis.unified_search import UnifiedSearch
        search = UnifiedSearch()
        results = search.search_all("test", limit=5)
        assert isinstance(results, dict)
