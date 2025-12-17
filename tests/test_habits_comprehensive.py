"""
Comprehensive tests for jarvis/classes/habits.py
Targets: HabitTracker
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from cryptography.fernet import Fernet


class TestHabitsImport:
    """Test habits module imports."""
    
    def test_habits_import(self):
        from jarvis.classes import habits
        assert habits is not None
    
    def test_habit_tracker_import(self):
        from jarvis.classes.habits import HabitTracker
        assert HabitTracker is not None


class TestHabitTrackerInit:
    """Test HabitTracker initialization."""
    
    def test_init(self):
        from jarvis.classes.habits import HabitTracker
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.habits.os.path.exists', return_value=False):
            ht = HabitTracker(cipher)
            assert ht.habits == {}


class TestAddHabit:
    """Test add_habit method."""
    
    def test_add_new_habit(self):
        from jarvis.classes.habits import HabitTracker
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.habits.os.path.exists', return_value=False):
            with patch.object(HabitTracker, '_save_habits'):
                ht = HabitTracker(cipher)
                result = ht.add_habit("Exercise")
                assert "Exercise" in result or "added" in result.lower()
    
    def test_add_duplicate_habit(self):
        from jarvis.classes.habits import HabitTracker
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.habits.os.path.exists', return_value=False):
            with patch.object(HabitTracker, '_save_habits'):
                ht = HabitTracker(cipher)
                ht.add_habit("Exercise")
                result = ht.add_habit("Exercise")
                assert "already exists" in result


class TestCheckHabit:
    """Test check_habit method."""
    
    def test_check_nonexistent_habit(self):
        from jarvis.classes.habits import HabitTracker
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.habits.os.path.exists', return_value=False):
            ht = HabitTracker(cipher)
            result = ht.check_habit("Nonexistent")
            assert "not found" in result.lower()
    
    def test_check_existing_habit(self):
        from jarvis.classes.habits import HabitTracker
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.habits.os.path.exists', return_value=False):
            with patch.object(HabitTracker, '_save_habits'):
                ht = HabitTracker(cipher)
                ht.add_habit("Exercise")
                result = ht.check_habit("Exercise")
                assert "completed" in result.lower()


class TestCalculateStreak:
    """Test _calculate_streak method."""
    
    def test_calculate_empty_streak(self):
        from jarvis.classes.habits import HabitTracker
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.habits.os.path.exists', return_value=False):
            ht = HabitTracker(cipher)
            habit = {"completions": [], "current_streak": 0, "longest_streak": 0}
            ht._calculate_streak(habit)
            assert habit["current_streak"] == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
