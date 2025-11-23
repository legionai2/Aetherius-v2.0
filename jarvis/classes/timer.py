"""
Timer Module - Pomodoro timer with voice alerts and productivity tracking.
"""

import time
import threading
from datetime import datetime


class TimerModule:
    """
    Pomodoro timer with customizable durations and session tracking.
    """
    
    def __init__(self):
        """Initialize timer module."""
        self.active_timer = None
        self.sessions_today = 0
        self.total_minutes = 0
    
    def start_timer(self, duration_minutes, timer_type="work"):
        """
        Start a timer.
        
        Args:
            duration_minutes (int): Timer duration in minutes
            timer_type (str): Type of timer (work/break)
            
        Returns:
            str: Confirmation message
        """
        # Validate input
        if duration_minutes <= 0:
            return f"❌ Invalid duration: {duration_minutes}. Please provide a positive number of minutes."
        
        if self.active_timer and self.active_timer.is_alive():
            return "⏱️ Timer already running! Use 'timer status' to check."
        
        def timer_thread():
            """Background timer thread."""
            try:
                time.sleep(duration_minutes * 60)
                if timer_type == "work":
                    self.sessions_today += 1
                    self.total_minutes += duration_minutes
                print(f"\n🔔 TIMER COMPLETE! {timer_type.upper()} session finished ({duration_minutes}m)\n", flush=True)
            except Exception as e:
                print(f"⚠️ Timer error: {e}", flush=True)
        
        self.active_timer = threading.Thread(target=timer_thread, daemon=True)
        self.active_timer.start()
        
        emoji = "🍅" if duration_minutes == 25 else "⏱️"
        return f"{emoji} {timer_type.title()} timer started for {duration_minutes} minutes"
    
    def pomodoro(self):
        """Start standard 25-minute Pomodoro session."""
        return self.start_timer(25, "work")
    
    def short_break(self):
        """Start 5-minute break."""
        return self.start_timer(5, "break")
    
    def long_break(self):
        """Start 15-minute break."""
        return self.start_timer(15, "break")
    
    def timer_status(self):
        """
        Check timer status.
        
        Returns:
            str: Timer status
        """
        if self.active_timer and self.active_timer.is_alive():
            return "⏱️ Timer is currently running"
        else:
            return f"""📊 **Timer Stats Today**
Sessions completed: {self.sessions_today}
Total focus time: {self.total_minutes} minutes
No timer currently active"""
    
    def get_stats(self):
        """Get today's productivity stats."""
        return {
            "sessions": self.sessions_today,
            "minutes": self.total_minutes
        }
