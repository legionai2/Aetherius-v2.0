"""
Adaptive User Refinement Agent (AURA)

Context-aware enhancement layer that learns user preferences and provides
intelligent refinements to responses based on conversation history.
Now with persistent SQLite storage for cross-session memory.
"""

import os
import json
import random
from .philosophy import PhilosophyCorner
from ..logger import get_logger

logger = get_logger(__name__)


def _get_storage_manager():
    """Lazy import to avoid circular dependencies."""
    try:
        from .storage import StorageManager
        os.makedirs("data", exist_ok=True)
        return StorageManager("data/aetherius.db")
    except Exception:
        return None


class AURA:
    """
    Adaptive User Refinement Agent (AURA)
    
    Context-aware enhancement layer that learns user preferences and provides
    intelligent refinements to responses based on conversation history.
    Now with persistent SQLite storage for cross-session memory.
    """
    
    def __init__(self, persist: bool = True):
        """
        Initialize AURA with empty context and default preferences.
        
        Args:
            persist: Whether to persist preferences to SQLite (default: True)
        """
        self.context_history = []  # Tracks last 10 user inputs for context
        self.persist = persist
        self._storage = None
        
        # Load persisted preferences or use defaults
        self.user_preferences = self._load_preferences()

    def _load_preferences(self) -> dict:
        """Load preferences from persistent storage or return defaults."""
        defaults = {
            'theme': 'stoic',
            'music': None,
            'username': os.getenv("AETHERIUS_USERNAME", "User"),
            'formality': os.getenv("AETHERIUS_FORMALITY", "balanced"),
            'location': os.getenv("AETHERIUS_LOCATION", "")
        }
        
        if not self.persist:
            return defaults
        
        try:
            storage = _get_storage_manager()
            if storage:
                self._storage = storage
                stored = storage.get_all_preferences()
                if stored:
                    defaults.update(stored)
        except Exception as e:
            logger.debug(f"[AURA] Failed to load preferences: {e}")
        
        return defaults
    
    def _save_preference(self, key: str, value: str):
        """Persist a preference to SQLite."""
        if not self.persist:
            return
        
        try:
            if self._storage is None:
                self._storage = _get_storage_manager()
            if self._storage:
                self._storage.set_preference(key, value)
        except Exception as e:
            logger.debug(f"[AURA] Failed to save preference {key}: {e}")
    
    def set_username(self, name: str) -> str:
        """
        Set the user's name for personalized addressing.
        
        Args:
            name: User's preferred name
            
        Returns:
            Confirmation message
        """
        self.user_preferences['username'] = name
        self._save_preference('username', name)
        return f"Got it—I'll call you {name} from now on."
    
    def get_username(self) -> str:
        """Get the user's configured name."""
        return self.user_preferences.get('username', 'User')
    
    def set_formality(self, level: str) -> str:
        """
        Set conversation formality level.
        
        Args:
            level: casual, balanced, or formal
            
        Returns:
            Confirmation message
        """
        valid = ['casual', 'balanced', 'formal']
        level = level.lower()
        if level not in valid:
            return f"Choose from: {', '.join(valid)}"
        
        self.user_preferences['formality'] = level
        self._save_preference('formality', level)
        
        responses = {
            'casual': "Alright, keeping it casual!",
            'balanced': "Understood. Balanced tone it is.",
            'formal': "Very well. I shall maintain appropriate formality."
        }
        return responses[level]
    
    def add_context(self, user_input):
        """
        Add user input to context history and learn preferences.
        
        Maintains a rolling window of the last 10 inputs and dynamically
        learns user preferences from conversation patterns.
        
        Args:
            user_input (str): User's message to add to context
        """
        self.context_history.append(user_input)
        if len(self.context_history) > 10:
            self.context_history.pop(0)
        
        # Learn preferences dynamically
        lower_input = user_input.lower()
        if 'music' in lower_input:
            if 'ambient' in lower_input:
                self.user_preferences['music'] = 'ambient'
                self._save_preference('music', 'ambient')
            elif 'electronic' in lower_input:
                self.user_preferences['music'] = 'electronic'
                self._save_preference('music', 'electronic')
        if 'stoic' in lower_input or 'philosophy' in lower_input:
            self.user_preferences['theme'] = 'stoic'
            self._save_preference('theme', 'stoic')

    def suggest_refinement(self, base_output, task_type):
        """
        Enhance response with context-aware refinements.
        
        Analyzes conversation history and learned preferences to add
        relevant insights, tips, or suggestions to the base output.
        
        Args:
            base_output (str): Original response text
            task_type (str): Type of task/response being refined
            
        Returns:
            str: Enhanced output with refinement appended
        """
        refinement = ""
        
        # Context-based refinements
        if "philosophy" in task_type.lower() or "stoic" in self.user_preferences['theme']:
            pc = PhilosophyCorner()  # Integrate with PhilosophyCorner
            theme = random.choice(['control', 'reaction', 'anxiety'])  # Or detect from history
            quote = pc.get_quote(theme=theme)
            if quote != {"author": "Unknown", "quote": "No quotes found for this theme.", "theme": "none"}:
                refinement = f"\nAURA's insight: {quote['quote']} — {quote['author']}"
            else:
                refinement = "\nAURA's insight: Reflect on what you can control today."
        
        elif "code" in task_type.lower() or any("code" in hist.lower() for hist in self.context_history):
            refinement = "\nAURA suggests: Optimize with list comprehensions if looping over data."
        
        elif self.user_preferences.get('music'):
            refinement = f"\nAURA tip: Enhance your focus with {self.user_preferences['music']} tracks."
        
        # General fallback based on history
        if not refinement and self.context_history:
            last_input = self.context_history[-1].lower()
            if 'daily' in last_input:
                refinement = "\nAURA nudge: Tie this into your memento mori ritual for balance."
        
        return base_output + refinement if refinement else base_output
    
    def add_message(self, role, content):
        """
        Add message to conversation history.
        
        Args:
            role (str): Message role (user, assistant)
            content (str): Message content
            
        Returns:
            str: Confirmation
        """
        self.context_history.append(f"{role}: {content}")
        if len(self.context_history) > 20:
            self.context_history.pop(0)
        return "Message added to conversation thread"
    
    def set_personality(self, personality_type):
        """
        Set AURA personality mode.
        
        Args:
            personality_type (str): Personality (assistant, mentor, friend)
            
        Returns:
            str: Confirmation
        """
        valid_types = ['assistant', 'mentor', 'friend']
        if personality_type.lower() in valid_types:
            self.user_preferences['personality'] = personality_type.lower()
            return f"AURA personality set to {personality_type}"
        return f"Invalid personality. Choose from: {', '.join(valid_types)}"
    
    def quick_action(self, action_name):
        """
        Execute a saved quick action.
        
        Args:
            action_name (str): Action name
            
        Returns:
            str: Action result or message
        """
        if action_name in self.context_history:
            return f"Executing quick action: {action_name}"
        return f"Quick action '{action_name}' not found. Save it first with 'save quick action'."
    
    def get_current_context(self):
        """
        Get current context summary.
        
        Returns:
            dict: Context data
        """
        return {
            'history_length': len(self.context_history),
            'preferences': self.user_preferences,
            'task_type': 'general'
        }
    
    def get_insight(self):
        """
        Get a Stoic insight or wisdom quote.
        
        Returns:
            str: Philosophical wisdom quote
        """
        pc = PhilosophyCorner()
        themes = ['control', 'reaction', 'anxiety', 'death', 'virtue']
        theme = random.choice(themes)
        quote = pc.get_quote(theme=theme)
        
        if quote and quote.get('quote') != "No quotes found for this theme.":
            return f"💭 {quote['quote']} — {quote['author']}"
        
        # Fallback Stoic wisdom
        fallback_quotes = [
            "The obstacle is the way. — Marcus Aurelius",
            "It's not what happens to you, but how you react to it that matters. — Epictetus",
            "Wealth consists not in having great possessions, but in having few wants. — Epictetus",
            "He who fears death will never do anything worth of a man who is alive. — Seneca",
            "The best revenge is not to be like your enemy. — Marcus Aurelius"
        ]
        return "💭 " + random.choice(fallback_quotes)
    
    def get_layout_suggestions(self, tasks=None, habits=None, user_history=None):
        """
        Suggest UI layout based on user behavior patterns (Phase 3: UI Enhancement).
        
        Analyzes task priorities, habit streaks, and usage patterns to suggest
        which UI elements should be pinned or highlighted.
        
        Args:
            tasks: List of task dicts with priority/completion data
            habits: List of habit dicts with streak data
            user_history: List of recent user actions
            
        Returns:
            list: Layout suggestions for frontend
        """
        suggestions = []
        
        # Analyze tasks - pin high priority incomplete tasks
        if tasks:
            high_priority = [t for t in tasks if t.get('priority') == 'high' and not t.get('completed')]
            if high_priority:
                suggestions.append({
                    'selector': '.task-list, #tasks',
                    'action': 'pin',
                    'priority': 1,
                    'reason': f'{len(high_priority)} high-priority tasks need attention'
                })
        
        # Analyze habits - highlight habits with active streaks
        if habits:
            active_streaks = [h for h in habits if h.get('streak', 0) > 3]
            if active_streaks:
                suggestions.append({
                    'selector': '.habits-panel, #habits',
                    'action': 'highlight',
                    'priority': 2,
                    'reason': 'Keep your streaks going!'
                })
        
        # Analyze context history for patterns
        if self.context_history:
            recent = ' '.join(self.context_history[-5:]).lower()
            
            # If user frequently asks about weather
            if recent.count('weather') > 1:
                suggestions.append({
                    'selector': '.weather-widget, #weather',
                    'action': 'pin',
                    'priority': 3,
                    'reason': 'Weather seems important to you'
                })
            
            # If user focuses on productivity
            if any(word in recent for word in ['task', 'todo', 'work', 'deadline']):
                suggestions.append({
                    'selector': '.timer-widget, #pomodoro',
                    'action': 'pin',
                    'priority': 4,
                    'reason': 'Stay focused with Pomodoro'
                })
            
            # If user is philosophical
            if any(word in recent for word in ['stoic', 'philosophy', 'quote', 'wisdom']):
                suggestions.append({
                    'selector': '.philosophy-widget, #quotes',
                    'action': 'highlight',
                    'priority': 5,
                    'reason': 'Daily wisdom awaits'
                })
        
        # Default suggestion if none triggered
        if not suggestions:
            suggestions.append({
                'selector': '.dashboard-main',
                'action': 'none',
                'priority': 0,
                'reason': 'Explore Aetherius features!'
            })
        
        # Sort by priority
        suggestions.sort(key=lambda x: x.get('priority', 99))
        
        return suggestions


    # === CHAIN TESTING FOR STABILITY ===
    
    def run_chain(self, steps: list, mock_mode: bool = True) -> dict:
        """
        Execute multi-step workflow with error recovery.
        
        Args:
            steps: List of step dicts with 'action' and 'params'
            mock_mode: Use mocks for offline testing (default: True)
            
        Returns:
            dict: Chain execution results with status per step
        """
        results = {"steps": [], "success": True, "recovered": []}
        
        for i, step in enumerate(steps):
            try:
                action = step.get("action", "unknown")
                params = step.get("params", {})
                
                if mock_mode:
                    result = self._mock_step(action, params)
                else:
                    result = self._execute_step(action, params)
                
                results["steps"].append({"step": i, "action": action, "status": "ok", "result": result})
            except Exception as e:
                results["steps"].append({"step": i, "action": action, "status": "error", "error": str(e)})
                recovery = self._recover_step(action, str(e))
                results["recovered"].append({"step": i, "recovery": recovery})
                results["success"] = False
        
        return results
    
    def _mock_step(self, action: str, params: dict) -> str:
        """Mock step execution for offline testing."""
        mocks = {
            "set_preference": f"Preference set: {params}",
            "add_context": "Context added",
            "get_insight": self.get_insight(),
            "suggest": self.suggest_refinement("test", "general")
        }
        return mocks.get(action, f"Mock executed: {action}")
    
    def _execute_step(self, action: str, params: dict) -> str:
        """Execute real step (online mode)."""
        actions = {
            "set_preference": lambda: self._save_preference(params.get("key"), params.get("value")),
            "add_context": lambda: self.add_context(params.get("input", "")),
        }
        return actions.get(action, lambda: "Unknown action")()
    
    def _recover_step(self, action: str, error: str) -> str:
        """Attempt recovery from failed step."""
        return f"Recovered from {action}: using fallback"


# Aether is the shorthand alias for AURA
Aether = AURA
