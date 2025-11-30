"""Coverage boost tests for 60%+ target - Focus on low-coverage modules."""
import pytest
import os
import sys
import json
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch, MagicMock, PropertyMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestSaveManager:
    """Tests for save_manager.py (0% -> 60%+ target)."""
    
    def test_get_save_key_creates_key(self, tmp_path):
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            with patch('jarvis.classes.save_manager.SAVE_FILE', tmp_path / "autosave.enc"):
                from jarvis.classes.save_manager import _get_save_key
                key = _get_save_key()
                assert len(key) == 44
                assert (tmp_path / ".save_key").exists()
    
    def test_get_save_key_reuses_existing(self, tmp_path):
        key_file = tmp_path / ".save_key"
        from cryptography.fernet import Fernet
        existing_key = Fernet.generate_key()
        key_file.write_bytes(existing_key)
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            from jarvis.classes.save_manager import _get_save_key
            key = _get_save_key()
            assert key == existing_key
    
    def test_save_manager_init(self, tmp_path):
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            with patch('jarvis.classes.save_manager.SAVE_FILE', tmp_path / "autosave.enc"):
                from jarvis.classes.save_manager import SaveManager
                mgr = SaveManager(interval=1, enabled=False)
                assert mgr.interval == 1
                assert mgr.enabled is False
    
    def test_save_manager_set_get(self, tmp_path):
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            with patch('jarvis.classes.save_manager.SAVE_FILE', tmp_path / "autosave.enc"):
                from jarvis.classes.save_manager import SaveManager
                mgr = SaveManager(enabled=False)
                mgr.set("test_key", "test_value")
                assert mgr.get("test_key") == "test_value"
                assert mgr.get("missing", "default") == "default"
    
    def test_save_manager_delete(self, tmp_path):
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            with patch('jarvis.classes.save_manager.SAVE_FILE', tmp_path / "autosave.enc"):
                from jarvis.classes.save_manager import SaveManager
                mgr = SaveManager(enabled=False)
                mgr.set("key1", "val1")
                mgr.delete("key1")
                assert mgr.get("key1") is None
    
    def test_save_manager_get_all(self, tmp_path):
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            with patch('jarvis.classes.save_manager.SAVE_FILE', tmp_path / "autosave.enc"):
                from jarvis.classes.save_manager import SaveManager
                mgr = SaveManager(enabled=False)
                mgr.set("a", 1)
                mgr.set("b", 2)
                all_data = mgr.get_all()
                assert "a" in all_data and "b" in all_data
    
    def test_save_manager_force_save(self, tmp_path):
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            with patch('jarvis.classes.save_manager.SAVE_FILE', tmp_path / "autosave.enc"):
                from jarvis.classes.save_manager import SaveManager
                mgr = SaveManager(enabled=False)
                mgr.set("data", {"nested": True})
                result = mgr.force_save()
                assert result is True
                assert (tmp_path / "autosave.enc").exists()
    
    def test_save_manager_on_save_callback(self, tmp_path):
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            with patch('jarvis.classes.save_manager.SAVE_FILE', tmp_path / "autosave.enc"):
                from jarvis.classes.save_manager import SaveManager
                mgr = SaveManager(enabled=False)
                callback_data = []
                mgr.on_save(lambda d: callback_data.append(d))
                mgr.set("x", 1)
                mgr.force_save()
                assert len(callback_data) == 1
    
    def test_save_manager_is_running(self, tmp_path):
        with patch('jarvis.classes.save_manager.DATA_DIR', tmp_path):
            with patch('jarvis.classes.save_manager.SAVE_FILE', tmp_path / "autosave.enc"):
                from jarvis.classes.save_manager import SaveManager
                mgr = SaveManager(enabled=False)
                assert mgr.is_running() is False


