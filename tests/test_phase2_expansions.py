"""
Tests for Phase 2 Mid-Level Expansions (v1.4.1)
- Tool 5: Habit Tracker briefing integration + motivational messaging
- Tool 6: Pomodoro timer task linking + time tracking
- Tool 7: Weather severe alerts parsing
- Tool 8: Daily Briefing central hub + quick actions
"""

import pytest
from cryptography.fernet import Fernet
from jarvis.classes.habits import HabitTracker
from jarvis.classes.timer import TimerModule
from jarvis.classes.weather import WeatherModule
from jarvis.classes.briefing import DailyBriefing
from jarvis.classes.tasks import TaskManager
from unittest.mock import Mock


@pytest.fixture
def cipher():
    """Shared encryption cipher."""
    return Fernet(Fernet.generate_key())


class TestHabitBriefingIntegration:
    """Test Habit Tracker briefing integration (Tool 5)."""
    
    def test_briefing_summary_no_habits(self, cipher):
        """Test briefing summary with no habits."""
        ht = HabitTracker(cipher)
        
        summary = ht.get_briefing_summary()
        
        assert summary['pending_count'] == 0
        assert summary['top_streak'] == 0
        assert "Start building habits" in summary['message']
    
    def test_briefing_summary_with_streaks(self, cipher):
        """Test briefing summary shows top streak."""
        ht = HabitTracker(cipher)
        
        ht.add_habit("Meditation")
        ht.check_habit("Meditation")
        
        summary = ht.get_briefing_summary()
        
        assert summary['top_streak'] >= 1
        assert summary['completed_count'] >= 1
    
    def test_motivational_messaging_pending(self, cipher):
        """Test motivational message for pending habits."""
        ht = HabitTracker(cipher)
        
        ht.add_habit("Exercise")
        # Don't complete it - should be pending
        
        summary = ht.get_briefing_summary()
        
        assert summary['pending_count'] == 1
        assert "waiting" in summary['motivation'] or "start" in summary['motivation'].lower()
    
    def test_motivational_messaging_all_complete(self, cipher):
        """Test motivational message when all habits done."""
        ht = HabitTracker(cipher)
        
        ht.add_habit("Reading")
        ht.check_habit("Reading")
        
        summary = ht.get_briefing_summary()
        
        assert summary['pending_count'] == 0
        assert summary['completed_count'] >= 1
        assert "completed" in summary['motivation'].lower() or "excellent" in summary['motivation'].lower()
    
    def test_pending_habits_list(self, cipher):
        """Test pending habits list in summary."""
        ht = HabitTracker(cipher)
        
        ht.add_habit("Habit 1")
        ht.add_habit("Habit 2")
        ht.add_habit("Habit 3")
        
        summary = ht.get_briefing_summary()
        
        assert len(summary['pending_habits']) <= 3  # Top 3 only
        assert summary['pending_count'] == 3


class TestPomodoroTaskLinking:
    """Test Pomodoro timer task linking (Tool 6)."""
    
    def test_timer_init_with_tasks(self, cipher):
        """Test timer initialization with TaskManager."""
        tm = TaskManager(cipher)
        timer = TimerModule(tasks=tm)
        
        assert timer.tasks is tm
        assert timer.active_task_id is None
    
    def test_start_timer_with_task_id(self, cipher):
        """Test starting timer with task link."""
        tm = TaskManager(cipher)
        timer = TimerModule(tasks=tm)
        
        tm.add_task("Write documentation")
        
        result = timer.start_timer(1, "work", task_id=1)
        
        assert "linked to task #1" in result
        assert timer.active_task_id == 1
    
    def test_start_pomodoro_for_task(self, cipher):
        """Test dedicated Pomodoro-for-task method."""
        tm = TaskManager(cipher)
        timer = TimerModule(tasks=tm)
        
        tm.add_task("Code review")
        
        result = timer.start_pomodoro_for_task(1)
        
        assert "25 minutes" in result
        assert "linked to task #1" in result
    
    def test_timer_stats_includes_active_task(self, cipher):
        """Test stats include active task ID."""
        timer = TimerModule()
        
        stats = timer.get_stats()
        
        assert "active_task" in stats
        assert stats["active_task"] is None


