"""
Comprehensive tests for jarvis/classes/dashboard.py
Targets: Dashboard class
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestDashboardImport:
    """Test dashboard module imports."""
    
    def test_dashboard_import(self):
        from jarvis.classes import dashboard
        assert dashboard is not None
    
    def test_dashboard_class_import(self):
        from jarvis.classes.dashboard import Dashboard
        assert Dashboard is not None


class TestDashboardInit:
    """Test Dashboard initialization."""
    
    def test_init(self):
        from jarvis.classes.dashboard import Dashboard
        tasks = Mock()
        habits = Mock()
        timer = Mock()
        weather = Mock()
        
        db = Dashboard(tasks, habits, timer, weather)
        assert db.tasks == tasks
        assert db.habits == habits
        assert db.timer == timer
        assert db.weather == weather
    
    def test_init_defaults(self):
        from jarvis.classes.dashboard import Dashboard
        db = Dashboard(Mock(), Mock(), Mock(), Mock())
        assert db.enabled is False
        assert db.theme == "dark"
        assert isinstance(db.notifications, list)
    
    def test_init_widgets(self):
        from jarvis.classes.dashboard import Dashboard
        db = Dashboard(Mock(), Mock(), Mock(), Mock())
        assert 'tasks' in db.widgets
        assert 'habits' in db.widgets
        assert 'system' in db.widgets


class TestStart:
    """Test start method."""
    
    def test_start_returns_message(self):
        from jarvis.classes.dashboard import Dashboard
        db = Dashboard(Mock(), Mock(), Mock(), Mock())
        result = db.start()
        assert db.enabled is True
        assert "Dashboard" in result


class TestStop:
    """Test stop method."""
    
    def test_stop_returns_message(self):
        from jarvis.classes.dashboard import Dashboard
        db = Dashboard(Mock(), Mock(), Mock(), Mock())
        db.enabled = True
        result = db.stop()
        assert db.enabled is False
        assert "Dashboard" in result
    
    def test_stop_not_running(self):
        from jarvis.classes.dashboard import Dashboard
        db = Dashboard(Mock(), Mock(), Mock(), Mock())
        result = db.stop()
        assert db.enabled is False


class TestWidgets:
    """Test widget configuration."""
    
    def test_all_widgets_enabled(self):
        from jarvis.classes.dashboard import Dashboard
        db = Dashboard(Mock(), Mock(), Mock(), Mock())
        assert db.widgets.get('tasks') is True
        assert db.widgets.get('weather') is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