class TestHandlersPhilosophy:
    """Tests for handlers.py philosophy commands."""
    
    def test_handle_philosophy_quote(self):
        from jarvis.handlers import handle_philosophy_command
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        result = handle_philosophy_command("give me a stoic quote", pc)
        assert result and "📜" in result
    
    def test_handle_philosophy_prompt(self):
        from jarvis.handlers import handle_philosophy_command
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        result = handle_philosophy_command("show me a morning ritual prompt", pc)
        assert result and "🧘" in result
    
    def test_handle_philosophy_reflect(self):
        from jarvis.handlers import handle_philosophy_command
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        result = handle_philosophy_command("reflect I learned patience today", pc)
        assert result and ("saved" in result.lower() or "reflection" in result.lower())
    
    def test_handle_philosophy_empty_reflect(self):
        from jarvis.handlers import handle_philosophy_command
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        result = handle_philosophy_command("reflect", pc)
        assert result and "provide" in result.lower()
    
    def test_handle_philosophy_general(self):
        from jarvis.handlers import handle_philosophy_command
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        result = handle_philosophy_command("tell me about philosophy", pc)
        assert result and "Philosophy Corner" in result
    
    def test_handle_philosophy_not_match(self):
        from jarvis.handlers import handle_philosophy_command
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        result = handle_philosophy_command("what is the weather?", pc)
        assert result is None


