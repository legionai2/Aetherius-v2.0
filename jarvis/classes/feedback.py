"""
User Feedback Loop - Collect and analyze user feedback for improvements.
"""

import json
from datetime import datetime


FEEDBACK_FILE = "user_feedback.json"


class FeedbackLoop:
    """
    Collect user feedback and analyze patterns for continuous improvement.
    """
    
    def __init__(self, feedback_file=FEEDBACK_FILE):
        """
        Initialize feedback loop.
        
        Args:
            feedback_file (str): Feedback storage file path
        """
        self.feedback_file = feedback_file
        self.feedback_entries = self._load_feedback()
    
    def _load_feedback(self):
        """Load feedback from file or create empty list."""
        try:
            with open(self.feedback_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    def add_feedback(self, category, rating, comment="", context=None):
        """
        Add user feedback entry.
        
        Args:
            category (str): Feedback category (feature, bug, suggestion, praise)
            rating (int): Rating 1-5
            comment (str): Feedback comment
            context (dict): Additional context (feature used, error details, etc.)
            
        Returns:
            str: Confirmation message
        """
        entry = {
            'id': len(self.feedback_entries) + 1,
            'timestamp': datetime.now().isoformat(),
            'category': category,
            'rating': max(1, min(5, rating)),  # Clamp to 1-5
            'comment': comment,
            'context': context or {}
        }
        self.feedback_entries.append(entry)
        self._save_feedback()
        return f"Thank you for your feedback! Entry #{entry['id']} recorded."
    
    def _save_feedback(self):
        """Save feedback to file."""
        with open(self.feedback_file, 'w') as f:
            json.dump(self.feedback_entries, f, indent=2)
    
    def analyze(self):
        """
        Analyze feedback patterns.
        
        Returns:
            str: Analysis summary
        """
        if not self.feedback_entries:
            return "No feedback data to analyze"
        
        total = len(self.feedback_entries)
        avg_rating = sum(e['rating'] for e in self.feedback_entries) / total
        
        categories = {}
        for entry in self.feedback_entries:
            cat = entry['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        analysis = f"📊 Feedback Analysis:\n"
        analysis += f"Total Entries: {total}\n"
        analysis += f"Average Rating: {avg_rating:.2f}/5.0\n\n"
        analysis += f"Categories:\n"
        for cat, count in categories.items():
            analysis += f"  • {cat}: {count} entries\n"
        
        return analysis
    
    def get_recent_feedback(self, limit=10):
        """
        Get recent feedback entries.
        
        Args:
            limit (int): Maximum entries to return
            
        Returns:
            list: Recent feedback entries
        """
        return self.feedback_entries[-limit:]
    
    def submit_feedback(self, feature, rating, comment="", context=None):
        """
        Submit user feedback (accepts 'feature' parameter).
        
        Args:
            feature (str): Feature name (category)
            rating (int): Rating 1-5
            comment (str): Feedback comment
            context (dict): Additional context
            
        Returns:
            str: Confirmation message
        """
        return self.add_feedback(feature, rating, comment, context)
    
    def get_average_rating(self, feature=None):
        """
        Get average rating across all feedback or for specific feature.
        
        Args:
            feature (str): Optional feature name to filter by
            
        Returns:
            float: Average rating (1-5)
        """
        if not self.feedback_entries:
            return 0.0
        
        if feature:
            # Filter by feature/category
            filtered = [e for e in self.feedback_entries if e['category'] == feature]
            if not filtered:
                return 0.0
            return sum(e['rating'] for e in filtered) / len(filtered)
        
        return sum(e['rating'] for e in self.feedback_entries) / len(self.feedback_entries)
    
    def get_report(self):
        """
        Generate comprehensive feedback report (alias for generate_report).
        
        Returns:
            dict: Report with stats, ratings, categories
        """
        if not self.feedback_entries:
            return {
                'total_entries': 0,
                'average_rating': 0.0,
                'categories': {},
                'recent_feedback': []
            }
        
        categories = {}
        for entry in self.feedback_entries:
            cat = entry['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            'total_entries': len(self.feedback_entries),
            'average_rating': self.get_average_rating(),
            'categories': categories,
            'recent_feedback': self.get_recent_feedback(5)
        }
    
    def generate_report(self):
        """Alias for get_report() - generate comprehensive feedback report."""
        return self.get_report()
