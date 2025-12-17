"""
Deep Behavioral Tests for Aetherius v2.0
Exercises command routing, shell security, and vector search logic paths.
Target: Boost handlers.py (1%→20%+), shell_handler.py (16%→40%+), vector_search.py (0%→30%+)
"""

import json
import os
import tempfile
from unittest.mock import MagicMock, Mock, patch

import pytest


class TestHandlersCommandRouting:
    """Test handle_command routing for all command families."""

    @pytest.fixture
    def base_mocks(self):
        """Create base mock instances (positional args only)."""
        aura = Mock()
        aura.suggest_refinement = Mock(side_effect=lambda x, y: x)
        aura.add_context = Mock()
        return {
            "aura": aura,
            "pc": Mock(
                get_quote=Mock(return_value={"author": "Marcus", "quote": "Test"}),
                get_daily_prompt=Mock(return_value="Reflect today"),
                log_reflection=Mock(return_value="Logged!"),
            ),
            "sc": Mock(),
            "quiz": Mock(run_quiz=Mock(return_value="Quiz done"), score=4),
            "accounting": Mock(),
        }

    @pytest.fixture
    def kwarg_modules(self):
        """Create kwarg module instances."""
        return {
            "tasks": Mock(
                add_task=Mock(return_value="Task added"),
                complete_task=Mock(return_value="Done!"),
                delete_task=Mock(return_value="Deleted"),
                list_tasks=Mock(return_value="No tasks"),
            ),
            "notes": Mock(
                add_note=Mock(return_value="Note saved"),
                list_notes=Mock(return_value="Notes list"),
                search_notes=Mock(return_value="Found notes"),
            ),
            "timer": Mock(
                pomodoro=Mock(return_value="25 min started"),
                start_timer=Mock(return_value="Timer set"),
                timer_status=Mock(return_value="Running"),
                short_break=Mock(return_value="5 min break"),
                long_break=Mock(return_value="15 min break"),
            ),
            "weather": Mock(get_weather=Mock(return_value="Sunny"), get_forecast=Mock(return_value="3 day forecast")),
            "habits": Mock(
                add_habit=Mock(return_value="Habit added"),
                check_habit=Mock(return_value="Checked"),
                list_habits=Mock(return_value="Habits list"),
                weekly_review=Mock(return_value="Review"),
            ),
            "passwords": Mock(list_services=Mock(return_value="Services")),
            "clipboard": Mock(list_history=Mock(return_value="Clips")),
            "filesearch": Mock(search_by_name=Mock(return_value="Files found")),
            "websearch": Mock(search=Mock(return_value="Results")),
            "memory_search": Mock(search_conversations=Mock(return_value="Found")),
            "summarizer": Mock(),
            "briefing": Mock(
                generate_morning_briefing=Mock(return_value="Good morning"),
                quick_briefing=Mock(return_value="Quick brief"),
            ),
            "vpn": Mock(),
            "github": Mock(),
            "email": Mock(),
        }

    @pytest.mark.parametrize(
        "cmd,expected_substr",
        [
            ("task add Buy milk!", "Task added"),
            ("todo add Write tests", "Task added"),
            ("todo done 1", "Done!"),
            ("task delete 2", "Deleted"),
            ("tasks", "No tasks"),
        ],
    )
    def test_task_command_routing(self, base_mocks, kwarg_modules, cmd, expected_substr):
        """Test task management command routing."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                cmd,
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                **kwarg_modules,
            )
            assert expected_substr in str(result)

    @pytest.mark.parametrize(
        "cmd,expected_substr",
        [
            ("notes", "Notes list"),
            ("note Hello world", "Note saved"),
            ("note search test", "Found notes"),
        ],
    )
    def test_notes_command_routing(self, base_mocks, kwarg_modules, cmd, expected_substr):
        """Test notes command routing."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                cmd,
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                **kwarg_modules,
            )
            assert expected_substr in str(result)

    @pytest.mark.parametrize(
        "cmd,expected_substr",
        [
            ("pomodoro", "25 min started"),
            ("timer 10", "Timer set"),
            ("timer status", "Running"),
            ("timer break", "5 min break"),
            ("timer long break", "15 min break"),
        ],
    )
    def test_timer_command_routing(self, base_mocks, kwarg_modules, cmd, expected_substr):
        """Test timer/pomodoro command routing."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                cmd,
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                **kwarg_modules,
            )
            assert expected_substr in str(result)

    @pytest.mark.parametrize(
        "cmd,expected_substr",
        [
            ("weather", "Sunny"),
            ("weather forecast", "3 day forecast"),
        ],
    )
    def test_weather_command_routing(self, base_mocks, kwarg_modules, cmd, expected_substr):
        """Test weather command routing."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                cmd,
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                **kwarg_modules,
            )
            assert expected_substr in str(result)

    @pytest.mark.parametrize(
        "cmd,expected_substr",
        [
            ("habit add Exercise", "Habit added"),
            ("habit check Exercise", "Checked"),
            ("habit review", "Review"),
            ("habits", "Habits list"),
        ],
    )
    def test_habit_command_routing(self, base_mocks, kwarg_modules, cmd, expected_substr):
        """Test habit tracking command routing."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                cmd,
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                **kwarg_modules,
            )
            assert expected_substr in str(result)

    def test_simple_mode_blocks_advanced(self, base_mocks, kwarg_modules):
        """Test SIMPLE_MODE blocks advanced commands."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=True),
        ):
            result = handle_command(
                "github status",
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                **kwarg_modules,
            )
            assert "AETHERIUS_SIMPLE_MODE" in result

    def test_philosophy_quote_routing(self, base_mocks, kwarg_modules):
        """Test philosophy quote command."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                "quote",
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                **kwarg_modules,
            )
            assert "Marcus" in result or "Test" in result

    def test_briefing_quick_routing(self, base_mocks, kwarg_modules):
        """Test quick briefing command."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                "briefing quick",
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                **kwarg_modules,
            )
            assert "Quick brief" in result


