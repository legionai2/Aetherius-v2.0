"""
Task Manager - Encrypted todo list with CRUD operations and priority tracking.
"""

import json
import os
from datetime import datetime
from cryptography.fernet import Fernet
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
    
    def add_task(self, description, priority="medium"):
        """
        Add new task to the list.
        
        Args:
            description (str): Task description
            priority (str): Priority level (low/medium/high)
            
        Returns:
            str: Confirmation message
        """
        task = {
            "id": self.next_id,  # Use persistent counter to avoid ID collisions
            "description": description,
            "priority": priority.lower(),
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "completed": False
        }
        self.tasks.append(task)
        self.next_id += 1  # Increment counter for next task
        self._save_tasks()
        logger.info(f"Task added: #{task['id']} - {description[:30]}... [{priority}]")
        return f"✅ Task #{task['id']} added: {description} [{priority}]"
    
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
