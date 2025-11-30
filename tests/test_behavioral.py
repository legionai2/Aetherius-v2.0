"""
Behavioral Tests - High-signal tests targeting decision branches.
Focus: handlers.py routing, shell_handler.py security, storage.py CRUD, vision.py fallbacks.
"""

import os
import sys
import tempfile
import pytest
from unittest.mock import Mock, patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestHandlersRouting:
    """Test command routing decision branches in handlers.py."""
    
    @pytest.fixture(autouse=True)
    def disable_shortcuts(self):
        """Disable shortcut interception for handler routing tests."""
        with patch('jarvis.handlers.is_simple_mode', return_value=False), \
             patch('jarvis.handlers.check_first_run', return_value=None), \
             patch('jarvis.handlers.handle_shortcut', return_value=None):
            yield
    
    def test_route_to_task_add(self):
        """Test routing 'task add' executes tasks.add_task."""
        from jarvis.handlers import handle_command
        mock_tasks = Mock()
        mock_tasks.add_task.return_value = "Task added"
        result = handle_command(
            "task add fix the bug", Mock(), Mock(), None, Mock(), Mock(),
            offline_mode=True, tasks=mock_tasks
        )
        mock_tasks.add_task.assert_called_once()
    
    def test_route_to_task_done(self):
        """Test routing 'task done 1' executes tasks.complete_task."""
        from jarvis.handlers import handle_command
        mock_tasks = Mock()
        mock_tasks.complete_task.return_value = "Task completed"
        result = handle_command(
            "task done 1", Mock(), Mock(), None, Mock(), Mock(),
            offline_mode=True, tasks=mock_tasks
        )
        mock_tasks.complete_task.assert_called_with(1)
    
    def test_route_to_task_list(self):
        """Test routing 'tasks' lists all tasks."""
        from jarvis.handlers import handle_command
        mock_tasks = Mock()
        mock_tasks.list_tasks.return_value = "No tasks"
        result = handle_command(
            "tasks", Mock(), Mock(), None, Mock(), Mock(),
            offline_mode=True, tasks=mock_tasks
        )
        mock_tasks.list_tasks.assert_called_once()
    
    def test_route_to_notes_list(self):
        """Test routing 'notes' lists all notes."""
        from jarvis.handlers import handle_command
        mock_notes = Mock()
        mock_notes.list_notes.return_value = "No notes"
        result = handle_command(
            "notes", Mock(), Mock(), None, Mock(), Mock(),
            offline_mode=True, notes=mock_notes
        )
        mock_notes.list_notes.assert_called_once()
    
    def test_route_to_habit_add(self):
        """Test routing 'habit add exercise' calls habits.add_habit."""
        from jarvis.handlers import handle_command
        mock_habits = Mock()
        mock_habits.add_habit.return_value = "Habit added"
        result = handle_command(
            "habit add exercise", Mock(), Mock(), None, Mock(), Mock(),
            offline_mode=True, habits=mock_habits
        )
        mock_habits.add_habit.assert_called_with("exercise")
    
    def test_route_to_habit_check(self):
        """Test routing 'habit check exercise' calls habits.check_habit."""
        from jarvis.handlers import handle_command
        mock_habits = Mock()
        mock_habits.check_habit.return_value = "Habit checked"
        result = handle_command(
            "habit check exercise", Mock(), Mock(), None, Mock(), Mock(),
            offline_mode=True, habits=mock_habits
        )
        mock_habits.check_habit.assert_called_with("exercise")
    
    def test_route_to_timer_pomodoro(self):
        """Test routing 'pomodoro' starts pomodoro timer."""
        from jarvis.handlers import handle_command
        mock_timer = Mock()
        mock_timer.pomodoro.return_value = "Pomodoro started"
        result = handle_command(
            "pomodoro", Mock(), Mock(), None, Mock(), Mock(),
            offline_mode=True, timer=mock_timer
        )
        mock_timer.pomodoro.assert_called_once()
    
    def test_route_to_timer_minutes(self):
        """Test routing 'timer 25' starts 25-minute timer."""
        from jarvis.handlers import handle_command
        mock_timer = Mock()
        mock_timer.start_timer.return_value = "Timer set"
        result = handle_command(
            "timer 25", Mock(), Mock(), None, Mock(), Mock(),
            offline_mode=True, timer=mock_timer
        )
        mock_timer.start_timer.assert_called_with(25)
    
    def test_route_to_weather(self):
        """Test routing 'weather' gets current weather."""
        from jarvis.handlers import handle_command
        mock_weather = Mock()
        mock_weather.get_weather.return_value = "Sunny 72F"
        with patch.dict(os.environ, {'AETHERIUS_SIMPLE_MODE': 'false'}):
            result = handle_command(
                "weather", Mock(), Mock(), None, Mock(), Mock(),
                offline_mode=True, weather=mock_weather
            )
        mock_weather.get_weather.assert_called_once()
    
    def test_route_to_weather_forecast(self):
        """Test routing 'weather forecast' gets forecast."""
        from jarvis.handlers import handle_command
        mock_weather = Mock()
        mock_weather.get_forecast.return_value = "3-day forecast"
        with patch.dict(os.environ, {'AETHERIUS_SIMPLE_MODE': 'false'}):
            result = handle_command(
                "weather forecast", Mock(), Mock(), None, Mock(), Mock(),
                offline_mode=True, weather=mock_weather
            )
        mock_weather.get_forecast.assert_called_once()
    
    def test_simple_mode_blocks_advanced(self):
        """Test simple mode blocks advanced commands."""
        from jarvis.handlers import handle_command
        with patch('jarvis.handlers.is_simple_mode', return_value=True), \
             patch('jarvis.handlers.check_first_run', return_value=None), \
             patch('jarvis.handlers.handle_shortcut', return_value=None):
            result = handle_command(
                "github status", Mock(), Mock(), None, Mock(), Mock(),
                offline_mode=True
            )
        assert "Advanced feature" in str(result)
    
    def test_philosophy_quote_routing(self):
        """Test philosophy quote command routes correctly."""
        from jarvis.handlers import handle_philosophy_command
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        result = handle_philosophy_command("give me a stoic quote", pc)
        assert result is not None
        assert "📜" in result
    
    def test_philosophy_ritual_morning(self):
        """Test philosophy morning ritual routing."""
        from jarvis.handlers import handle_philosophy_command
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        result = handle_philosophy_command("morning ritual prompt", pc)
        assert result is not None
        assert "Morning Reflection" in result


