"""
Daily Briefing - Morning report combining all Aetherius modules.
"""

import os
from datetime import datetime


def get_username():
    """Get dynamic username from env or memory."""
    username = os.getenv("AETHERIUS_USERNAME", "")
    if not username:
        try:
            from ..utils import load_memory
            username = load_memory()["profile"].get("name", "User")
        except:
            username = "User"
    return username


class DailyBriefing:
    """
    Generate comprehensive daily briefing from all JARVIS modules.
    """
    
    def __init__(self, weather, tasks, habits, timer, memory_search, pc):
        """
        Initialize daily briefing with module references.
        
        Args:
            weather: WeatherModule instance
            tasks: TaskManager instance
            habits: HabitTracker instance
            timer: TimerModule instance
            memory_search: MemorySearch instance
            pc: PhilosophyCorner instance
        """
        self.weather = weather
        self.tasks = tasks
        self.habits = habits
        self.timer = timer
        self.memory_search = memory_search
        self.pc = pc
    
    def generate_morning_briefing(self):
        """
        Generate comprehensive morning briefing (Phase 2: enhanced).
        
        Returns:
            str: Full morning report
        """
        now = datetime.now()
        greeting = "Good morning" if now.hour < 12 else "Good afternoon" if now.hour < 18 else "Good evening"
        
        username = get_username()
        briefing = f"""
{'=' * 60}
🌅 **{greeting}, {username}!** - {now.strftime('%A, %B %d, %Y')}
{'=' * 60}
"""
        
        # 1. Weather (Phase 2: with alerts)
        briefing += "\n🌤️ **WEATHER:**\n"
        try:
            weather_report = self.weather.get_weather()
            # Extract just current conditions (first part)
            weather_lines = weather_report.split('\n')
            briefing += '\n'.join(weather_lines[:5]) + "\n"
            
            # Phase 2: Check for severe weather alerts
            alerts = self.weather.get_alerts()
            if alerts.get("has_alerts"):
                briefing += "\n⚠️ **WEATHER ALERTS:**\n"
                for alert in alerts["alerts"]:
                    briefing += f"  {alert['message']}\n"
        except Exception:
            briefing += "Weather unavailable\n"
        
        # 2. Tasks
        briefing += "\n📋 **TASKS:**\n"
        try:
            pending = self.tasks.get_pending_count()
            high_priority = self.tasks.get_high_priority_count()
            if pending > 0:
                briefing += f"• {pending} task(s) pending"
                if high_priority > 0:
                    briefing += f" ({high_priority} high priority)"
                briefing += "\n"
            else:
                briefing += "• All clear! ✨\n"
        except Exception:
            briefing += "• Tasks module unavailable\n"
        
        # 3. Habits (Phase 2: with motivational messaging)
        briefing += "\n🔥 **HABIT STREAKS:**\n"
        try:
            habit_summary = self.habits.get_briefing_summary()
            briefing += f"• {habit_summary['motivation']}\n"
            
            if habit_summary['pending_count'] > 0:
                pending_list = ", ".join(habit_summary['pending_habits'][:3])
                briefing += f"• Pending today: {pending_list}\n"
            
            if habit_summary['top_streak'] > 0:
                briefing += f"• Top streak: {habit_summary['top_streak']} days 🔥\n"
        except Exception:
            briefing += "• Habits unavailable\n"
        
        # 4. Productivity stats
        briefing += "\n📊 **YESTERDAY'S PRODUCTIVITY:**\n"
        try:
            timer_stats = self.timer.get_stats()
            if timer_stats["sessions"] > 0:
                briefing += f"• {timer_stats['sessions']} focus session(s)\n"
                briefing += f"• {timer_stats['minutes']} minutes of focused work\n"
            else:
                briefing += "• No focus sessions tracked\n"
        except Exception:
            briefing += "• Productivity stats unavailable\n"
        
        # 5. Philosophy Quote
        briefing += "\n📜 **STOIC WISDOM:**\n"
        try:
            quote = self.pc.get_quote()
            briefing += f'"{quote["quote"]}"\n'
            briefing += f"— {quote['author']}\n"
        except Exception:
            briefing += "• Quote unavailable\n"
        
        # 6. Daily Ritual
        briefing += "\n🧘 **TODAY'S REFLECTION:**\n"
        try:
            prompt = self.pc.get_daily_prompt("morning_reflection")
            briefing += f"{prompt}\n"
        except Exception:
            briefing += "• Reflection unavailable\n"
        
        # Phase 2: Quick Actions
        briefing += "\n🎯 **QUICK ACTIONS:**\n"
        briefing += "• Type 'task add' to create a task\n"
        briefing += "• Type 'habit check' to log a habit\n"
        briefing += "• Type 'pomodoro' to start a focus session\n"
        
        briefing += "\n" + "=" * 60 + "\n"
        briefing += "💡 Have a productive day! Type 'help' for commands.\n"
        briefing += "=" * 60
        
        return briefing
    
    def quick_briefing(self):
        """
        Generate quick briefing (essential info only).
        
        Returns:
            str: Concise briefing
        """
        briefing = f"🌅 **Quick Briefing** - {datetime.now().strftime('%A, %b %d')}\n"
        
        import logging
        _logger = logging.getLogger(__name__)
        
        try:
            briefing += f"📋 Tasks: {self.tasks.get_pending_count()} pending\n"
        except Exception as e:
            _logger.debug(f"Tasks unavailable: {e}")
        
        try:
            weather_report = self.weather.get_weather()
            # Extract just temp
            lines = weather_report.split('\n')
            for line in lines:
                if 'Current:' in line:
                    briefing += f"🌤️ {line.strip()}\n"
                    break
        except Exception as e:
            _logger.debug(f"Weather unavailable: {e}")
        
        try:
            quote = self.pc.get_quote()
            briefing += f'📜 "{quote["quote"][:80]}..." - {quote["author"]}\n'
        except Exception as e:
            _logger.debug(f"Quote unavailable: {e}")
        
        return briefing
    
    # === PHASE 2: CENTRAL HUB & QUICK ACTIONS ===
    
    def get_quick_actions(self):
        """
        Get quick action buttons/links for web UI (Phase 2).
        
        Returns:
            list: Quick action items for UI rendering
        """
        actions = []
        
        import logging
        _log = logging.getLogger(__name__)
        
        # Task actions
        try:
            pending_count = self.tasks.get_pending_count()
            actions.append({
                "id": "add_task",
                "label": f"➕ Add Task ({pending_count} pending)",
                "icon": "📋",
                "endpoint": "/api/tasks/add",
                "method": "POST"
            })
        except Exception as e:
            _log.debug(f"Tasks actions unavailable: {e}")
        
        # Habit actions
        try:
            habit_summary = self.habits.get_briefing_summary()
            if habit_summary['pending_count'] > 0:
                actions.append({
                    "id": "check_habit",
                    "label": f"✅ Check Habit ({habit_summary['pending_count']} pending)",
                    "icon": "🔥",
                    "endpoint": "/api/habits/check",
                    "method": "POST"
                })
        except Exception as e:
            _log.debug(f"Habit actions unavailable: {e}")
        
        # Timer actions
        try:
            timer_stats = self.timer.get_stats()
            if not timer_stats.get("active_task"):
                actions.append({
                    "id": "start_pomodoro",
                    "label": "🍅 Start Pomodoro",
                    "icon": "⏱️",
                    "endpoint": "/api/timer/pomodoro",
                    "method": "POST"
                })
        except Exception as e:
            _log.debug(f"Timer actions unavailable: {e}")
        
        # Weather refresh
        actions.append({
            "id": "refresh_weather",
            "label": "🌤️ Refresh Weather",
            "icon": "🔄",
            "endpoint": "/api/weather/current",
            "method": "GET"
        })
        
        return actions
    
    def get_dashboard_data(self):
        """
        Get all dashboard data for web UI central hub (Phase 2).
        
        Returns:
            dict: Complete dashboard data with nested structures
        """
        # Build structured data (dict with nested dicts/lists for JSON API)
        dashboard = {}
        
        dashboard["timestamp"] = datetime.now().isoformat()
        dashboard["greeting"] = self._get_greeting()
        
        # Tasks data
        try:
            dashboard["tasks"] = {
                "pending": self.tasks.get_pending_count(),
                "high_priority": self.tasks.get_high_priority_count()
            }
        except Exception:
            dashboard["tasks"] = {"pending": 0, "high_priority": 0}
        
        # Habits data
        try:
            dashboard["habits"] = self.habits.get_briefing_summary()
        except Exception:
            dashboard["habits"] = {"message": "Unavailable", "pending_count": 0}
        
        # Weather data
        try:
            alerts = self.weather.get_alerts()
            dashboard["weather"] = {
                "has_alerts": alerts.get("has_alerts", False),
                "alert_count": alerts.get("count", 0),
                "alerts": alerts.get("alerts", [])
            }
        except Exception:
            dashboard["weather"] = {"has_alerts": False, "alert_count": 0, "alerts": []}
        
        # Timer data
        try:
            dashboard["timer"] = self.timer.get_stats()
        except Exception:
            dashboard["timer"] = {"sessions": 0, "minutes": 0, "active_task": None}
        
        # Quick actions list
        dashboard["quick_actions"] = self.get_quick_actions()
        
        return dashboard
    
    def _get_greeting(self):
        """Get time-based greeting."""
        now = datetime.now()
        if now.hour < 12:
            return "Good morning"
        elif now.hour < 18:
            return "Good afternoon"
        else:
            return "Good evening"
