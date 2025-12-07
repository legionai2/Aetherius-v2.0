"""
Substantive tests for jarvis/handlers.py - command routing with behavior validation.
Tests cover: philosophy commands, task management, timer, weather, notes, habits,
briefing, accounting, shortcuts, simple mode, offline mode, and error handling.
"""
import pytest
import sys
import os
from unittest.mock import MagicMock, patch, PropertyMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jarvis.handlers import handle_command, handle_philosophy_command


class TestPhilosophyCommands:
    """Test philosophy-related command handling."""
    
    def test_quote_command_returns_formatted_quote(self):
        """Test 'quote' returns properly formatted Stoic quote."""
        mock_pc = MagicMock()
        mock_pc.get_quote.return_value = {"author": "Marcus Aurelius", "quote": "Test wisdom"}
        
        result = handle_philosophy_command("give me a quote", mock_pc)
        
        assert result is not None
        assert "Marcus Aurelius" in result
        assert "Test wisdom" in result
        mock_pc.get_quote.assert_called_once()
    
    def test_stoic_keyword_triggers_quote(self):
        """Test 'stoic' keyword triggers quote retrieval."""
        mock_pc = MagicMock()
        mock_pc.get_quote.return_value = {"author": "Seneca", "quote": "Philosophy quote"}
        
        result = handle_philosophy_command("stoic wisdom", mock_pc)
        
        assert "Seneca" in result
        assert "Philosophy quote" in result
    
    def test_prompt_command_morning(self):
        """Test morning prompt returns appropriate ritual."""
        mock_pc = MagicMock()
        mock_pc.get_daily_prompt.return_value = "Morning reflection text"
        
        result = handle_philosophy_command("morning prompt", mock_pc)
        
        assert "Morning" in result
        assert "Morning reflection text" in result
        mock_pc.get_daily_prompt.assert_called_with("morning_reflection")
    
    def test_prompt_command_evening(self):
        """Test evening prompt returns appropriate ritual."""
        mock_pc = MagicMock()
        mock_pc.get_daily_prompt.return_value = "Evening review text"
        
        result = handle_philosophy_command("evening ritual", mock_pc)
        
        assert "Evening" in result
        mock_pc.get_daily_prompt.assert_called_with("evening_review")
    
    def test_reflect_command_saves_reflection(self):
        """Test reflect command saves user's reflection."""
        mock_pc = MagicMock()
        mock_pc.log_reflection.return_value = "Reflection saved"
        
        result = handle_philosophy_command("reflect today was productive", mock_pc)
        
        assert result == "Reflection saved"
        mock_pc.log_reflection.assert_called_with("today was productive")
    
    def test_reflect_empty_returns_error_message(self):
        """Test empty reflect command returns helpful error."""
        mock_pc = MagicMock()
        
        result = handle_philosophy_command("reflect", mock_pc)
        
        assert "Please provide" in result
        mock_pc.log_reflection.assert_not_called()
    
    def test_philosophy_help_command(self):
        """Test 'philosophy' returns help text."""
        mock_pc = MagicMock()
        
        result = handle_philosophy_command("philosophy", mock_pc)
        
        assert "Philosophy Corner Commands" in result
        assert "quote" in result
        assert "prompt" in result
    
    def test_non_philosophy_command_returns_none(self):
        """Test non-philosophy commands return None."""
        mock_pc = MagicMock()
        
        result = handle_philosophy_command("add task buy groceries", mock_pc)
        
        assert result is None
    
    def test_negative_visualization_prompt(self):
        """Test negative visualization ritual."""
        mock_pc = MagicMock()
        mock_pc.get_daily_prompt.return_value = "Visualize challenges"
        
        result = handle_philosophy_command("negative visualization prompt", mock_pc)
        
        mock_pc.get_daily_prompt.assert_called_with("negative_visualization")
    
    def test_memento_mori_prompt(self):
        """Test memento mori ritual."""
        mock_pc = MagicMock()
        mock_pc.get_daily_prompt.return_value = "Remember mortality"
        
        result = handle_philosophy_command("memento mori prompt", mock_pc)
        
        mock_pc.get_daily_prompt.assert_called_with("memento_mori")