class TestShellSecurityChecks:
    """Test shell_handler.py dangerous command detection."""
    
    def test_blocks_sudo(self):
        """Test sudo commands are blocked."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("sudo apt update")
            assert safe == False
            assert "Blocked pattern" in msg
    
    def test_blocks_rm_rf_root(self):
        """Test rm -rf / is blocked."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("rm -rf /")
            assert safe == False
    
    def test_blocks_chmod_777(self):
        """Test chmod 777 is blocked."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("chmod 777 /etc/passwd")
            assert safe == False
    
    def test_blocks_chained_sudo(self):
        """Test chained sudo commands are blocked."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("ls; sudo rm file")
            assert safe == False
    
    def test_blocks_pipe_to_rm(self):
        """Test pipe to rm is blocked."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("find . | rm")
            assert safe == False
    
    def test_blocks_etc_passwd_access(self):
        """Test /etc/passwd access is blocked."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("cat /etc/passwd")
            assert safe == False
    
    def test_blocks_shutdown(self):
        """Test shutdown command is blocked."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("shutdown -h now")
            assert safe == False
    
    def test_allows_safe_ls(self):
        """Test safe ls command is allowed."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("ls -la")
            assert safe == True
            assert "safe" in msg.lower()
    
    def test_allows_safe_git(self):
        """Test safe git command is allowed."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("git status")
            assert safe == True
    
    def test_allows_safe_python(self):
        """Test safe python command is allowed."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("python --version")
            assert safe == True
    
    def test_rejects_unlisted_command(self):
        """Test unlisted commands are rejected."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            safe, msg = shell.is_command_safe("nc -l 4444")
            assert safe == False
            assert "not in whitelist" in msg
    
    def test_requires_confirmation_rm(self):
        """Test rm requires confirmation."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            needs = shell.requires_confirmation("rm file.txt")
            assert needs == True
    
    def test_requires_confirmation_git_push(self):
        """Test git push requires confirmation."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            needs = shell.requires_confirmation("git push origin main")
            assert needs == True
    
    def test_no_confirmation_for_ls(self):
        """Test ls doesn't require confirmation."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            needs = shell.requires_confirmation("ls -la")
            assert needs == False
    
    def test_execute_returns_error_for_blocked(self):
        """Test execute returns error for blocked commands."""
        from jarvis.classes.shell_handler import AetherShell
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            result = shell.execute("sudo rm -rf /")
            assert result['success'] == False
            assert result['error'] is not None


