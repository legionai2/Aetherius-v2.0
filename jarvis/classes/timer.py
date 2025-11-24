"""
Timer Module - Pomodoro timer with voice alerts and productivity tracking.
"""

import time
import threading
from datetime import datetime


class TimerModule:
    """
    Pomodoro timer with customizable durations and session tracking.
    Phase 2: Task integration for time tracking.
    """
    
    def __init__(self, tasks=None):
        """Initialize timer module."""
        self.active_timer = None
        self.sessions_today = 0
        self.total_minutes = 0
        self.active_task_id = None  # Phase 2: Link to active task
        self.tasks = tasks  # Phase 2: TaskManager reference
    
    def start_timer(self, duration_minutes, timer_type="work", task_id=None):
        """
        Start a timer (Phase 2: with optional task linking).
        
        Args:
            duration_minutes (int): Timer duration in minutes
            timer_type (str): Type of timer (work/break)
            task_id (int): Optional task ID to link (Phase 2)
            
        Returns:
            str: Confirmation message
        """
        # Validate input
        if duration_minutes <= 0:
            return f"❌ Invalid duration: {duration_minutes}. Please provide a positive number of minutes."
        
        if self.active_timer and self.active_timer.is_alive():
            return "⏱️ Timer already running! Use 'timer status' to check."
        
        # Phase 2: Store active task ID
        self.active_task_id = task_id
        
        def timer_thread():
            """Background timer thread."""
            try:
                time.sleep(duration_minutes * 60)
                if timer_type == "work":
                    self.sessions_today += 1
                    self.total_minutes += duration_minutes
                    
                    # Phase 2: Update linked task with time tracking
                    if self.active_task_id and self.tasks:
                        self._update_task_time(self.active_task_id, duration_minutes)
                
                print(f"\n🔔 TIMER COMPLETE! {timer_type.upper()} session finished ({duration_minutes}m)\n", flush=True)
            except Exception as e:
                print(f"⚠️ Timer error: {e}", flush=True)
            finally:
                self.active_task_id = None  # Clear task link
        
        self.active_timer = threading.Thread(target=timer_thread, daemon=True)
        self.active_timer.start()
        
        emoji = "🍅" if duration_minutes == 25 else "⏱️"
        task_msg = f" (linked to task #{task_id})" if task_id else ""
        return f"{emoji} {timer_type.title()} timer started for {duration_minutes} minutes{task_msg}"
    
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
            "minutes": self.total_minutes,
            "active_task": self.active_task_id
        }
    
    # === PHASE 2: TASK INTEGRATION ===
    
    def _update_task_time(self, task_id, minutes):
        """
        Update task with tracked time (Phase 2).
        
        Args:
            task_id (int): Task ID
            minutes (int): Minutes to add
        """
        try:
            if not self.tasks or task_id > len(self.tasks.tasks):
                return
            
            task = self.tasks.tasks[task_id - 1]
            
            # Add time tracking to task
            if "time_tracked" not in task:
                task["time_tracked"] = 0
            
            task["time_tracked"] += minutes
            self.tasks._save_tasks()
            
        except Exception:
            pass  # Silently fail if task update fails
    
    def start_pomodoro_for_task(self, task_id):
        """
        Start 25-minute Pomodoro linked to a task (Phase 2).
        
        Args:
            task_id (int): Task ID from TaskManager
            
        Returns:
            str: Confirmation message
        """
        return self.start_timer(25, "work", task_id)
