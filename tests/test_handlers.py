"""
Tests for command handlers - routing and command processing.

Increases coverage for jarvis/handlers.py and validates command routing.
"""

import pytest
from jarvis.handlers import handle_command, handle_philosophy_command
from jarvis.classes.tasks import TaskManager
from jarvis.classes.notes import NotesManager
from jarvis.classes.philosophy import PhilosophyCorner
from jarvis.classes.habits import HabitTracker
from jarvis.classes.weather import WeatherModule
from jarvis.classes.aura import AURA
from jarvis.classes.quiz import CodingQuiz
from jarvis.classes.accounting import AccountingModule
from cryptography.fernet import Fernet
import os


@pytest.fixture
def test_key():
    """Generate test encryption key."""
    return Fernet.generate_key()


@pytest.fixture
def test_cipher(test_key):
    """Create test cipher."""
    return Fernet(test_key)


@pytest.fixture
def test_tasks(test_cipher):
    """Create test task manager."""
    return TaskManager(test_cipher)


@pytest.fixture
def test_notes(test_cipher):
    """Create test notes manager."""
    return NotesManager(test_cipher)


@pytest.fixture
def test_philosophy():
    """Create test philosophy corner."""
    return PhilosophyCorner()


@pytest.fixture
def test_habits(test_cipher):
    """Create test habit tracker."""
    return HabitTracker(test_cipher)


@pytest.fixture
def test_weather():
    """Create test weather module."""
    return WeatherModule(offline_mode=True)


@pytest.fixture
def test_aura():
    """Create test AURA instance."""
    return AURA()


@pytest.fixture
def test_quiz():
    """Create test quiz instance."""
    return CodingQuiz()


@pytest.fixture
def test_accounting():
    """Create test accounting module."""
    return AccountingModule(offline_mode=True)


class TestBasicCommands:
    """Test basic command routing."""
    
    def test_help_command(self, test_aura, test_philosophy, test_quiz, test_accounting):
        """Test help command returns help text."""
        result = handle_command("help", test_aura, test_philosophy, None, test_quiz, test_accounting, offline_mode=True)
        # Help might return None to pass to Grok, or a help message
        assert result is None or (isinstance(result, str) and "help" in result.lower())
    
    def test_quiz_command(self, test_aura, test_philosophy, test_quiz, test_accounting):
        """Test quiz command."""
        result = handle_command("quiz", test_aura, test_philosophy, None, test_quiz, test_accounting, offline_mode=True)
        assert result is not None
        assert isinstance(result, str)
    
    def test_philosophy_quote(self, test_philosophy):
        """Test philosophy quote command."""
        result = handle_philosophy_command("quote", test_philosophy)
        assert result is not None
        assert isinstance(result, str)
        assert "📜" in result


class TestTaskCommands:
    """Test task manager directly."""
    
    def test_add_task(self, test_tasks):
        """Test adding a task."""
        result = test_tasks.add_task("Buy groceries", priority="high")
        assert result is not None
        assert isinstance(result, str)
        assert "✅" in result or "added" in result.lower()
    
    def test_list_tasks(self, test_tasks):
        """Test listing tasks."""
        test_tasks.add_task("Test task")
        result = test_tasks.list_tasks()
        assert result is not None
        assert isinstance(result, str)
    
    def test_complete_task(self, test_tasks):
        """Test completing a task."""
        test_tasks.add_task("Test task")
        # Get the task ID (should be 1 if this is first task)
        task_id = test_tasks.tasks[0]['id']
        result = test_tasks.complete_task(task_id)
        assert result is not None
        assert "completed" in result.lower() or "✅" in result


class TestNoteCommands:
    """Test notes manager directly."""
    
    def test_add_note(self, test_notes):
        """Test adding a note."""
        result = test_notes.add_note("Meeting notes here", tags=["work"])
        assert result is not None
        assert isinstance(result, str)
    
    def test_list_notes(self, test_notes):
        """Test listing notes."""
        test_notes.add_note("Test note")
        result = test_notes.list_notes()
        assert result is not None
        assert isinstance(result, str)


class TestPhilosophyCommands:
    """Test philosophy-related commands."""
    
    def test_get_quote(self, test_philosophy):
        """Test getting a quote."""
        result = test_philosophy.get_quote()
        assert result is not None
        assert isinstance(result, dict)
        assert 'quote' in result
        assert 'author' in result
    
    def test_get_daily_prompt(self, test_philosophy):
        """Test getting a daily prompt."""
        result = test_philosophy.get_daily_prompt()
        assert result is not None
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_handle_philosophy_command(self, test_philosophy):
        """Test philosophy command handler."""
        result = handle_philosophy_command("quote", test_philosophy)
        assert result is not None
        assert "📜" in result


class TestWeatherCommands:
    """Test weather module directly."""
    
    def test_weather_offline(self, test_weather):
        """Test weather in offline mode."""
        result = test_weather.get_forecast()
        assert result is not None
        assert isinstance(result, str)


class TestHabitCommands:
    """Test habit tracking directly."""
    
    def test_habit_check(self, test_habits):
        """Test checking off a habit."""
        result = test_habits.check_habit("exercise")
        assert result is not None
        assert isinstance(result, str)
    
    def test_habit_list(self, test_habits):
        """Test listing habits."""
        test_habits.check_habit("exercise")
        result = test_habits.list_habits()
        assert result is not None
        assert isinstance(result, str)