class TestStorageCRUD:
    """Test storage.py full CRUD lifecycle."""
    
    def test_preference_create_read(self):
        """Test setting and getting a preference."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            sm = StorageManager(db_path=db_path)
            success = sm.set_preference("theme", "dark")
            assert success == True
            value = sm.get_preference("theme")
            assert value == "dark"
            sm.pool.close_all()
    
    def test_preference_update(self):
        """Test updating a preference (upsert)."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            sm = StorageManager(db_path=db_path)
            sm.set_preference("theme", "dark")
            sm.set_preference("theme", "light")
            value = sm.get_preference("theme")
            assert value == "light"
            sm.pool.close_all()
    
    def test_preference_default(self):
        """Test preference returns default if not found."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            sm = StorageManager(db_path=db_path)
            value = sm.get_preference("nonexistent", "fallback")
            assert value == "fallback"
            sm.pool.close_all()
    
    def test_conversation_add_and_stats(self):
        """Test adding conversation and checking stats."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            sm = StorageManager(db_path=db_path)
            conv_id = sm.add_conversation("Hello", "Hi there!")
            assert conv_id > 0
            stats = sm.get_stats()
            assert stats['total_conversations'] == 1
            sm.pool.close_all()
    
    def test_conversation_with_metadata(self):
        """Test adding conversation with metadata."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            sm = StorageManager(db_path=db_path)
            conv_id = sm.add_conversation(
                "How are you?", 
                "I am well.", 
                metadata={"mood": "friendly"}
            )
            assert conv_id > 0
            sm.pool.close_all()
    
    def test_tool_call_recording(self):
        """Test recording tool calls."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            sm = StorageManager(db_path=db_path)
            conv_id = sm.add_conversation("Run test", "Running...")
            sm.add_tool_call(conv_id, "pytest", success=True)
            sm.add_tool_call(conv_id, "broken", success=False, error_message="Failed")
            stats = sm.get_stats()
            assert stats['total_tool_calls'] == 2
            sm.pool.close_all()
    
    def test_get_all_preferences(self):
        """Test getting all preferences."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            sm = StorageManager(db_path=db_path)
            sm.set_preference("theme", "dark")
            sm.set_preference("language", "en")
            prefs = sm.get_all_preferences()
            assert prefs.get("theme") == "dark"
            assert prefs.get("language") == "en"
            sm.pool.close_all()
    
    def test_connection_pool_exhaustion(self):
        """Test pool creates temp connection when exhausted."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            sm = StorageManager(db_path=db_path, pool_size=1)
            sm.set_preference("k1", "v1")
            sm.set_preference("k2", "v2")
            assert sm.get_preference("k1") == "v1"
            sm.pool.close_all()