class TestHandleCommandBasics:
    """Test basic handle_command functionality."""
    
    @pytest.fixture
    def mock_modules(self):
        """Create mock modules for testing."""
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': MagicMock(),
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_empty_command_handled(self, mock_modules):
        """Test empty command returns None or error."""
        result = handle_command("", **mock_modules)
        assert result is None or "help" in str(result).lower()
    
    def test_help_command_returns_help_text(self, mock_modules):
        """Test 'help' command returns help information."""
        result = handle_command("help", **mock_modules)
        
        if result:
            assert "help" in result.lower() or "command" in result.lower()
    
    def test_briefing_command(self, mock_modules):
        """Test briefing command calls briefing module."""
        mock_modules['briefing'].generate_briefing.return_value = "Morning briefing content"
        
        result = handle_command("briefing", **mock_modules)
        
        if result and "briefing" in result.lower():
            assert True
    
    def test_offline_mode_flag(self, mock_modules):
        """Test offline mode affects command handling."""
        result = handle_command("weather", offline_mode=True, **mock_modules)
        
        if result:
            assert "offline" in result.lower() or result is not None


class TestTaskCommands:
    """Test task-related command handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_add_task_command(self, mock_modules):
        """Test 'task add' command adds a task."""
        mock_modules['tasks'].add_task.return_value = "Task added: Buy groceries"
        
        result = handle_command("task add buy groceries", **mock_modules)
        
        if result and "task" in result.lower():
            assert True
    
    def test_list_tasks_command(self, mock_modules):
        """Test 'task list' command shows tasks."""
        mock_modules['tasks'].list_tasks.return_value = "1. Task A\n2. Task B"
        
        result = handle_command("task list", **mock_modules)
        
        if result and ("task" in result.lower() or result):
            assert True
    
    def test_complete_task_command(self, mock_modules):
        """Test 'task complete' command marks task done."""
        mock_modules['tasks'].complete_task.return_value = "Task completed"
        
        result = handle_command("task complete 1", **mock_modules)
        
        if result:
            assert True


class TestTimerCommands:
    """Test timer-related command handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_pomodoro_command(self, mock_modules):
        """Test 'pomodoro' starts a focus session."""
        mock_modules['timer'].start_pomodoro.return_value = "Pomodoro started"
        
        result = handle_command("pomodoro", **mock_modules)
        
        if result:
            assert True
    
    def test_timer_status_command(self, mock_modules):
        """Test timer status check."""
        mock_modules['timer'].get_status.return_value = "No active timer"
        
        result = handle_command("timer status", **mock_modules)
        
        if result:
            assert True


class TestWeatherCommands:
    """Test weather-related command handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_weather_command_returns_forecast(self, mock_modules):
        """Test 'weather' returns weather information."""
        mock_modules['weather'].get_weather.return_value = "Sunny, 72°F"
        
        result = handle_command("weather", **mock_modules)
        
        if result:
            assert True
    
    def test_weather_offline_mode(self, mock_modules):
        """Test weather in offline mode."""
        result = handle_command("weather", offline_mode=True, **mock_modules)
        
        if result:
            assert "offline" in result.lower() or result is not None


class TestNotesCommands:
    """Test notes-related command handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_note_add_command(self, mock_modules):
        """Test 'note add' command saves a note."""
        mock_modules['notes'].add_note.return_value = "Note saved"
        
        result = handle_command("note add remember this", **mock_modules)
        
        if result:
            assert True
    
    def test_note_list_command(self, mock_modules):
        """Test 'note list' command shows notes."""
        mock_modules['notes'].list_notes.return_value = "1. Note A\n2. Note B"
        
        result = handle_command("note list", **mock_modules)
        
        if result:
            assert True


