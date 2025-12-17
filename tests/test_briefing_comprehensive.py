"""
Comprehensive tests for jarvis/classes/briefing.py
Targets: DailyBriefing, get_username
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestBriefingImport:
    """Test briefing module imports."""
    
    def test_briefing_import(self):
        from jarvis.classes import briefing
        assert briefing is not None
    
    def test_daily_briefing_import(self):
        from jarvis.classes.briefing import DailyBriefing
        assert DailyBriefing is not None
    
    def test_get_username_import(self):
        from jarvis.classes.briefing import get_username
        assert get_username is not None


class TestGetUsername:
    """Test get_username function."""
    
    def test_get_username_default(self):
        from jarvis.classes.briefing import get_username
        result = get_username()
        assert isinstance(result, str)
    
    @patch.dict(os.environ, {"AETHERIUS_USERNAME": "TestUser"})
    def test_get_username_from_env(self):
        from jarvis.classes.briefing import get_username
        result = get_username()
        assert result == "TestUser"


class TestDailyBriefingInit:
    """Test DailyBriefing initialization."""
    
    def test_init(self):
        from jarvis.classes.briefing import DailyBriefing
        weather = Mock()
        tasks = Mock()
        habits = Mock()
        timer = Mock()
        memory_search = Mock()
        pc = Mock()
        
        db = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)
        assert db.weather == weather
        assert db.tasks == tasks
        assert db.habits == habits


class TestGenerateMorningBriefing:
    """Test generate_morning_briefing method."""
    
    def test_generate_briefing(self):
        from jarvis.classes.briefing import DailyBriefing
        
        weather = Mock()
        weather.get_weather.return_value = "Sunny\n70F"
        weather.get_alerts.return_value = {"has_alerts": False}
        
        tasks = Mock()
        tasks.get_pending_count.return_value = 5
        tasks.get_high_priority_count.return_value = 2
        
        habits = Mock()
        habits.get_briefing_summary.return_value = {
            "motivation": "Keep it up!",
            "pending_count": 2,
            "pending_habits": ["Exercise", "Read"],
            "top_streak": 7
        }
        
        timer = Mock()
        memory_search = Mock()
        pc = Mock()
        pc.get_quote.return_value = "Test quote"
        
        db = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)
        result = db.generate_morning_briefing()
        
        assert isinstance(result, str)
        assert "WEATHER" in result or "Weather" in result.lower()


class TestBriefingWithExceptions:
    """Test briefing with module exceptions."""
    
    def test_briefing_weather_exception(self):
        from jarvis.classes.briefing import DailyBriefing
        
        weather = Mock()
        weather.get_weather.side_effect = Exception("API error")
        
        tasks = Mock()
        tasks.get_pending_count.return_value = 0
        tasks.get_high_priority_count.return_value = 0
        
        habits = Mock()
        habits.get_briefing_summary.side_effect = Exception("Error")
        
        timer = Mock()
        memory_search = Mock()
        pc = Mock()
        pc.get_quote.side_effect = Exception("Error")
        
        db = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)
        result = db.generate_morning_briefing()
        
        assert isinstance(result, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
