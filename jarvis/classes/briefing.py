"""
Daily Briefing - Morning report combining all JARVIS modules.
"""

from datetime import datetime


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
        Generate comprehensive morning briefing.
        
        Returns:
            str: Full morning report
        """
        now = datetime.now()
        greeting = "Good morning" if now.hour < 12 else "Good afternoon" if now.hour < 18 else "Good evening"
        
        briefing = f"""
{'=' * 60}
🌅 **{greeting}, Alec!** - {now.strftime('%A, %B %d, %Y')}
{'=' * 60}
"""
        
        # 1. Weather
        briefing += "\n🌤️ **WEATHER:**\n"
        try:
            weather_report = self.weather.get_weather()
            # Extract just current conditions (first part)
            weather_lines = weather_report.split('\n')
            briefing += '\n'.join(weather_lines[:5]) + "\n"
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
        
        # 3. Habits
        briefing += "\n🔥 **HABIT STREAKS:**\n"
        try:
            habit_stats = self.habits.get_stats()
            if habit_stats["total_habits"] > 0:
                briefing += f"• {habit_stats['active_streaks']} active streak(s)\n"
                briefing += f"• Best streak: {habit_stats['best_streak']} days\n"
            else:
                briefing += "• No habits tracked yet\n"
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
        
        try:
            briefing += f"📋 Tasks: {self.tasks.get_pending_count()} pending\n"
        except Exception:
            pass
        
        try:
            weather_report = self.weather.get_weather()
            # Extract just temp
            lines = weather_report.split('\n')
            for line in lines:
                if 'Current:' in line:
                    briefing += f"🌤️ {line.strip()}\n"
                    break
        except Exception:
            pass
        
        try:
            quote = self.pc.get_quote()
            briefing += f'📜 "{quote["quote"][:80]}..." - {quote["author"]}\n'
        except Exception:
            pass
        
        return briefing