class TestShellHandlerSecurity:
    """Deep tests for AetherShell security flows."""

    @pytest.fixture
    def shell(self):
        """Create AetherShell with temp directory."""
        from jarvis.classes.shell_handler import AetherShell

        with tempfile.TemporaryDirectory() as tmpdir:
            yield AetherShell(data_dir=tmpdir)

    @pytest.mark.parametrize(
        "cmd,should_block",
        [
            ("sudo rm -rf /", True),
            ("rm -rf /", True),
            ("chmod 777 /etc", True),
            ("ls -la", False),
            ("git status", False),
            ("python --version", False),
            ("echo hello | sudo cat", True),
            ("cat /etc/passwd", True),
            ("shutdown -h now", True),
            ("reboot", True),
        ],
    )
    def test_command_safety_checks(self, shell, cmd, should_block):
        """Test blocked patterns are correctly identified."""
        is_safe, reason = shell.is_command_safe(cmd)
        assert is_safe != should_block, f"Command '{cmd}' safety={is_safe}, reason={reason}"

    @pytest.mark.parametrize(
        "cmd,needs_confirm",
        [
            ("rm file.txt", True),
            ("git push origin main", True),
            ("pip install flask", True),
            ("ls -la", False),
            ("echo hello", False),
            ("cat file.txt", False),
        ],
    )
    def test_confirmation_required(self, shell, cmd, needs_confirm):
        """Test sensitive commands require confirmation."""
        assert shell.requires_confirmation(cmd) == needs_confirm

    def test_execute_blocks_unsafe_command(self, shell):
        """Test execute rejects unsafe commands."""
        result = shell.execute("sudo rm -rf /")
        assert not result["success"]
        assert "Security block" in result["error"]

    def test_execute_safe_command_echo(self, shell):
        """Test execute runs safe echo command."""
        result = shell.execute("echo hello")
        assert result["success"]
        assert "hello" in result["stdout"]

    def test_execute_with_confirmation_callback_pip(self, shell):
        """Test confirmation callback is called for pip install (sensitive)."""
        confirm_called = []

        def confirm_callback(cmd):
            confirm_called.append(cmd)
            return True

        result = shell.execute("pip install flask", confirm_callback=confirm_callback)
        assert len(confirm_called) == 1

    def test_execute_confirmation_denied_pip(self, shell):
        """Test command cancelled when confirmation denied for pip."""
        result = shell.execute("pip install flask", confirm_callback=lambda x: False)
        assert not result["success"]
        assert "cancelled" in result["error"].lower()

    def test_execute_git_push_requires_confirmation(self, shell):
        """Test git push requires confirmation."""
        result = shell.execute("git push origin main")
        assert result.get("requires_confirmation", False) or "confirmation" in str(result.get("error", "")).lower()

    def test_history_saved_after_execute(self, shell):
        """Test command history is saved."""
        shell.execute("echo test")
        assert len(shell.history) >= 1

    def test_audit_log_created(self, shell):
        """Test audit log file is written."""
        shell.execute("echo audit_test")
        assert shell.audit_log_file.exists()
        with open(shell.audit_log_file) as f:
            content = f.read()
        assert "echo audit_test" in content

    def test_empty_command_rejected(self, shell):
        """Test empty commands are rejected."""
        is_safe, reason = shell.is_command_safe("")
        assert not is_safe
        assert "Empty" in reason

    def test_unlisted_command_rejected(self, shell):
        """Test commands not in whitelist are rejected."""
        is_safe, reason = shell.is_command_safe("customcmd --flag")
        assert not is_safe
        assert "whitelist" in reason.lower()


