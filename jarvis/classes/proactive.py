"""
Proactive Routine - Auto-triggered briefings and intelligent suggestions.
"""

import threading
import time
from datetime import datetime


class ProactiveRoutine:
    """
    Proactive intelligence system that monitors and suggests actions.
    Marvel's JARVIS anticipates needs before being asked.
    """
    
    def __init__(self, briefing, tasks, habits):
        """
        Initialize proactive routine system.
        
        Args:
            briefing: DailyBriefing instance
            tasks: TaskManager instance
            habits: HabitTracker instance
        """
        self.briefing = briefing
        self.tasks = tasks
        self.habits = habits
        self.morning_time = "08:00"  # Auto-trigger briefing time
        self.enabled = False
        self.monitor_thread = None
    
    def start_monitoring(self):
        """Start background monitoring thread."""
        if self.enabled and self.monitor_thread and self.monitor_thread.is_alive():
            return "Proactive monitoring already running, Sir."
        
        self.enabled = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        return "🤖 Proactive monitoring activated, Sir. I shall keep watch."
    
    def stop_monitoring(self):
        """Stop background monitoring."""
        self.enabled = False
        return "🤖 Proactive monitoring deactivated, Sir."
    
    def _monitor_loop(self):
        """Background monitoring loop (runs every minute)."""
        last_briefing_day = None
        
        while self.enabled:
            now = datetime.now()
            current_time = now.strftime("%H:%M")
            current_day = now.strftime("%Y-%m-%d")
            
            # Morning briefing trigger
            if current_time == self.morning_time and current_day != last_briefing_day:
                print(f"\n{'='*60}")
                print("🌅 Good morning, Sir. Your daily briefing:")
                print(f"{'='*60}")
                print(self.briefing.generate_morning_briefing())
                print(f"{'='*60}\n")
                print("You: ", end="", flush=True)
                last_briefing_day = current_day
            
            time.sleep(60)  # Check every minute
    
    def check_for_suggestions(self):
        """
        Analyze current state and provide proactive suggestions.
        
        Returns:
            str: Suggestions if any, empty string otherwise
        """
        suggestions = []
        
        # Check for overdue tasks
        incomplete_tasks = [t for t in self.tasks.tasks if not t['completed']]
        if len(incomplete_tasks) > 5:
            suggestions.append(f"Sir, you have {len(incomplete_tasks)} pending tasks. Perhaps prioritization is in order?")
        
        # Check habit streaks
        habits_list = self.habits.habits
        weak_habits = [h for h in habits_list if h.get('streak', 0) < 3]
        if weak_habits and len(weak_habits) > 0:
            habit_names = ', '.join([h['name'] for h in weak_habits[:2]])
            suggestions.append(f"May I suggest checking in on these habits, Sir: {habit_names}")
        
        # Check time of day for contextual suggestions
        hour = datetime.now().hour
        if 8 <= hour < 12 and not suggestions:
            suggestions.append("Good morning, Sir. Might I suggest reviewing your tasks for the day?")
        elif 20 <= hour < 23:
            suggestions.append("Evening, Sir. Consider logging your reflections for the day.")
        
        return "\n💡 " + "\n💡 ".join(suggestions) if suggestions else ""
    
    def set_morning_time(self, time_str):
        """
        Set custom morning briefing time.
        
        Args:
            time_str (str): Time in HH:MM format (24-hour)
            
        Returns:
            str: Confirmation message
        """
        try:
            datetime.strptime(time_str, "%H:%M")
            self.morning_time = time_str
            return f"🕐 Morning briefing scheduled for {time_str}, Sir."
        except ValueError:
            return "❌ Invalid time format. Please use HH:MM (e.g., 08:00)"
