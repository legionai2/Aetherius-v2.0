"""
Sample Conversations and Prompts
Provides "Try This" examples for new users
"""

import json
import random
from typing import Dict, List, Optional


class SamplesManager:
    """Manages sample commands and conversation starters"""
    
    def __init__(self, samples_file: str = "samples.json"):
        """
        Initialize samples manager.
        
        Args:
            samples_file: JSON file with sample commands
        """
        self.samples_file = samples_file
        self.samples = self.load_samples()
    
    def load_samples(self) -> Dict[str, List[str]]:
        """Load samples from file or use defaults"""
        try:
            with open(self.samples_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Default samples organized by category
            defaults = {
                "philosophy": [
                    "quote",
                    "prompt",
                    "log Today I practiced patience",
                    "ritual morning"
                ],
                "productivity": [
                    "task add Buy groceries",
                    "note Remember to call mom",
                    "habit add Morning exercise",
                    "timer 25"
                ],
                "creativity": [
                    "curiosity whatif",
                    "music generate calm",
                    "curiosity experiment"
                ],
                "information": [
                    "weather",
                    "weather forecast",
                    "briefing"
                ],
                "ai_features": [
                    "Tell me about Stoic philosophy",
                    "How can I be more productive?",
                    "What's the meaning of virtue?",
                    "Explain Marcus Aurelius's teachings"
                ],
                "advanced": [
                    "vpn status",
                    "analytics stats",
                    "backup local",
                    "profile show"
                ],
                "gamification": [
                    "challenge daily",
                    "achievements",
                    "habit list"
                ]
            }
            self.save_samples(defaults)
            return defaults
    
    def save_samples(self, samples: Dict[str, List[str]]) -> None:
        """Save samples to file"""
        with open(self.samples_file, 'w') as f:
            json.dump(samples, f, indent=2)
    
    def get_random(self, category: Optional[str] = None) -> str:
        """
        Get random sample command.
        
        Args:
            category: Specific category or None for any
            
        Returns:
            str: Sample command
        """
        if category and category in self.samples:
            return random.choice(self.samples[category])
        
        # Random from all categories
        all_samples = []
        for cmds in self.samples.values():
            all_samples.extend(cmds)
        
        return random.choice(all_samples) if all_samples else "quote"
    
    def get_category_samples(self, category: str, limit: int = 5) -> List[str]:
        """
        Get multiple samples from a category.
        
        Args:
            category: Category name
            limit: Max number to return
            
        Returns:
            list: Sample commands
        """
        if category not in self.samples:
            return []
        
        samples = self.samples[category]
        return random.sample(samples, min(limit, len(samples)))
    
    def get_all_categories(self) -> List[str]:
        """Get list of all available categories"""
        return list(self.samples.keys())
    
    def get_onboarding_tour(self) -> List[Dict[str, str]]:
        """
        Get structured onboarding tour steps.
        
        Returns:
            list: Tour steps with title, command, and description
        """
        tour = [
            {
                "step": 1,
                "title": "Get Inspired",
                "command": "quote",
                "description": "Get a random Stoic quote from ancient philosophers"
            },
            {
                "step": 2,
                "title": "Add a Task",
                "command": "task add Buy groceries",
                "description": "Create your first task with priority support"
            },
            {
                "step": 3,
                "title": "Check the Weather",
                "command": "weather",
                "description": "Get current weather and 7-day forecast"
            },
            {
                "step": 4,
                "title": "Start a Habit",
                "command": "habit add Morning meditation",
                "description": "Track daily habits with streak counting"
            },
            {
                "step": 5,
                "title": "Spark Curiosity",
                "command": "curiosity",
                "description": "Get a creative philosophical prompt"
            },
            {
                "step": 6,
                "title": "Chat with AI",
                "command": "What makes a good life according to Stoics?",
                "description": "Ask anything - Atherius uses Grok AI"
            }
        ]
        return tour
    
    def add_custom_sample(self, category: str, command: str) -> str:
        """
        Add custom sample command.
        
        Args:
            category: Category to add to
            command: Command text
            
        Returns:
            str: Confirmation message
        """
        if category not in self.samples:
            self.samples[category] = []
        
        if command not in self.samples[category]:
            self.samples[category].append(command)
            self.save_samples(self.samples)
            return f"✅ Added '{command}' to {category} samples"
        else:
            return f"⚠️ Sample already exists in {category}"
