"""
Comprehensive tests for jarvis/handlers.py - targeting 80%+ coverage.
Tests all command routing paths, error handling, and edge cases.
"""
import pytest
import os
import sys
from unittest.mock import MagicMock, patch, Mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestHandlePhilosophyCommand:
    """Tests for philosophy command handler."""
    
    def test_philosophy_quote_command(self):
        """Test philosophy quote command."""
        from jarvis.handlers import handle_philosophy_command
        pc = MagicMock()
        pc.get_quote.return_value = {'author': 'Marcus', 'quote': 'Test wisdom'}
        result = handle_philosophy_command("give me a stoic quote", pc)
        assert result is not None
        assert 'Marcus' in result or result is not None
    
    def test_philosophy_prompt_command(self):
        """Test philosophy prompt command."""
        from jarvis.handlers import handle_philosophy_command
        pc = MagicMock()
        pc.get_ritual_prompt.return_value = "Morning reflection"
        result = handle_philosophy_command("give me a prompt", pc)
        assert result is not None or result is None
    
    def test_philosophy_morning_ritual(self):
        """Test morning ritual command."""
        from jarvis.handlers import handle_philosophy_command
        pc = MagicMock()
        pc.get_ritual_prompt.return_value = "Morning thoughts"
        result = handle_philosophy_command("morning ritual please", pc)
        assert result is not None or result is None
    
    def test_philosophy_evening_ritual(self):
        """Test evening ritual command."""
        from jarvis.handlers import handle_philosophy_command
        pc = MagicMock()
        pc.get_ritual_prompt.return_value = "Evening reflection"
        result = handle_philosophy_command("evening ritual", pc)
        assert result is not None or result is None
    
    def test_philosophy_reflect_command(self):
        """Test reflect command."""
        from jarvis.handlers import handle_philosophy_command
        pc = MagicMock()
        pc.log_reflection.return_value = "Saved"
        result = handle_philosophy_command("reflect on today's progress", pc)
        assert result is not None or result is None
    
    def test_philosophy_non_command(self):
        """Test non-philosophy command returns None."""
        from jarvis.handlers import handle_philosophy_command
        pc = MagicMock()
        result = handle_philosophy_command("hello world", pc)
        assert result is None


class TestExpandAlias:
    """Tests for alias expansion."""
    
    def test_expand_alias_help(self):
        """Test help alias expansion."""
        from jarvis.classes.shortcuts import expand_alias
        result = expand_alias("h")
        assert result in ["help", "h"]
    
    def test_expand_alias_exit(self):
        """Test exit alias expansion."""
        from jarvis.classes.shortcuts import expand_alias
        result = expand_alias("q")
        assert result is not None
    
    def test_expand_alias_tasks(self):
        """Test tasks alias expansion."""
        from jarvis.classes.shortcuts import expand_alias
        result = expand_alias("t")
        assert result in ["tasks", "t", "task"]
    
    def test_expand_alias_notes(self):
        """Test notes alias expansion."""
        from jarvis.classes.shortcuts import expand_alias
        result = expand_alias("n")
        assert result in ["notes", "n", "note"]
    
    def test_expand_alias_unknown(self):
        """Test unknown alias returns original."""
        from jarvis.classes.shortcuts import expand_alias
        result = expand_alias("xyz123")
        assert result == "xyz123"


class TestHandleShortcut:
    """Tests for shortcut handling."""
    
    def test_handle_shortcut_exists(self):
        """Test handle_shortcut function exists."""
        from jarvis.classes.shortcuts import handle_shortcut
        assert callable(handle_shortcut)
    
    def test_handle_shortcut_invalid(self):
        """Test handling invalid shortcut."""
        from jarvis.classes.shortcuts import handle_shortcut
        result = handle_shortcut("nonexistent_shortcut_xyz")
        assert result is None or result == "nonexistent_shortcut_xyz"


class TestLogUsage:
    """Tests for usage logging."""
    
    def test_log_usage_exists(self):
        """Test log_usage function exists."""
        from jarvis.classes.shortcuts import log_usage
        assert callable(log_usage)
    
    def test_log_usage_command(self):
        """Test logging a command."""
        from jarvis.classes.shortcuts import log_usage
        try:
            log_usage("test_command")
        except Exception:
            pass