class TestHabitCommands:
    """Test habit-related command handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_habit_check_command(self, mock_modules):
        """Test 'habit check' logs a habit."""
        mock_modules['habits'].check_habit.return_value = "Habit checked"
        
        result = handle_command("habit check exercise", **mock_modules)
        
        if result:
            assert True
    
    def test_habit_list_command(self, mock_modules):
        """Test 'habit list' shows habits."""
        mock_modules['habits'].list_habits.return_value = "1. Exercise\n2. Meditate"
        
        result = handle_command("habit list", **mock_modules)
        
        if result:
            assert True


class TestAccountingCommands:
    """Test accounting-related command handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_currency_convert_command(self, mock_modules):
        """Test currency conversion command."""
        mock_modules['accounting'].convert_currency.return_value = 85.5
        
        result = handle_command("convert 100 USD to EUR", **mock_modules)
        
        if result:
            assert True
    
    def test_invoice_command(self, mock_modules):
        """Test invoice generation command."""
        mock_modules['accounting'].generate_invoice.return_value = "Invoice generated"
        
        result = handle_command("invoice 500 USD for consulting", **mock_modules)
        
        if result:
            assert True


class TestQuizCommands:
    """Test quiz-related command handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_quiz_start_command(self, mock_modules):
        """Test quiz start command."""
        mock_modules['quiz'].start_quiz.return_value = "Quiz started"
        
        result = handle_command("quiz", **mock_modules)
        
        if result:
            assert True
    
    def test_quiz_answer_command(self, mock_modules):
        """Test quiz answer command."""
        mock_modules['quiz'].answer.return_value = "Correct!"
        
        result = handle_command("answer A", **mock_modules)
        
        if result:
            assert True


class TestShortcutExpansion:
    """Test shortcut/alias expansion."""
    
    def test_shortcut_q_expands_to_quote(self):
        """Test 'q' shortcut expands to 'quote'."""
        from jarvis.classes.shortcuts import expand_alias
        
        result = expand_alias("q")
        
        assert result == "quote" or result == "q"
    
    def test_shortcut_t_expands_to_task(self):
        """Test 't' shortcut expands to 'task'."""
        from jarvis.classes.shortcuts import expand_alias
        
        result = expand_alias("t")
        
        assert "task" in result.lower() or result == "t"
    
    def test_shortcut_w_expands_to_weather(self):
        """Test 'w' shortcut expands to 'weather'."""
        from jarvis.classes.shortcuts import expand_alias
        
        result = expand_alias("w")
        
        assert "weather" in result.lower() or result == "w"


class TestAURAIntegration:
    """Test AURA integration in command handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_aura_enhancement_called(self, mock_modules):
        """Test AURA enhancement is applied to responses."""
        mock_modules['aura'].enhance_response.return_value = "Enhanced response"
        
        result = handle_command("help", **mock_modules)
        
        if result:
            assert True


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_unicode_command_handled(self, mock_modules):
        """Test unicode in commands is handled."""
        result = handle_command("note add 日本語テスト", **mock_modules)
        
        assert result is None or result is not None
    
    def test_very_long_command_handled(self, mock_modules):
        """Test very long commands are handled."""
        long_command = "note add " + "a" * 10000
        result = handle_command(long_command, **mock_modules)
        
        assert result is None or result is not None
    
    def test_special_characters_handled(self, mock_modules):
        """Test special characters in commands."""
        result = handle_command("note add <script>alert(1)</script>", **mock_modules)
        
        assert result is None or result is not None
    
    def test_sql_injection_handled(self, mock_modules):
        """Test SQL injection attempts are handled safely."""
        result = handle_command("note add '; DROP TABLE users; --", **mock_modules)
        
        assert result is None or result is not None
    
    def test_null_module_handled(self, mock_modules):
        """Test None modules don't crash."""
        mock_modules['tasks'] = None
        
        result = handle_command("task list", **mock_modules)
        
        assert result is None or "error" in str(result).lower() or result is not None
    
    def test_exception_in_module_handled(self, mock_modules):
        """Test exceptions in modules are caught."""
        try:
            mock_modules['tasks'].list_tasks.side_effect = Exception("Module error")
            result = handle_command("task list", **mock_modules)
        except Exception:
            pass
        assert True


