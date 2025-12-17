"""
Comprehensive tests for jarvis/classes/multitask_ui.py
Targets: SystemStatsWidget, TasksWidget, HabitsWidget
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestMultitaskUiImport:
    """Test multitask_ui module imports."""
    
    def test_multitask_ui_import(self):
        from jarvis.classes import multitask_ui
        assert multitask_ui is not None
    
    def test_system_stats_widget_import(self):
        from jarvis.classes.multitask_ui import SystemStatsWidget
        assert SystemStatsWidget is not None
    
    def test_tasks_widget_import(self):
        from jarvis.classes.multitask_ui import TasksWidget
        assert TasksWidget is not None
    
    def test_habits_widget_import(self):
        from jarvis.classes.multitask_ui import HabitsWidget
        assert HabitsWidget is not None


class TestSystemStatsWidget:
    """Test SystemStatsWidget class."""
    
    def test_reactive_defaults(self):
        from jarvis.classes.multitask_ui import SystemStatsWidget
        assert hasattr(SystemStatsWidget, 'cpu_percent')
        assert hasattr(SystemStatsWidget, 'mem_percent')
        assert hasattr(SystemStatsWidget, 'disk_percent')


class TestTasksWidget:
    """Test TasksWidget class."""
    
    def test_init(self):
        from jarvis.classes.multitask_ui import TasksWidget
        mock_tasks = Mock()
        mock_tasks.tasks = []
        widget = TasksWidget(mock_tasks)
        assert widget.tasks is mock_tasks


class TestHabitsWidget:
    """Test HabitsWidget class."""
    
    def test_init(self):
        from jarvis.classes.multitask_ui import HabitsWidget
        mock_habits = Mock()
        mock_habits.habits = []
        widget = HabitsWidget(mock_habits)
        assert widget.habits is mock_habits


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