class TestVisionFallbacks:
    """Test vision.py timeout/error handling and fallbacks."""
    
    def test_image_not_found(self):
        """Test analyze_image returns error for missing file."""
        from jarvis.classes.vision import VisionSystem
        vision = VisionSystem(ask_grok_func=Mock(), offline_mode=True)
        result = vision.analyze_image("/nonexistent/image.png")
        assert "not found" in result.lower()
    
    def test_extract_text_not_found(self):
        """Test extract_text returns error for missing file."""
        from jarvis.classes.vision import VisionSystem
        vision = VisionSystem(ask_grok_func=Mock(), offline_mode=True)
        result = vision.extract_text("/nonexistent/image.png")
        assert "not found" in result.lower()
    
    def test_consent_toggle(self):
        """Test consent give/revoke flow."""
        from jarvis.classes.vision import VisionSystem
        vision = VisionSystem(ask_grok_func=Mock(), offline_mode=False)
        assert vision.consent_given == False
        result = vision.give_consent()
        assert vision.consent_given == True
        assert "granted" in result.lower()
        result = vision.revoke_consent()
        assert vision.consent_given == False
        assert "revoked" in result.lower()
    
    def test_list_screenshots_empty(self):
        """Test list_screenshots with no files."""
        from jarvis.classes.vision import VisionSystem
        with tempfile.TemporaryDirectory() as tmpdir:
            vision = VisionSystem(ask_grok_func=Mock(), offline_mode=True)
            vision.screenshot_dir = tmpdir
            result = vision.list_screenshots()
            assert "No screenshots" in result
    
    def test_list_screenshots_with_files(self):
        """Test list_screenshots with existing files."""
        from jarvis.classes.vision import VisionSystem
        with tempfile.TemporaryDirectory() as tmpdir:
            open(os.path.join(tmpdir, "test1.png"), "w").close()
            open(os.path.join(tmpdir, "test2.jpg"), "w").close()
            vision = VisionSystem(ask_grok_func=Mock(), offline_mode=True)
            vision.screenshot_dir = tmpdir
            result = vision.list_screenshots()
            assert "test1.png" in result or "test2.jpg" in result
    
    def test_analyze_with_multiprocessing_fallback(self):
        """Test analyze_image falls back when multiprocessing fails."""
        from jarvis.classes.vision import VisionSystem
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.png")
            img = Image.new("RGB", (100, 100), color="white")
            img.save(img_path)
            vision = VisionSystem(ask_grok_func=Mock(), offline_mode=True)
            with patch('jarvis.classes.vision.run_in_process', side_effect=TimeoutError("Timed out")):
                result = vision.analyze_image(img_path, use_multiprocessing=True)
            assert "Analysis" in result or "Dimensions" in result
    
    def test_extract_text_multiprocessing_fallback(self):
        """Test extract_text falls back when multiprocessing fails."""
        from jarvis.classes.vision import VisionSystem
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.png")
            img = Image.new("RGB", (100, 100), color="white")
            img.save(img_path)
            vision = VisionSystem(ask_grok_func=Mock(), offline_mode=True)
            with patch('jarvis.classes.vision.run_in_process', side_effect=Exception("Pool error")):
                result = vision.extract_text(img_path, use_multiprocessing=True)
            assert "text" in result.lower() or "No text" in result
    
    def test_analyze_without_multiprocessing(self):
        """Test analyze_image works without multiprocessing."""
        from jarvis.classes.vision import VisionSystem
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.png")
            img = Image.new("RGB", (100, 100), color="white")
            img.save(img_path)
            vision = VisionSystem(ask_grok_func=Mock(), offline_mode=True)
            result = vision.analyze_image(img_path, use_multiprocessing=False)
            assert "Dimensions: 100x100" in result
    
    def test_offline_mode_no_ai_analysis(self):
        """Test offline mode skips AI analysis."""
        from jarvis.classes.vision import VisionSystem
        from PIL import Image
        mock_grok = Mock()
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, "test.png")
            img = Image.new("RGB", (100, 100), color="white")
            img.save(img_path)
            vision = VisionSystem(ask_grok_func=mock_grok, offline_mode=True)
            vision.consent_given = True
            result = vision.analyze_image(img_path, use_multiprocessing=False)
            mock_grok.assert_not_called()
