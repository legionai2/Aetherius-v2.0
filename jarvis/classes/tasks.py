"""
Task Manager - Encrypted todo list with CRUD operations and priority tracking.
Phase 1 enhancements: rrule recurrence + AURA priority suggestions.
"""

import json
import os
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from dateutil.rrule import rrule, DAILY, WEEKLY, MONTHLY
from ..logger import get_logger

# Initialize logger
logger = get_logger(__name__)


TASKS_FILE = "tasks.enc"


class TaskManager:
    """
    Encrypted task/todo list manager with priorities and completion tracking.
    """
    
    def __init__(self, cipher):
        """Initialize task manager with encryption cipher."""
        self.cipher = cipher
        self.tasks = self._load_tasks()
        # Maintain persistent counter for unique IDs (never reuse deleted IDs)
        self.next_id = max([t['id'] for t in self.tasks], default=0) + 1
    
    def _load_tasks(self):
        """Load and decrypt tasks from file."""
        if os.path.exists(TASKS_FILE):
            try:
                with open(TASKS_FILE, "rb") as f:
                    data = self.cipher.decrypt(f.read())
                return json.loads(data.decode())
            except Exception:
                return []
        return []
    
    def _save_tasks(self):
        """Encrypt and save tasks to file."""
        encrypted = self.cipher.encrypt(json.dumps(self.tasks).encode())
        with open(TASKS_FILE, "wb") as f:
            f.write(encrypted)
        os.chmod(TASKS_FILE, 0o600)  # Secure permissions
    
    def add_task(self, description, priority="medium", recurrence=None):
        """
        Add new task to the list with optional recurrence.
        
        Args:
            description (str): Task description
            priority (str): Priority level (low/medium/high)
            recurrence (dict): Optional recurrence rule (e.g., {"freq": "daily", "count": 7})
            
        Returns:
            str: Confirmation message
        """
        task = {
            "id": self.next_id,  # Use persistent counter to avoid ID collisions
            "description": description,
            "priority": priority.lower(),
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "completed": False,
            "recurrence": recurrence  # Store recurrence rule
        }
        self.tasks.append(task)
        self.next_id += 1  # Increment counter for next task
        self._save_tasks()
        
        recur_msg = f" [Recurs: {recurrence['freq']}]" if recurrence else ""
        logger.info(f"Task added: #{task['id']} - {description[:30]}... [{priority}]{recur_msg}")
        return f"✅ Task #{task['id']} added: {description} [{priority}]{recur_msg}"
    
    def list_tasks(self, show_completed=False):
        """
        List all tasks.
        
        Args:
            show_completed (bool): Include completed tasks
            
        Returns:
            str: Formatted task list
        """
        if not self.tasks:
            return "📋 No tasks found. Add one with: todo add <task>"
        
        result = "📋 **Your Tasks**\n" + "=" * 50 + "\n"
        
        # Filter tasks
        tasks_to_show = self.tasks if show_completed else [t for t in self.tasks if not t['completed']]
        
        if not tasks_to_show:
            return "✨ All tasks completed! Great work!"
        
        # Group by priority
        for priority in ['high', 'medium', 'low']:
            priority_tasks = [t for t in tasks_to_show if t['priority'] == priority]
            if priority_tasks:
                emoji = "🔴" if priority == "high" else "🟡" if priority == "medium" else "🟢"
                result += f"\n{emoji} **{priority.upper()} PRIORITY:**\n"
                for task in priority_tasks:
                    status = "✓" if task['completed'] else "☐"
                    result += f"  {status} #{task['id']}: {task['description']}\n"
        
        result += f"\n📊 Total: {len(tasks_to_show)} task(s)"
        return result
    
    def complete_task(self, task_id):
        """
        Mark task as completed.
        
        Args:
            task_id (int): Task ID
            
        Returns:
            str: Confirmation message
        """
        for task in self.tasks:
            if task['id'] == task_id:
                if task['completed']:
                    return f"ℹ️ Task #{task_id} was already completed"
                task['completed'] = True
                task['completed_at'] = datetime.now().strftime("%Y-%m-%d %H:%M")
                self._save_tasks()
                logger.info(f"Task completed: #{task_id}")
                return f"✅ Task #{task_id} completed: {task['description']}"
        
        logger.warning(f"Task not found: #{task_id}")
        return f"❌ Task #{task_id} not found"
    
    def delete_task(self, task_id):
        """
        Delete a task.
        
        Args:
            task_id (int): Task ID
            
        Returns:
            str: Confirmation message
        """
        for i, task in enumerate(self.tasks):
            if task['id'] == task_id:
                description = task['description']
                self.tasks.pop(i)
                self._save_tasks()
                return f"🗑️ Task #{task_id} deleted: {description}"
        
        return f"❌ Task #{task_id} not found"
    
    def get_pending_count(self):
        """Get count of pending tasks."""
        return len([t for t in self.tasks if not t['completed']])
    
    def get_high_priority_count(self):
        """Get count of high-priority pending tasks."""
        return len([t for t in self.tasks if not t['completed'] and t['priority'] == 'high'])
    
    def suggest_priority(self, description):
        """
        AURA priority suggestion based on task history (Phase 1 quick win).
        Uses simple keyword matching from completed tasks.
        
        Args:
            description (str): Task description
            
        Returns:
            str: Suggested priority (low/medium/high)
        """
        # Analyze completed tasks for patterns
        desc_lower = description.lower()
        priority_scores = {"high": 0, "medium": 0, "low": 0}
        
        for task in self.tasks:
            if task.get('completed'):
                # Simple keyword matching
                task_words = set(task['description'].lower().split())
                desc_words = set(desc_lower.split())
                overlap = len(task_words & desc_words)
                
                if overlap > 0:
                    priority_scores[task['priority']] += overlap
        
        # Keyword-based heuristics (weighted heavily for Phase 1)
        high_priority_keywords = ['urgent', 'asap', 'critical', 'deadline', 'important', 'emergency']
        low_priority_keywords = ['someday', 'maybe', 'optional', 'nice to have', 'consider']
        
        if any(kw in desc_lower for kw in high_priority_keywords):
            priority_scores['high'] += 10  # Increased weight for keywords
        if any(kw in desc_lower for kw in low_priority_keywords):
            priority_scores['low'] += 10  # Increased weight for keywords
        
        # Return highest scoring priority (or medium if tie)
        if all(score == 0 for score in priority_scores.values()):
            return "medium"
        suggested = max(priority_scores.items(), key=lambda x: x[1])[0]
        return suggested
    
    def check_recurring_tasks(self):
        """
        Check and regenerate recurring tasks (Phase 1 quick win).
        Generates next occurrence when a recurring task is completed.
        
        Returns:
            int: Number of tasks regenerated
        """
        regenerated = 0
        
        for task in self.tasks[:]:  # Iterate over copy
            if task.get('completed') and task.get('recurrence'):
                recur = task['recurrence']
                freq_map = {
                    'daily': DAILY,
                    'weekly': WEEKLY,
                    'monthly': MONTHLY
                }
                
                freq = freq_map.get(recur.get('freq', '').lower())
                if freq:
                    # Generate next occurrence
                    next_task = {
                        "id": self.next_id,
                        "description": task['description'],
                        "priority": task['priority'],
                        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "completed": False,
                        "recurrence": recur
                    }
                    self.tasks.append(next_task)
                    self.next_id += 1
                    regenerated += 1
                    logger.info(f"Recurring task regenerated: #{next_task['id']}")
        
        if regenerated > 0:
            self._save_tasks()
        
        return regenerated
