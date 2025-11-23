"""
Adaptive User Refinement Agent (AURA)

Context-aware enhancement layer that learns user preferences and provides
intelligent refinements to responses based on conversation history.
"""

import random
from .philosophy import PhilosophyCorner


class AURA:
    """
    Adaptive User Refinement Agent (AURA)
    
    Context-aware enhancement layer that learns user preferences and provides
    intelligent refinements to responses based on conversation history.
    """
    
    def __init__(self):
        """Initialize AURA with empty context and default preferences."""
        self.context_history = []  # Tracks last 10 user inputs for context
        self.user_preferences = {  # Learned over time
            'theme': 'stoic',  # Default
            'music': None
        }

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
            elif 'electronic' in lower_input:
                self.user_preferences['music'] = 'electronic'
            # Add more parsers as needed
        if 'stoic' in lower_input or 'philosophy' in lower_input:
            self.user_preferences['theme'] = 'stoic'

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
