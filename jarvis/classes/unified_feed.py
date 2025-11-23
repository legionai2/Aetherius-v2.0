"""
Unified Feed Aggregator - Combine updates from all modules into timeline.
"""

from datetime import datetime
import json


class UnifiedFeedAggregator:
    """
    Aggregates updates from all Atherius modules into a unified timeline.
    """
    
    def __init__(self):
        """Initialize feed aggregator."""
        self.feed_items = []
        self.filters = {
            'category': None,
            'priority': None,
            'date_from': None
        }
    
    def add_item(self, category, title, description, priority="normal", metadata=None):
        """
        Add item to unified feed.
        
        Args:
            category (str): Item category (task, habit, weather, notification, etc.)
            title (str): Item title
            description (str): Item description
            priority (str): Priority level (low, normal, high)
            metadata (dict): Additional metadata
            
        Returns:
            str: Confirmation message
        """
        timestamp = datetime.now().isoformat()
        item = {
            'id': len(self.feed_items) + 1,
            'timestamp': timestamp,
            'category': category,
            'title': title,
            'description': description,
            'priority': priority,
            'metadata': metadata or {}
        }
        self.feed_items.insert(0, item)  # Newest first
        
        # Keep only last 100 items
        if len(self.feed_items) > 100:
            self.feed_items = self.feed_items[:100]
        
        return f"Added {category} item to feed"
    
    def filter_feed(self, category=None, priority=None, limit=20):
        """
        Filter and retrieve feed items.
        
        Args:
            category (str): Filter by category
            priority (str): Filter by priority
            limit (int): Maximum items to return
            
        Returns:
            list: Filtered feed items
        """
        filtered = self.feed_items
        
        if category:
            filtered = [item for item in filtered if item['category'] == category]
        
        if priority:
            filtered = [item for item in filtered if item['priority'] == priority]
        
        return filtered[:limit]
    
    def get_recent_feed(self, limit=20):
        """
        Get most recent feed items.
        
        Args:
            limit (int): Maximum items to return
            
        Returns:
            list: Recent feed items
        """
        return self.feed_items[:limit]
    
    def clear_feed(self):
        """
        Clear all feed items.
        
        Returns:
            str: Confirmation message
        """
        count = len(self.feed_items)
        self.feed_items = []
        return f"Cleared {count} items from feed"
    
    def export_feed(self, filename="feed_export.json"):
        """
        Export feed to JSON file.
        
        Args:
            filename (str): Output filename
            
        Returns:
            str: Confirmation message
        """
        with open(filename, 'w') as f:
            json.dump(self.feed_items, f, indent=2)
        return f"Feed exported to {filename}"
    
    def filter_by_source(self, source):
        """
        Filter feed by source (alias for category filter).
        
        Args:
            source (str): Source/category to filter by
            
        Returns:
            list: Filtered items
        """
        return self.filter_feed(category=source)
    
    def sort_by_time(self, ascending=False):
        """
        Sort feed by timestamp.
        
        Args:
            ascending (bool): Sort ascending if True, descending if False
            
        Returns:
            list: Sorted feed items
        """
        sorted_items = sorted(
            self.feed_items,
            key=lambda x: x['timestamp'],
            reverse=not ascending
        )
        return sorted_items
    
    def get_items(self):
        """
        Get all feed items.
        
        Returns:
            list: All feed items
        """
        return self.feed_items
    
    def get_feed(self, source=None, priority=None, limit=20):
        """
        Alias for filter_feed() - get filtered feed.
        
        Args:
            source (str): Filter by source/category
            priority (str): Filter by priority
            limit (int): Maximum items to return
            
        Returns:
            list: Filtered feed items
        """
        return self.filter_feed(category=source, priority=priority, limit=limit)