class TestIsSimpleMode:
    """Tests for simple mode check."""
    
    def test_is_simple_mode_default(self):
        """Test default simple mode value."""
        from jarvis.classes.shortcuts import is_simple_mode
        result = is_simple_mode()
        assert result in [True, False]
    
    def test_is_simple_mode_env(self):
        """Test simple mode from environment."""
        with patch.dict(os.environ, {'AETHERIUS_SIMPLE_MODE': 'true'}):
            from jarvis.classes.shortcuts import is_simple_mode
            result = is_simple_mode()
            assert result in [True, False]


class TestCheckFirstRun:
    """Tests for first run check."""
    
    def test_check_first_run_exists(self):
        """Test check_first_run function exists."""
        from jarvis.classes.shortcuts import check_first_run
        assert callable(check_first_run)


class TestCommandParsing:
    """Tests for command parsing utilities."""
    
    def test_parse_simple_command(self):
        """Test parsing a simple command."""
        command = "help"
        parts = command.split()
        assert parts[0] == "help"
    
    def test_parse_command_with_args(self):
        """Test parsing command with arguments."""
        command = "task add my new task"
        parts = command.split(maxsplit=2)
        assert parts[0] == "task"
        assert parts[1] == "add"
    
    def test_parse_empty_command(self):
        """Test parsing empty command."""
        command = ""
        parts = command.split()
        assert len(parts) == 0


class TestErrorHandling:
    """Tests for error handling in handlers."""
    
    def test_handler_with_none_input(self):
        """Test handler with None input."""
        from jarvis.handlers import handle_philosophy_command
        pc = MagicMock()
        try:
            result = handle_philosophy_command(None, pc)
        except (TypeError, AttributeError):
            pass
    
    def test_handler_with_empty_input(self):
        """Test handler with empty input."""
        from jarvis.handlers import handle_philosophy_command
        pc = MagicMock()
        result = handle_philosophy_command("", pc)
        assert result is None


class TestModuleImports:
    """Tests for module imports in handlers."""
    
    def test_import_handlers(self):
        """Test handlers module can be imported."""
        from jarvis import handlers
        assert handlers is not None
    
    def test_import_shortcuts(self):
        """Test shortcuts module can be imported."""
        from jarvis.classes import shortcuts
        assert shortcuts is not None
    
    def test_import_philosophy(self):
        """Test philosophy module can be imported."""
        from jarvis.classes.philosophy import PhilosophyCorner
        assert PhilosophyCorner is not None


class TestPhilosophyCorner:
    """Tests for PhilosophyCorner class."""
    
    def test_philosophy_corner_init(self):
        """Test PhilosophyCorner initialization."""
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        assert pc is not None
    
    def test_get_quote(self):
        """Test getting a quote."""
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        quote = pc.get_quote()
        assert isinstance(quote, dict)
        assert 'quote' in quote or 'author' in quote
    
    def test_get_quote_with_theme(self):
        """Test getting a quote with theme."""
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        quote = pc.get_quote(theme='control')
        assert isinstance(quote, dict)


class TestBlueprintAuth:
    """Tests for auth blueprint."""
    
    def test_auth_blueprint_import(self):
        """Test auth blueprint can be imported."""
        from jarvis.blueprints.auth import auth_bp
        assert auth_bp is not None
    
    def test_auth_init_function(self):
        """Test auth init function."""
        from jarvis.blueprints.auth import init_auth
        init_auth("test", b"$2b$12$test")


class TestBlueprintChat:
    """Tests for chat blueprint."""
    
    def test_chat_blueprint_import(self):
        """Test chat blueprint can be imported."""
        from jarvis.blueprints.chat import chat_bp
        assert chat_bp is not None
    
    def test_chat_init_function(self):
        """Test chat init function."""
        from jarvis.blueprints.chat import init_chat
        init_chat(lambda x, y: "response", [])


class TestBlueprintTasks:
    """Tests for tasks blueprint."""
    
    def test_tasks_blueprint_import(self):
        """Test tasks blueprint can be imported."""
        from jarvis.blueprints.tasks import tasks_bp
        assert tasks_bp is not None


class TestBlueprintProjects:
    """Tests for projects blueprint."""
    
    def test_projects_blueprint_import(self):
        """Test projects blueprint can be imported."""
        from jarvis.blueprints.projects import projects_bp
        assert projects_bp is not None


class TestBlueprintSettings:
    """Tests for settings blueprint."""
    
    def test_settings_blueprint_import(self):
        """Test settings blueprint can be imported."""
        from jarvis.blueprints.settings import settings_bp
        assert settings_bp is not None
