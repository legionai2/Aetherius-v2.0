"""
Habit Tracker - Daily habit tracking with streaks and Stoic integration.
Extended with gamification and retention features.
"""

import json
import os
import random
from datetime import datetime, timedelta
from cryptography.fernet import Fernet


HABITS_FILE = "habits.enc"


class HabitTracker:
    """
    Habit tracking system with streaks and integration with Philosophy Corner.
    """
    
    def __init__(self, cipher):
        """Initialize habit tracker with encryption cipher."""
        self.cipher = cipher
        self.habits = self._load_habits()
    
    def _load_habits(self):
        """Load and decrypt habits."""
        if os.path.exists(HABITS_FILE):
            try:
                with open(HABITS_FILE, "rb") as f:
                    data = self.cipher.decrypt(f.read())
                return json.loads(data.decode())
            except Exception:
                return {}
        return {}
    
    def _save_habits(self):
        """Encrypt and save habits."""
        encrypted = self.cipher.encrypt(json.dumps(self.habits).encode())
        with open(HABITS_FILE, "wb") as f:
            f.write(encrypted)
        os.chmod(HABITS_FILE, 0o600)  # Secure permissions
    
    def add_habit(self, name):
        """
        Add a new habit to track.
        
        Args:
            name (str): Habit name
            
        Returns:
            str: Confirmation message
        """
        if name.lower() in self.habits:
            return f"ℹ️ Habit '{name}' already exists"
        
        self.habits[name.lower()] = {
            "name": name,
            "created": datetime.now().strftime("%Y-%m-%d"),
            "completions": [],
            "current_streak": 0,
            "longest_streak": 0
        }
        self._save_habits()
        return f"✅ Habit '{name}' added. Track it with: habit check {name}"
    
    def check_habit(self, name):
        """
        Mark habit as completed for today.
        
        Args:
            name (str): Habit name
            
        Returns:
            str: Confirmation with streak info
        """
        habit = self.habits.get(name.lower())
        if not habit:
            return f"❌ Habit '{name}' not found. Add it first with: habit add {name}"
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Check if already completed today
        if habit["completions"] and habit["completions"][-1] == today:
            return f"✅ Habit '{name}' already completed today!"
        
        # Add completion
        habit["completions"].append(today)
        
        # Update streak
        self._calculate_streak(habit)
        self._save_habits()
        
        streak = habit["current_streak"]
        emoji = "🔥" if streak >= 7 else "⭐" if streak >= 3 else "✨"
        
        return f"""{emoji} Habit '{name}' completed!
Current streak: {streak} day(s)
Longest streak: {habit['longest_streak']} day(s)"""
    
    def _calculate_streak(self, habit):
        """Calculate current and longest streaks."""
        if not habit["completions"]:
            habit["current_streak"] = 0
            habit["longest_streak"] = 0
            return
        
        completions = sorted([datetime.strptime(d, "%Y-%m-%d") for d in habit["completions"]])
        
        # Calculate current streak
        current_streak = 1
        for i in range(len(completions) - 1, 0, -1):
            diff = (completions[i] - completions[i-1]).days
            if diff == 1:
                current_streak += 1
            elif diff > 1:
                break
        
        habit["current_streak"] = current_streak
        
        # Calculate longest streak
        longest = 1
        temp_streak = 1
        for i in range(1, len(completions)):
            diff = (completions[i] - completions[i-1]).days
            if diff == 1:
                temp_streak += 1
                longest = max(longest, temp_streak)
            else:
                temp_streak = 1
        
        habit["longest_streak"] = max(longest, current_streak)
    
    def list_habits(self):
        """
        List all habits with current streaks.
        
        Returns:
            str: Habit list
        """
        if not self.habits:
            return "📊 No habits tracked yet. Add one with: habit add <name>"
        
        result = "📊 **Your Habits**\n" + "=" * 50 + "\n"
        
        for habit in sorted(self.habits.values(), key=lambda x: x["current_streak"], reverse=True):
            name = habit["name"]
            streak = habit["current_streak"]
            longest = habit["longest_streak"]
            total = len(habit["completions"])
            
            # Check if completed today
            today = datetime.now().strftime("%Y-%m-%d")
            today_status = "✓" if habit["completions"] and habit["completions"][-1] == today else "☐"
            
            emoji = "🔥" if streak >= 7 else "⭐" if streak >= 3 else "✨"
            result += f"\n{today_status} {emoji} **{name}**"
            result += f"\n  Current: {streak} days | Longest: {longest} days | Total: {total}\n"
        
        return result
    
    def get_stats(self):
        """
        Get overall habit statistics.
        
        Returns:
            dict: Statistics for daily briefing
        """
        if not self.habits:
            return {"total_habits": 0, "active_streaks": 0, "best_streak": 0}
        
        active_streaks = len([h for h in self.habits.values() if h["current_streak"] > 0])
        best_streak = max([h["longest_streak"] for h in self.habits.values()], default=0)
        
        return {
            "total_habits": len(self.habits),
            "active_streaks": active_streaks,
            "best_streak": best_streak
        }
    
    def weekly_review(self):
        """
        Generate weekly habit review.
        
        Returns:
            str: Weekly review
        """
        if not self.habits:
            return "📊 No habits to review yet"
        
        week_ago = datetime.now() - timedelta(days=7)
        
        result = "📊 **Weekly Habit Review** (Last 7 Days)\n" + "=" * 50 + "\n"
        
        for habit in sorted(self.habits.values(), key=lambda x: x["name"]):
            name = habit["name"]
            week_completions = [
                d for d in habit["completions"]
                if datetime.strptime(d, "%Y-%m-%d") >= week_ago
            ]
            
            completion_rate = (len(week_completions) / 7) * 100
            emoji = "🏆" if completion_rate >= 80 else "👍" if completion_rate >= 50 else "💪"
            
            result += f"\n{emoji} {name}: {len(week_completions)}/7 days ({completion_rate:.0f}%)"
        
        return result
    
    def log_habit(self, name):
        """
        Alias for check_habit() for web API compatibility.
        
        Args:
            name (str): Habit name
            
        Returns:
            str: Confirmation with streak info
        """
        return self.check_habit(name)
    
    def get_habit_names(self):
        """
        Get list of all habit names for UI dropdowns.
        
        Returns:
            list: List of habit names
        """
        return [habit["name"] for habit in sorted(self.habits.values(), key=lambda x: x["name"])]
    
    def delete_habit(self, name):
        """
        Delete a habit.
        
        Args:
            name (str): Habit name
            
        Returns:
            str: Confirmation message
        """
        if name.lower() in self.habits:
            del self.habits[name.lower()]
            self._save_habits()
            return f"🗑️ Habit '{name}' deleted"
        else:
            return f"❌ Habit '{name}' not found"
    
    # === RETENTION & GAMIFICATION FEATURES ===
    
    def get_daily_challenge(self):
        """
        Generate a random daily challenge for user engagement.
        
        Returns:
            str: Daily challenge description
        """
        challenges = [
            "🎯 Complete ALL your habits today",
            "🔥 Maintain your longest streak",
            "⭐ Start a new habit",
            "💪 Complete at least 3 habits today",
            "🏆 Beat yesterday's habit count",
            "📖 Log a Stoic reflection after completing a habit",
            "🌅 Complete a morning ritual",
            "🌙 Complete an evening review",
            "🎨 Try a new productivity technique today",
            "🧘 Practice mindfulness for 5 minutes"
        ]
        
        # Seed with date to get same challenge all day
        today = datetime.now().strftime("%Y-%m-%d")
        random.seed(today)
        challenge = random.choice(challenges)
        random.seed()  # Reset seed
        
        return f"📅 Daily Challenge: {challenge}"
    
    def get_total_streak_days(self):
        """
        Get total streak days across all habits.
        
        Returns:
            int: Total active streak days
        """
        total = 0
        for habit in self.habits.values():
            total += habit.get("current_streak", 0)
        return total
    
    def get_achievements(self):
        """
        Check and return earned achievements for gamification.
        
        Returns:
            str: List of earned achievements
        """
        achievements = []
        
        # Count habits and streaks
        habit_count = len(self.habits)
        total_streaks = self.get_total_streak_days()
        total_completions = sum(len(h.get("completions", [])) for h in self.habits.values())
        best_streak = max((h.get("longest_streak", 0) for h in self.habits.values()), default=0)
        
        # Achievement criteria
        if habit_count >= 1:
            achievements.append("🎖️ First Steps - Created your first habit")
        if habit_count >= 5:
            achievements.append("🏅 Habit Builder - Created 5+ habits")
        if habit_count >= 10:
            achievements.append("🏆 Habit Master - Created 10+ habits")
        
        if best_streak >= 7:
            achievements.append("🔥 Week Warrior - 7+ day streak")
        if best_streak >= 30:
            achievements.append("⭐ Month Master - 30+ day streak")
        if best_streak >= 100:
            achievements.append("💎 Century Club - 100+ day streak")
        
        if total_completions >= 50:
            achievements.append("💪 Dedication - 50+ total completions")
        if total_completions >= 200:
            achievements.append("🚀 Unstoppable - 200+ total completions")
        
        if total_streaks >= 30:
            achievements.append("🌟 Streak Collector - 30+ combined active streaks")
        
        if not achievements:
            return "🎯 No achievements yet - keep building habits!"
        
        return "🏆 Achievements:\n" + "\n".join(f"  {a}" for a in achievements)
    
    def get_onboarding_progress(self):
        """
        Track onboarding completion for new users.
        
        Returns:
            dict: Onboarding progress with steps
        """
        steps = {
            "created_habit": len(self.habits) > 0,
            "completed_habit": any(len(h.get("completions", [])) > 0 for h in self.habits.values()),
            "week_streak": any(h.get("current_streak", 0) >= 7 for h in self.habits.values()),
            "multiple_habits": len(self.habits) >= 3
        }
        
        completed = sum(steps.values())
        total = len(steps)
        
        return {
            "steps": steps,
            "completed": completed,
            "total": total,
            "percentage": (completed / total) * 100 if total > 0 else 0
        }
    
    def log_challenge_completion(self, challenge_text: str):
        """
        Log that user completed a daily challenge (for analytics).
        
        Args:
            challenge_text: Description of completed challenge
            
        Returns:
            str: Confirmation message
        """
        # Store challenge completions in a separate tracking dict
        if not hasattr(self, 'challenge_log'):
            self.challenge_log = []
        
        today = datetime.now().strftime("%Y-%m-%d")
        self.challenge_log.append({
            "date": today,
            "challenge": challenge_text
        })
        
        # Keep only last 30 days
        self.challenge_log = self.challenge_log[-30:]
        
        return f"🎉 Challenge completed! Great work!"
    
    # === PHASE 2: BRIEFING INTEGRATION ===
    
    def get_briefing_summary(self):
        """
        Get motivational habit summary for Daily Briefing (Phase 2).
        
        Returns:
            dict: Summary with streaks, motivation, and pending habits
        """
        if not self.habits:
            return {
                "message": "💪 Start building habits today!",
                "pending_count": 0,
                "top_streak": 0,
                "motivation": "Create your first habit to begin your journey."
            }
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Find habits not completed today
        pending_habits = []
        completed_today = []
        top_streak = 0
        
        for habit in self.habits.values():
            streak = habit.get("current_streak", 0)
            top_streak = max(top_streak, streak)
            
            is_done = habit["completions"] and habit["completions"][-1] == today
            
            if is_done:
                completed_today.append(habit["name"])
            else:
                pending_habits.append((habit["name"], streak))
        
        # Generate motivational message based on streaks
        motivation = self._get_motivation_message(top_streak, len(completed_today), len(pending_habits))
        
        return {
            "message": motivation,
            "pending_count": len(pending_habits),
            "pending_habits": [name for name, _ in sorted(pending_habits, key=lambda x: x[1], reverse=True)[:3]],
            "completed_count": len(completed_today),
            "top_streak": top_streak,
            "motivation": motivation
        }
    
    def _get_motivation_message(self, top_streak, completed_count, pending_count):
        """
        Generate motivational message based on habit performance.
        
        Args:
            top_streak (int): Longest current streak
            completed_count (int): Habits completed today
            pending_count (int): Habits pending today
            
        Returns:
            str: Motivational message
        """
        if completed_count == 0 and pending_count > 0:
            if top_streak >= 7:
                return f"🔥 Don't break your {top_streak}-day streak! Complete your habits today."
            else:
                return f"💪 {pending_count} habit{'s' if pending_count > 1 else ''} waiting - start now!"
        
        elif completed_count > 0 and pending_count > 0:
            return f"⭐ Great start! {completed_count} done, {pending_count} to go. Keep it up!"
        
        elif completed_count > 0 and pending_count == 0:
            return f"🎉 All habits completed! {top_streak}-day streak maintained. Excellent work!"
        
        else:
            return "✨ Ready to build some positive habits?"