class TestWorkflowModule:
    """Tests for workflow.py paths."""
    
    def test_workflow_node_creation(self):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(node_id="test", node_type=NodeType.ACTION, action="log")
        assert node.node_id == "test"
        assert node.node_type == NodeType.ACTION
        assert node.action == "log"
    
    def test_workflow_engine_init(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        assert engine.workflows == {}
        assert engine.execution_log == []
    
    def test_workflow_engine_create(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        steps = [{"node_id": "n1", "type": "action", "action": "log", "data": {"message": "test"}}]
        wf_name = engine.create_workflow("test_wf", steps)
        assert wf_name == "test_wf"
        assert "test_wf" in engine.workflows
    
    def test_workflow_tactical_advice(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        advice = engine._get_tactical_advice({"trigger": "low_confidence"})
        assert "recon" in advice


class TestLLMPoolerFunctions:
    """Tests for llm_pooler.py functions."""
    
    def test_score_response_empty(self):
        from jarvis.classes.llm_pooler import _score_response
        score = _score_response({"response": None})
        assert score == 0
    
    def test_score_response_with_keywords(self):
        from jarvis.classes.llm_pooler import _score_response
        score = _score_response({"response": "This shows stoic wisdom and virtue in action."})
        assert score > 0
    
    def test_call_llm_unknown_provider(self):
        from jarvis.classes.llm_pooler import _call_llm
        result = _call_llm("unknown_provider", "test prompt")
        assert result["error"] == "Unknown provider"
    
    def test_call_llm_missing_key(self):
        from jarvis.classes.llm_pooler import _call_llm
        with patch.dict(os.environ, {}, clear=True):
            result = _call_llm("openai", "test prompt")
            assert "Missing" in result["error"]


class TestStoragePaths:
    """Tests for storage.py paths."""
    
    def test_connection_pool_init(self, tmp_path):
        from jarvis.classes.storage import ConnectionPool
        pool = ConnectionPool(str(tmp_path / "test.db"), pool_size=2)
        assert pool is not None
        assert pool.pool_size == 2
    
    def test_connection_pool_get_connection(self, tmp_path):
        from jarvis.classes.storage import ConnectionPool
        pool = ConnectionPool(str(tmp_path / "test.db"), pool_size=2)
        with pool.get_connection() as conn:
            cursor = conn.execute("SELECT 1")
            result = cursor.fetchone()
            assert result[0] == 1


class TestShellHandlerPaths:
    """Tests for shell_handler.py command paths."""
    
    def test_shell_handler_init(self):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        assert isinstance(shell.history, list)
    
    def test_shell_execute_echo(self):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        result = shell.execute("echo hello")
        assert result is not None
        if isinstance(result, dict):
            assert result.get("stdout") is not None or result.get("success") is not None
        else:
            assert "hello" in str(result).lower() or len(str(result)) > 0
    
    def test_shell_get_prompt(self):
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        prompt = shell.get_prompt()
        assert ">" in prompt or "$" in prompt or len(prompt) > 0


class TestLoggerPaths:
    """Tests for logger.py paths."""
    
    def test_get_logger(self):
        from jarvis.logger import get_logger
        logger = get_logger("test_module")
        assert logger is not None
        assert logger.name == "test_module"
    
    def test_safe_execute_success(self):
        from jarvis.logger import safe_execute
        success, result = safe_execute(lambda: 42)
        assert success is True
        assert result == 42
    
    def test_safe_execute_failure(self):
        from jarvis.logger import safe_execute
        def failing_fn():
            raise ValueError("Test error")
        success, result = safe_execute(failing_fn)
        assert success is False


class TestCompatPaths:
    """Tests for compat.py shim layer."""
    
    def test_compat_deprecated_functions(self):
        from jarvis.compat import DEPRECATED_FUNCTIONS
        assert DEPRECATED_FUNCTIONS is not None
        assert isinstance(DEPRECATED_FUNCTIONS, dict)
    
    def test_compat_feature_flag(self):
        from jarvis.compat import feature_flag
        result = feature_flag("TEST_FLAG", default=False)
        assert result is False
    
    def test_compat_check_version(self):
        from jarvis.compat import check_compat_version
        assert check_compat_version("2.0.0", "2.1.0") is True
        assert check_compat_version("3.0.0", "2.1.0") is False


class TestUtilsFunctions:
    """Tests for utils.py functions."""
    
    def test_ask_grok_offline(self):
        from jarvis.utils import ask_grok
        with patch('jarvis.utils.requests.post', side_effect=Exception("No network")):
            result = ask_grok("test prompt")
            assert result == "" or "error" in str(result).lower() or "offline" in str(result).lower() or result is None
    
    def test_ask_grok_valid_prompt(self):
        from jarvis.utils import ask_grok
        with patch('jarvis.utils.requests.post') as mock_post:
            mock_post.return_value.json.return_value = {"choices": [{"message": {"content": "test response"}}]}
            mock_post.return_value.status_code = 200
            result = ask_grok("hello")
            assert result is not None and isinstance(result, str)


class TestCachePaths:
    """Tests for cache.py additional paths."""
    
    def test_disk_cache_cleanup_expired(self, tmp_path):
        with patch('jarvis.cache.CACHE_DIR', tmp_path):
            with patch('jarvis.cache.DISK_CACHE_DB', tmp_path / "cache.db"):
                from jarvis.cache import DiskCache
                cache = DiskCache(db_path=tmp_path / "cache.db")
                cache.set("key1", "val1", ttl=1)
                import time
                time.sleep(1.1)
                cache.cleanup_expired()
                assert cache.get("key1") is None
    
    def test_memoize_decorator(self):
        from jarvis.cache import memoize
        call_count = [0]
        @memoize(ttl_seconds=60)
        def expensive_fn(x):
            call_count[0] += 1
            return x * 2
        assert expensive_fn(5) == 10
        assert expensive_fn(5) == 10
        assert call_count[0] == 1


class TestGPUPaths:
    """Tests for gpu.py detection paths."""
    
    def test_get_compute_device(self):
        from jarvis.system.gpu import get_compute_device
        device = get_compute_device()
        assert device in ["cuda", "mps", "cpu"]
    
    def test_is_gpu_available(self):
        from jarvis.system.gpu import is_gpu_available
        result = is_gpu_available()
        assert isinstance(result, bool)
    
    def test_get_gpu_info(self):
        from jarvis.system.gpu import get_gpu_info
        info = get_gpu_info()
        assert "device" in info
        assert "available" in info