class TestWeatherAlerts:
    """Test Weather severe alerts parsing (Tool 7)."""
    
    def test_get_alerts_offline_mode(self):
        """Test alerts return empty in offline mode."""
        weather = WeatherModule(offline_mode=True)
        
        alerts = weather.get_alerts()
        
        assert alerts['has_alerts'] is False
        assert len(alerts['alerts']) == 0
    
    def test_get_alerts_structure(self):
        """Test alerts return correct structure."""
        weather = WeatherModule(offline_mode=False)
        
        alerts = weather.get_alerts()
        
        assert 'has_alerts' in alerts
        assert 'alerts' in alerts
        assert 'count' in alerts
        assert isinstance(alerts['alerts'], list)
    
    def test_alerts_detection_logic(self):
        """Test alert detection works (mock scenario)."""
        weather = WeatherModule(offline_mode=True)
        
        # Offline returns no alerts (expected behavior)
        alerts = weather.get_alerts()
        
        assert alerts['has_alerts'] is False


class TestDailyBriefingHub:
    """Test Daily Briefing as central hub (Tool 8)."""
    
    def test_get_quick_actions_structure(self, cipher):
        """Test quick actions return proper structure."""
        weather = WeatherModule(offline_mode=True)
        tasks = TaskManager(cipher)
        habits = HabitTracker(cipher)
        timer = TimerModule()
        
        # Mock memory_search and pc
        memory_search = Mock()
        pc = Mock()
        pc.get_quote.return_value = {"quote": "Test", "author": "Test"}
        pc.get_daily_prompt.return_value = "Test prompt"
        
        briefing = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)
        
        actions = briefing.get_quick_actions()
        
        assert isinstance(actions, list)
        assert len(actions) > 0
        
        # Verify action structure
        for action in actions:
            assert 'id' in action
            assert 'label' in action
            assert 'icon' in action
            assert 'endpoint' in action
            assert 'method' in action
    
    def test_get_dashboard_data(self, cipher):
        """Test dashboard data aggregation."""
        weather = WeatherModule(offline_mode=True)
        tasks = TaskManager(cipher)
        habits = HabitTracker(cipher)
        timer = TimerModule()
        
        memory_search = Mock()
        pc = Mock()
        pc.get_quote.return_value = {"quote": "Test", "author": "Test"}
        pc.get_daily_prompt.return_value = "Test prompt"
        
        briefing = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)
        
        data = briefing.get_dashboard_data()
        
        assert 'timestamp' in data
        assert 'greeting' in data
        assert 'tasks' in data
        assert 'habits' in data
        assert 'weather' in data
        assert 'timer' in data
        assert 'quick_actions' in data
    
    def test_briefing_includes_weather_alerts(self, cipher):
        """Test briefing shows weather alerts."""
        weather = WeatherModule(offline_mode=True)
        tasks = TaskManager(cipher)
        habits = HabitTracker(cipher)
        timer = TimerModule()
        
        memory_search = Mock()
        pc = Mock()
        pc.get_quote.return_value = {"quote": "Test", "author": "Test"}
        pc.get_daily_prompt.return_value = "Test prompt"
        
        briefing = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)
        
        result = briefing.generate_morning_briefing()
        
        # Should handle offline mode gracefully
        assert "WEATHER" in result
    
    def test_briefing_includes_habit_motivation(self, cipher):
        """Test briefing shows habit motivational messages."""
        weather = WeatherModule(offline_mode=True)
        tasks = TaskManager(cipher)
        habits = HabitTracker(cipher)
        timer = TimerModule()
        
        memory_search = Mock()
        pc = Mock()
        pc.get_quote.return_value = {"quote": "Test", "author": "Test"}
        pc.get_daily_prompt.return_value = "Test prompt"
        
        habits.add_habit("Test Habit")
        
        briefing = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)
        
        result = briefing.generate_morning_briefing()
        
        assert "HABIT STREAKS" in result
    
    def test_briefing_includes_quick_actions(self, cipher):
        """Test briefing shows quick actions."""
        weather = WeatherModule(offline_mode=True)
        tasks = TaskManager(cipher)
        habits = HabitTracker(cipher)
        timer = TimerModule()
        
        memory_search = Mock()
        pc = Mock()
        pc.get_quote.return_value = {"quote": "Test", "author": "Test"}
        pc.get_daily_prompt.return_value = "Test prompt"
        
        briefing = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)
        
        result = briefing.generate_morning_briefing()
        
        assert "QUICK ACTIONS" in result
        assert "task add" in result or "habit check" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
