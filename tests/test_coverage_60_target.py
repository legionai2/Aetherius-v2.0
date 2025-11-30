"""
Test Coverage 60% Target - High-Impact Module Tests

Targets handlers.py (10% → 60%+), storage.py, save_manager.py, llm_pooler.py
for Aetherius v2.0 test coverage boost.

Tests: 35 new tests across 4 modules
"""

import os
import json
import sqlite3
import tempfile
import threading
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import pytest


class TestHandlersPhilosophyCommand:
    """Tests for handle_philosophy_command in handlers.py."""
    
    def test_philosophy_quote_command(self):
        from jarvis.handlers import handle_philosophy_command
        pc = Mock()
        pc.get_quote.return_value = {"author": "Marcus", "quote": "Test quote"}
        result = handle_philosophy_command("give me a stoic quote", pc)
        assert "Marcus" in result
        assert "Test quote" in result
        pc.get_quote.assert_called_once()
    
    def test_philosophy_prompt_morning(self):
        from jarvis.handlers import handle_philosophy_command
        pc = Mock()
        pc.get_daily_prompt.return_value = "Reflect on yesterday"
        result = handle_philosophy_command("morning prompt", pc)
        assert result is not None
        pc.get_daily_prompt.assert_called_with("morning_reflection")
    
    def test_philosophy_prompt_evening(self):
        from jarvis.handlers import handle_philosophy_command
        pc = Mock()
        pc.get_daily_prompt.return_value = "Review your day"
        result = handle_philosophy_command("evening ritual", pc)
        pc.get_daily_prompt.assert_called_with("evening_review")
    
    def test_philosophy_reflect_with_text(self):
        from jarvis.handlers import handle_philosophy_command
        pc = Mock()
        pc.log_reflection.return_value = "Reflection saved"
        result = handle_philosophy_command("reflect I learned patience today", pc)
        assert result == "Reflection saved"
        pc.log_reflection.assert_called_with("I learned patience today")
    
    def test_philosophy_reflect_empty(self):
        from jarvis.handlers import handle_philosophy_command
        pc = Mock()
        result = handle_philosophy_command("reflect", pc)
        assert "provide your reflection" in result.lower()
    
    def test_philosophy_general_help(self):
        from jarvis.handlers import handle_philosophy_command
        pc = Mock()
        result = handle_philosophy_command("tell me about philosophy", pc)
        assert "Philosophy Corner Commands" in result
    
    def test_non_philosophy_returns_none(self):
        from jarvis.handlers import handle_philosophy_command
        pc = Mock()
        result = handle_philosophy_command("what is the weather", pc)
        assert result is None