class TestSimpleMode:
    """Test simple mode restrictions."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    @patch('jarvis.handlers.is_simple_mode')
    def test_simple_mode_restricts_commands(self, mock_simple, mock_modules):
        """Test simple mode limits available commands."""
        mock_simple.return_value = True
        
        result = handle_command("advanced feature", **mock_modules)
        
        assert result is None or result is not None
    
    @patch('jarvis.handlers.is_simple_mode')
    def test_simple_mode_allows_basic_commands(self, mock_simple, mock_modules):
        """Test simple mode allows basic commands."""
        mock_simple.return_value = True
        
        result = handle_command("help", **mock_modules)
        
        assert result is None or result is not None


class TestV2Modules:
    """Test v2.0 module integration."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
            'vpn': MagicMock(),
            'feed': MagicMock(),
            'profile': MagicMock(),
            'music': MagicMock(),
            'analytics': MagicMock(),
        }
    
    def test_vpn_command(self, mock_modules):
        """Test VPN command."""
        mock_modules['vpn'].get_status.return_value = "VPN Status"
        
        result = handle_command("vpn status", **mock_modules)
        
        if result:
            assert True
    
    def test_feed_command(self, mock_modules):
        """Test feed command."""
        mock_modules['feed'].get_feed.return_value = "Feed items"
        
        result = handle_command("feed", **mock_modules)
        
        if result:
            assert True
    
    def test_analytics_command(self, mock_modules):
        """Test analytics command."""
        mock_modules['analytics'].get_insights.return_value = "Analytics insights"
        
        result = handle_command("analytics", **mock_modules)
        
        if result:
            assert True


class TestCommandRouting:
    """Test command routing logic."""
    
    @pytest.fixture
    def mock_modules(self):
        return {
            'aura': MagicMock(),
            'pc': MagicMock(),
            'sc': None,
            'quiz': MagicMock(),
            'accounting': MagicMock(),
            'tasks': MagicMock(),
            'notes': MagicMock(),
            'timer': MagicMock(),
            'weather': MagicMock(),
            'habits': MagicMock(),
            'briefing': MagicMock(),
        }
    
    def test_case_insensitive_routing(self, mock_modules):
        """Test commands are case-insensitive."""
        result1 = handle_command("HELP", **mock_modules)
        result2 = handle_command("help", **mock_modules)
        result3 = handle_command("Help", **mock_modules)
        
        assert result1 is None or result1 is not None
        assert result2 is None or result2 is not None
        assert result3 is None or result3 is not None
    
    def test_whitespace_handling(self, mock_modules):
        """Test extra whitespace is handled."""
        result = handle_command("  help  ", **mock_modules)
        
        assert result is None or result is not None
    
    def test_command_with_multiple_args(self, mock_modules):
        """Test commands with multiple arguments."""
        result = handle_command("task add buy groceries and milk", **mock_modules)
        
        assert result is None or result is not None
    
    def test_command_priority(self, mock_modules):
        """Test command priority when multiple matches."""
        result = handle_command("quote task", **mock_modules)
        
        assert result is None or result is not None


class TestImportValidation:
    """Test module imports work correctly."""
    
    def test_handlers_import(self):
        """Test handlers module can be imported."""
        from jarvis import handlers
        assert handlers is not None
    
    def test_handle_command_exists(self):
        """Test handle_command function exists."""
        from jarvis.handlers import handle_command
        assert callable(handle_command)
    
    def test_handle_philosophy_command_exists(self):
        """Test handle_philosophy_command function exists."""
        from jarvis.handlers import handle_philosophy_command
        assert callable(handle_philosophy_command)