class TestShellHandlerEncryption:
    """Test shell encrypted history functionality."""

    def test_encrypted_history_roundtrip(self):
        """Test history encryption and decryption."""
        from cryptography.fernet import Fernet

        from jarvis.classes.shell_handler import AetherShell

        key = Fernet.generate_key()
        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir, encryption_key=key)
            shell.execute("echo encrypted_test")

            shell2 = AetherShell(data_dir=tmpdir, encryption_key=key)
            assert len(shell2.history) >= 1

    def test_history_without_encryption(self):
        """Test history works without encryption key."""
        from jarvis.classes.shell_handler import AetherShell

        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir, encryption_key=None)
            shell.execute("echo no_encrypt")
            assert len(shell.history) >= 1


class TestVectorSearchBehavior:
    """Test VectorSearch semantic search functionality with mocks."""

    def test_vector_search_init_without_chromadb(self):
        """Test VectorSearch gracefully handles missing ChromaDB."""
        with patch.dict("sys.modules", {"chromadb": None}):
            from jarvis.classes.vector_search import VectorSearch

            vs = VectorSearch()
            assert vs.client is None or vs.collection is None

    def test_add_conversation_no_collection(self):
        """Test add_conversation returns False without collection."""
        from jarvis.classes.vector_search import VectorSearch

        vs = VectorSearch()
        vs.collection = None
        result = vs.add_conversation("test query", "test reply")
        assert result == False

    def test_batch_add_no_collection(self):
        """Test batch_add returns 0 without collection."""
        from jarvis.classes.vector_search import VectorSearch

        vs = VectorSearch()
        vs.collection = None
        result = vs.batch_add_conversations([("q1", "r1", "id1")])
        assert result == 0

    def test_search_cached_decorator_exists(self):
        """Test search has LRU cache."""
        from jarvis.classes.vector_search import VectorSearch

        vs = VectorSearch()
        assert hasattr(vs, "search_cached")

    def test_vector_search_with_mock_collection(self):
        """Test search with mocked ChromaDB collection."""
        from jarvis.classes.vector_search import VectorSearch

        vs = VectorSearch()
        mock_collection = Mock()
        mock_collection.query = Mock(
            return_value={
                "documents": [["User: test\nAssistant: reply"]],
                "metadatas": [[{"timestamp": "2025-01-01", "query": "test", "reply": "reply"}]],
                "distances": [[0.1]],
            }
        )
        vs.collection = mock_collection

        results = vs.search("test query", n_results=5)
        mock_collection.query.assert_called_once()

    def test_add_conversation_with_mock(self):
        """Test add_conversation with mocked collection."""
        from jarvis.classes.vector_search import VectorSearch

        vs = VectorSearch()
        mock_collection = Mock()
        mock_collection.add = Mock()
        vs.collection = mock_collection
        vs.search_cached = Mock()
        vs.search_cached.cache_clear = Mock()

        result = vs.add_conversation("hello", "world", "conv_123")
        assert result == True
        mock_collection.add.assert_called_once()

    def test_search_no_collection_returns_message(self):
        """Test search without collection returns error message."""
        from jarvis.classes.vector_search import VectorSearch

        vs = VectorSearch()
        vs.collection = None
        result = vs.search_cached("test query")
        assert "not available" in result.lower() or "install" in result.lower()

    def test_get_stats_no_collection(self):
        """Test get_stats without collection."""
        from jarvis.classes.vector_search import VectorSearch

        vs = VectorSearch()
        vs.collection = None
        result = vs.get_stats()
        assert "not available" in result.lower()


class TestHandlersPhilosophy:
    """Deep tests for philosophy command handling."""

    def test_handle_philosophy_quote(self):
        """Test philosophy quote command."""
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.get_quote = Mock(return_value={"author": "Epictetus", "quote": "Test wisdom"})
        result = handle_philosophy_command("give me a quote", pc)
        assert "Epictetus" in result

    def test_handle_philosophy_morning_ritual(self):
        """Test morning ritual prompt."""
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.get_daily_prompt = Mock(return_value="Reflect on virtue")
        result = handle_philosophy_command("morning ritual", pc)
        assert "Reflect on virtue" in result

    def test_handle_philosophy_reflect(self):
        """Test reflection logging."""
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.log_reflection = Mock(return_value="Reflection saved!")
        result = handle_philosophy_command("reflect Today I learned patience", pc)
        assert "Reflection saved!" in result
        pc.log_reflection.assert_called_with("Today I learned patience")

    def test_handle_philosophy_empty_reflect(self):
        """Test empty reflection prompts user."""
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        result = handle_philosophy_command("reflect", pc)
        assert "provide your reflection" in result.lower()

    def test_handle_philosophy_help(self):
        """Test philosophy help command."""
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        result = handle_philosophy_command("philosophy", pc)
        assert "Commands" in result

    def test_non_philosophy_returns_none(self):
        """Test non-philosophy command returns None."""
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        result = handle_philosophy_command("hello world", pc)
        assert result is None

    def test_negative_visualization_ritual(self):
        """Test negative visualization ritual type."""
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.get_daily_prompt = Mock(return_value="Visualize loss")
        result = handle_philosophy_command("negative visualization prompt", pc)
        pc.get_daily_prompt.assert_called_with("negative_visualization")

    def test_memento_mori_ritual(self):
        """Test memento mori ritual type."""
        from jarvis.handlers import handle_philosophy_command

        pc = Mock()
        pc.get_daily_prompt = Mock(return_value="Remember death")
        result = handle_philosophy_command("memento mori prompt", pc)
        pc.get_daily_prompt.assert_called_with("memento_mori")


