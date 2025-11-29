"""
Analytics Module - Usage tracking and insights.
"""

import json
from datetime import datetime
from collections import Counter


ANALYTICS_FILE = "atherius_analytics.json"


class AnalyticsModule:
    """
    Track usage patterns and generate insights.
    """
    
    def __init__(self, analytics_file=ANALYTICS_FILE):
        """Initialize analytics module."""
        self.analytics_file = analytics_file
        self.events = self._load_events()
    
    def _load_events(self):
        """Load analytics events from file."""
        try:
            with open(self.analytics_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    def log_event(self, event_type, event_data=None):
        """
        Log an analytics event.
        
        Args:
            event_type (str): Type of event (command, feature_used, error, etc.)
            event_data (dict): Event metadata
            
        Returns:
            str: Confirmation message
        """
        event = {
            'timestamp': datetime.now().isoformat(),
            'type': event_type,
            'data': event_data or {}
        }
        self.events.append(event)
        
        # Keep only last 1000 events
        if len(self.events) > 1000:
            self.events = self.events[-1000:]
        
        self._save_events()
        return "Event logged"
    
    def _save_events(self):
        """Save events to file."""
        with open(self.analytics_file, 'w') as f:
            json.dump(self.events, f, indent=2)
    
    def get_usage_stats(self):
        """
        Generate usage statistics.
        
        Returns:
            str: Formatted statistics
        """
        if not self.events:
            return "No usage data yet"
        
        total_events = len(self.events)
        event_types = Counter(e['type'] for e in self.events)
        
        stats = f"📊 Usage Statistics:\n"
        stats += f"Total Events: {total_events}\n\n"
        stats += f"Top Event Types:\n"
        for event_type, count in event_types.most_common(5):
            stats += f"  • {event_type}: {count}\n"
        
        return stats
    
    def get_insights(self):
        """
        Generate usage insights.
        
        Returns:
            str: Insights message
        """
        if len(self.events) < 10:
            return "Not enough data for insights yet"
        
        recent_events = self.events[-100:]
        event_types = Counter(e['type'] for e in recent_events)
        most_used = event_types.most_common(1)[0]
        
        insight = f"💡 Insight: You use '{most_used[0]}' most frequently ({most_used[1]} times in last 100 events)"
        return insight
    
    # === AI-DRIVEN INSIGHTS ===
    
    def set_ai_function(self, ask_grok_func):
        """
        Set the AI function for generating insights.
        
        Args:
            ask_grok_func: Function to call Grok API
        """
        self.ask_grok = ask_grok_func
    
    def generate_ai_insights(self) -> str:
        """
        Generate AI-powered insights from usage patterns.
        
        Returns:
            str: AI-generated insights
        """
        if len(self.events) < 20:
            return "📊 Not enough usage data for AI insights yet. Keep using Atherius!"
        
        if not hasattr(self, 'ask_grok'):
            # Fallback to manual insights
            return self._generate_manual_insights()
        
        # Prepare usage summary for AI
        event_types = Counter(e['type'] for e in self.events)
        top_features = event_types.most_common(10)
        total_events = len(self.events)
        
        # Create prompt for AI
        prompt = f"""Analyze this usage data and provide 3 actionable insights:
        
Total events: {total_events}
Top features used:
{chr(10).join([f'- {feat}: {count} times' for feat, count in top_features])}

Provide 3 brief insights about:
1. Most-used features
2. Potential productivity gains
3. Features they might be missing

Keep each insight to 1 sentence."""
        
        try:
            insights = self.ask_grok(prompt)
            return f"🤖 AI Insights:\n{insights}"
        except:
            return self._generate_manual_insights()
    
    def _generate_manual_insights(self) -> str:
        """Fallback manual insights when AI is unavailable"""
        event_types = Counter(e['type'] for e in self.events)
        top_3 = event_types.most_common(3)
        
        insights = ["💡 Usage Insights:"]
        
        if top_3:
            insights.append(f"1. Your top feature: '{top_3[0][0]}' ({top_3[0][1]} uses)")
        
        total_events = len(self.events)
        if total_events > 100:
            insights.append(f"2. You're a power user! {total_events} total actions logged.")
        else:
            insights.append(f"2. Keep exploring! Try more features to unlock insights.")
        
        unique_features = len(event_types)
        if unique_features < 5:
            insights.append("3. Tip: Explore more features like music, VPN, or analytics!")
        else:
            insights.append(f"3. Great exploration! You've used {unique_features} different features.")
        
        return "\n".join(insights)
    
    def get_stats(self):
        """
        Get usage statistics as list of events.
        
        Returns:
            list: List of event dictionaries with type and timestamp
        """
        # Return list of events with formatted data
        return [
            {
                'event': e['type'],
                'timestamp': e['timestamp'],
                'data': e.get('data', {})
            }
            for e in self.events
        ]
    
    def track_usage(self, feature_name):
        """
        Track feature usage (alias for log_event).
        
        Args:
            feature_name (str): Name of feature being used
            
        Returns:
            str: Confirmation message
        """
        return self.log_event('feature_used', {'feature': feature_name})
    
    def generate_report(self):
        """
        Generate analytics report combining stats and insights.
        
        Returns:
            dict: Report data
        """
        return {
            'stats': self.get_usage_stats(),
            'insights': self.get_insights(),
            'total_events': len(self.events),
            'event_types': dict(Counter(e['type'] for e in self.events).most_common(10))
        }
    
    def log_command(self, command: str, duration_ms: float = 0) -> str:
        """Log command usage with timing for v2.0 metrics."""
        return self.log_event("command", {"command": command, "duration_ms": duration_ms})
    
    def log_api_call(self, endpoint: str, tokens: int = 0) -> str:
        """Log API usage for cost tracking."""
        return self.log_event("api_call", {"endpoint": endpoint, "tokens": tokens})
    
    def get_usage_summary(self, days: int = 7) -> dict:
        """Get usage summary for specified period (v2.0 dashboard)."""
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=days)
        
        recent = [e for e in self.events 
                  if datetime.fromisoformat(e["timestamp"]) > cutoff]
        
        cmd_counts = Counter(
            e["data"].get("command", "unknown") 
            for e in recent if e["type"] == "command"
        )
        total_tokens = sum(
            e["data"].get("tokens", 0) 
            for e in recent if e["type"] == "api_call"
        )
        
        return {
            "period_days": days,
            "total_events": len(recent),
            "total_tokens": total_tokens,
            "estimated_cost": total_tokens * 0.000002,
            "top_commands": dict(cmd_counts.most_common(5))
        }
    
    def get_patterns(self) -> dict:
        """Analyze usage patterns for v2.0 dashboard."""
        if not self.events:
            return {"patterns": [], "peak_hours": []}
        
        hour_counts = Counter()
        for e in self.events[-100:]:
            try:
                hour = datetime.fromisoformat(e["timestamp"]).hour
                hour_counts[hour] += 1
            except (ValueError, KeyError):
                pass
        
        return {
            "total_events": len(self.events),
            "peak_hours": [{"hour": h, "count": c} for h, c in hour_counts.most_common(3)]
        }
