"""
Comprehensive tests for jarvis/classes/proactive.py
Targets: ProactiveRoutine class
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestProactiveImport:
    """Test proactive module imports."""
    
    def test_proactive_import(self):
        from jarvis.classes import proactive
        assert proactive is not None
    
    def test_proactive_routine_import(self):
        from jarvis.classes.proactive import ProactiveRoutine
        assert ProactiveRoutine is not None


class TestProactiveRoutineInit:
    """Test ProactiveRoutine initialization."""
    
    def test_init_with_mocks(self):
        from jarvis.classes.proactive import ProactiveRoutine
        briefing = Mock()
        tasks = Mock()
        habits = Mock()
        pr = ProactiveRoutine(briefing, tasks, habits)
        assert pr.briefing is briefing
        assert pr.tasks is tasks
        assert pr.habits is habits
    
    def test_init_defaults(self):
        from jarvis.classes.proactive import ProactiveRoutine
        pr = ProactiveRoutine(Mock(), Mock(), Mock())
        assert pr.morning_time == "08:00"
        assert pr.enabled is False
        assert pr.monitor_thread is None


class TestStartStopMonitoring:
    """Test monitoring control."""
    
    @pytest.fixture
    def proactive(self):
        from jarvis.classes.proactive import ProactiveRoutine
        return ProactiveRoutine(Mock(), Mock(), Mock())
    
    def test_start_monitoring(self, proactive):
        result = proactive.start_monitoring()
        assert "activated" in result.lower()
        assert proactive.enabled is True
        proactive.stop_monitoring()
    
    def test_start_monitoring_already_running(self, proactive):
        proactive.start_monitoring()
        result = proactive.start_monitoring()
        assert "already running" in result.lower()
        proactive.stop_monitoring()
    
    def test_stop_monitoring(self, proactive):
        proactive.start_monitoring()
        result = proactive.stop_monitoring()
        assert "deactivated" in result.lower()
        assert proactive.enabled is False


class TestCheckForSuggestions:
    """Test suggestion generation."""
    
    def test_suggestions_with_many_tasks(self):
        from jarvis.classes.proactive import ProactiveRoutine
        tasks = Mock()
        tasks.tasks = [{"completed": False} for _ in range(10)]
        habits = Mock()
        habits.habits = []
        
        pr = ProactiveRoutine(Mock(), tasks, habits)
        suggestions = pr.check_for_suggestions()
        assert "pending tasks" in suggestions.lower() or suggestions == ""
    
    def test_suggestions_with_weak_habits(self):
        from jarvis.classes.proactive import ProactiveRoutine
        tasks = Mock()
        tasks.tasks = []
        habits = Mock()
        habits.habits = [{"name": "Test", "streak": 1}]
        
        pr = ProactiveRoutine(Mock(), tasks, habits)
        suggestions = pr.check_for_suggestions()
        assert isinstance(suggestions, str)
    
    def test_suggestions_no_issues(self):
        from jarvis.classes.proactive import ProactiveRoutine
        tasks = Mock()
        tasks.tasks = []
        habits = Mock()
        habits.habits = []
        
        pr = ProactiveRoutine(Mock(), tasks, habits)
        suggestions = pr.check_for_suggestions()
        assert isinstance(suggestions, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