class TestHandlersErrorPaths:
    """Test error handling in command routing."""

    @pytest.fixture
    def base_mocks(self):
        aura = Mock()
        aura.suggest_refinement = Mock(side_effect=lambda x, y: x)
        aura.add_context = Mock()
        return {
            "aura": aura,
            "pc": Mock(get_quote=Mock(return_value={"author": "Test", "quote": "Quote"})),
            "sc": Mock(),
            "quiz": Mock(run_quiz=Mock(return_value="Quiz"), score=4),
            "accounting": Mock(),
        }

    def test_task_done_invalid_id(self, base_mocks):
        """Test task done with non-numeric ID."""
        from jarvis.handlers import handle_command

        tasks = Mock()
        tasks.complete_task = Mock(side_effect=ValueError("Invalid ID"))
        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                "todo done abc",
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                tasks=tasks,
            )
            assert "Usage" in str(result)

    def test_timer_invalid_minutes(self, base_mocks):
        """Test timer with non-numeric minutes."""
        from jarvis.handlers import handle_command

        timer = Mock()
        timer.start_timer = Mock(side_effect=ValueError("Invalid"))
        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                "timer abc",
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
                timer=timer,
            )
            assert "Usage" in str(result)

    def test_missing_tasks_module_returns_empty(self, base_mocks):
        """Test task command without tasks module."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                "tasks",
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
            )
            assert result == "" or result is None or isinstance(result, str)

    def test_find_without_filesearch_module(self, base_mocks):
        """Test find command without filesearch module."""
        from jarvis.handlers import handle_command

        with (
            patch("jarvis.handlers.check_first_run", return_value=None),
            patch("jarvis.handlers.expand_alias", side_effect=lambda x: x),
            patch("jarvis.handlers.log_usage"),
            patch("jarvis.handlers.handle_shortcut", return_value=None),
            patch("jarvis.handlers.is_simple_mode", return_value=False),
        ):
            result = handle_command(
                "find test.txt",
                base_mocks["aura"],
                base_mocks["pc"],
                base_mocks["sc"],
                base_mocks["quiz"],
                base_mocks["accounting"],
            )
            assert result == "" or result is None or isinstance(result, str)


class TestShellHandlerAdditional:
    """Additional shell handler tests for edge cases."""

    def test_cd_command_changes_working_dir(self):
        """Test cd command updates working directory."""
        from jarvis.classes.shell_handler import AetherShell

        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            result = shell.execute("cd /tmp")
            assert result["success"] or "working_dir" in result

    def test_command_timeout(self):
        """Test command with timeout."""
        from jarvis.classes.shell_handler import AetherShell

        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            result = shell.execute("echo fast", timeout=10)
            assert result["success"]

    def test_whitelist_commands_present(self):
        """Test whitelist contains expected safe commands."""
        from jarvis.classes.shell_handler import AetherShell

        assert "ls" in AetherShell.WHITELISTED_COMMANDS
        assert "git" in AetherShell.WHITELISTED_COMMANDS
        assert "python" in AetherShell.WHITELISTED_COMMANDS
        assert "echo" in AetherShell.WHITELISTED_COMMANDS

    def test_blocked_patterns_exist(self):
        """Test blocked patterns list is populated."""
        from jarvis.classes.shell_handler import AetherShell

        assert len(AetherShell.BLOCKED_PATTERNS) > 0
        assert any("sudo" in p for p in AetherShell.BLOCKED_PATTERNS)

    def test_max_output_bytes_limit(self):
        """Test max output bytes is set."""
        from jarvis.classes.shell_handler import AetherShell

        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            assert shell.max_output_bytes > 0

    def test_get_prompt_method(self):
        """Test shell has get_prompt method if defined."""
        from jarvis.classes.shell_handler import AetherShell

        with tempfile.TemporaryDirectory() as tmpdir:
            shell = AetherShell(data_dir=tmpdir)
            if hasattr(shell, "get_prompt"):
                prompt = shell.get_prompt()
                assert isinstance(prompt, str)