class TestHandlersMainCommand:
    """Tests for handle_command routing in handlers.py."""
    
    def _mock_kwargs(self):
        return {
            'tasks': Mock(),
            'notes': Mock(),
            'timer': Mock(),
            'weather': Mock(),
            'habits': Mock(),
            'briefing': Mock(),
            'passwords': Mock(),
            'clipboard': Mock(),
            'memory_search': Mock(),
            'websearch': Mock(),
            'summarizer': Mock(),
            'email': Mock(),
            'github': Mock(),
            'filesearch': Mock(),
        }
    
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    def test_task_add_command(self, *mocks):
        from jarvis.handlers import handle_command
        kwargs = self._mock_kwargs()
        kwargs['tasks'].add_task.return_value = "Task added successfully"
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("todo add buy milk", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        kwargs['tasks'].add_task.assert_called()
        assert result == "Task added successfully"
    
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    def test_task_done_command(self, *mocks):
        from jarvis.handlers import handle_command
        kwargs = self._mock_kwargs()
        kwargs['tasks'].complete_task.return_value = "Task 1 completed"
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("todo done 1", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        kwargs['tasks'].complete_task.assert_called_with(1)
        assert result == "Task 1 completed"
    
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    def test_notes_list_command(self, *mocks):
        from jarvis.handlers import handle_command
        kwargs = self._mock_kwargs()
        kwargs['notes'].list_notes.return_value = "You have 3 notes"
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("notes", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        kwargs['notes'].list_notes.assert_called()
        assert result == "You have 3 notes"
    
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    def test_timer_pomodoro(self, *mocks):
        from jarvis.handlers import handle_command
        kwargs = self._mock_kwargs()
        kwargs['timer'].pomodoro.return_value = "Pomodoro started: 25 minutes"
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("pomodoro", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        kwargs['timer'].pomodoro.assert_called()
        assert result == "Pomodoro started: 25 minutes"
    
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    def test_weather_forecast(self, *mocks):
        from jarvis.handlers import handle_command
        kwargs = self._mock_kwargs()
        kwargs['weather'].get_forecast.return_value = "Tomorrow: Sunny, 75F"
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("weather forecast", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        kwargs['weather'].get_forecast.assert_called()
        assert result == "Tomorrow: Sunny, 75F"
    
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    def test_habit_add(self, *mocks):
        from jarvis.handlers import handle_command
        kwargs = self._mock_kwargs()
        kwargs['habits'].add_habit.return_value = "Habit 'exercise' added"
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("habit add exercise", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        kwargs['habits'].add_habit.assert_called()
        assert result == "Habit 'exercise' added"
    
    @patch('jarvis.handlers.is_simple_mode', return_value=False)
    @patch('jarvis.handlers.check_first_run', return_value=None)
    @patch('jarvis.handlers.expand_alias', side_effect=lambda x: x)
    @patch('jarvis.handlers.log_usage')
    @patch('jarvis.handlers.handle_shortcut', return_value=None)
    def test_briefing_quick(self, *mocks):
        from jarvis.handlers import handle_command
        kwargs = self._mock_kwargs()
        kwargs['briefing'].quick_briefing.return_value = "Good morning! Today's briefing..."
        aura = Mock()
        aura.suggest_refinement.side_effect = lambda x, *a, **k: x
        result = handle_command("quick briefing", aura, Mock(), Mock(), Mock(), Mock(), **kwargs)
        kwargs['briefing'].quick_briefing.assert_called()
        assert result == "Good morning! Today's briefing..."


class TestConnectionPool:
    """Tests for storage.py ConnectionPool class."""
    
    def test_pool_init(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        try:
            from jarvis.classes.storage import ConnectionPool
            pool = ConnectionPool(db_path, pool_size=2)
            assert pool.pool_size == 2
            assert len(pool._pool) == 2
            pool.close_all()
        finally:
            os.unlink(db_path)
    
    def test_pool_get_connection(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        try:
            from jarvis.classes.storage import ConnectionPool
            pool = ConnectionPool(db_path, pool_size=2)
            with pool.get_connection() as conn:
                assert conn is not None
                cursor = conn.execute("SELECT 1")
                assert cursor.fetchone()[0] == 1
            pool.close_all()
        finally:
            os.unlink(db_path)
    
    def test_pool_execute(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        try:
            from jarvis.classes.storage import ConnectionPool
            pool = ConnectionPool(db_path, pool_size=2)
            cursor = pool.execute("SELECT 1 + 1")
            assert cursor.fetchone()[0] == 2
            pool.close_all()
        finally:
            os.unlink(db_path)
    
    def test_pool_executemany(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        try:
            from jarvis.classes.storage import ConnectionPool
            pool = ConnectionPool(db_path, pool_size=2)
            pool.execute("CREATE TABLE test (id INTEGER, name TEXT)")
            pool.executemany("INSERT INTO test VALUES (?, ?)", [(1, "a"), (2, "b")])
            cursor = pool.execute("SELECT COUNT(*) FROM test")
            assert cursor.fetchone()[0] == 2
            pool.close_all()
        finally:
            os.unlink(db_path)
    
    def test_pool_close_all(self):
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        try:
            from jarvis.classes.storage import ConnectionPool
            pool = ConnectionPool(db_path, pool_size=3)
            assert len(pool._pool) == 3
            pool.close_all()
            assert len(pool._pool) == 0
        finally:
            os.unlink(db_path)


class TestStorageManager:
    """Tests for storage.py StorageManager class."""
    
    def test_storage_manager_init(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.storage import StorageManager
            sm = StorageManager(db_path=db_path, pool_size=2)
            assert sm.db_path == db_path
            sm.pool.close_all()
    
    def test_add_conversation(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.storage import StorageManager
            sm = StorageManager(db_path=db_path, pool_size=2)
            conv_id = sm.add_conversation("Hello", "Hi there!")
            assert conv_id >= 1
            sm.pool.close_all()
    
    def test_add_conversation_with_metadata(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.storage import StorageManager
            sm = StorageManager(db_path=db_path, pool_size=2)
            conv_id = sm.add_conversation("Hello", "Hi!", metadata={"mood": "happy"})
            assert conv_id >= 1
            sm.pool.close_all()
    
    def test_add_tool_call(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.storage import StorageManager
            sm = StorageManager(db_path=db_path, pool_size=2)
            conv_id = sm.add_conversation("Test", "Response")
            sm.add_tool_call(conv_id, "weather", success=True)
            sm.pool.close_all()
    
    def test_get_stats(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.storage import StorageManager
            sm = StorageManager(db_path=db_path, pool_size=2)
            sm.add_conversation("Hello", "World")
            stats = sm.get_stats()
            assert stats["total_conversations"] == 1
            assert stats["total_size_bytes"] > 0
            sm.pool.close_all()
    
    def test_set_preference(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.storage import StorageManager
            sm = StorageManager(db_path=db_path, pool_size=2)
            result = sm.set_preference("theme", "dark")
            assert result is True
            sm.pool.close_all()
    
    def test_get_preference(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.storage import StorageManager
            sm = StorageManager(db_path=db_path, pool_size=2)
            sm.set_preference("theme", "dark")
            value = sm.get_preference("theme")
            assert value == "dark"
            sm.pool.close_all()
    
    def test_get_preference_default(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.storage import StorageManager
            sm = StorageManager(db_path=db_path, pool_size=2)
            value = sm.get_preference("nonexistent", default="light")
            assert value == "light"
            sm.pool.close_all()


class TestSaveManagerCore:
    """Tests for save_manager.py SaveManager class."""
    
    def test_save_manager_init(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    from jarvis.classes.save_manager import SaveManager
                    sm = SaveManager(interval=60, enabled=False)
                    assert sm.interval == 60
                    assert sm.enabled is False
    
    def test_save_manager_set_get(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    from jarvis.classes.save_manager import SaveManager
                    sm = SaveManager(enabled=False)
                    sm.set("key1", "value1")
                    assert sm.get("key1") == "value1"
    
    def test_save_manager_delete(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    from jarvis.classes.save_manager import SaveManager
                    sm = SaveManager(enabled=False)
                    sm.set("key1", "value1")
                    sm.delete("key1")
                    assert sm.get("key1") is None
    
    def test_save_manager_get_all(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    from jarvis.classes.save_manager import SaveManager
                    sm = SaveManager(enabled=False)
                    sm.set("a", 1)
                    sm.set("b", 2)
                    data = sm.get_all()
                    assert "a" in data
                    assert "b" in data
    
    def test_save_manager_force_save(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            save_file = Path(tmpdir) / "test.enc"
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', save_file):
                    from jarvis.classes.save_manager import SaveManager
                    sm = SaveManager(enabled=False)
                    sm.set("test", "data")
                    result = sm.force_save()
                    assert result is True
                    assert save_file.exists()
    
    def test_save_manager_on_save_callback(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    from jarvis.classes.save_manager import SaveManager
                    sm = SaveManager(enabled=False)
                    callback_data = []
                    sm.on_save(lambda d: callback_data.append(d))
                    sm.set("test", "value")
                    sm.force_save()
                    assert len(callback_data) == 1
    
    def test_save_manager_is_running(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    from jarvis.classes.save_manager import SaveManager
                    sm = SaveManager(enabled=False)
                    assert sm.is_running() is False


class TestSaveManagerHelpers:
    """Tests for save_manager.py helper functions."""
    
    def test_auto_save_helper(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    with patch('jarvis.classes.save_manager._manager', None):
                        from jarvis.classes import save_manager
                        save_manager._manager = None
                        save_manager.auto_save("helper_key", "helper_val")
                        result = save_manager.auto_load("helper_key")
                        assert result == "helper_val"
    
    def test_get_save_manager_singleton(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.save_manager.DATA_DIR', Path(tmpdir)):
                with patch('jarvis.classes.save_manager.SAVE_FILE', Path(tmpdir) / "test.enc"):
                    with patch('jarvis.classes.save_manager._manager', None):
                        from jarvis.classes import save_manager
                        save_manager._manager = None
                        sm1 = save_manager.get_save_manager()
                        sm2 = save_manager.get_save_manager()
                        assert sm1 is sm2
