"""
Memory Search - Semantic search over conversation history.
"""

import json
from datetime import datetime


class MemorySearch:
    """
    Search conversation history with keyword matching and context retrieval.
    """
    
    def __init__(self, load_memory_func):
        """
        Initialize memory search.
        
        Args:
            load_memory_func: Reference to load_memory function from utils
        """
        self.load_memory = load_memory_func
    
    def search_conversations(self, keyword, limit=5):
        """
        Search conversation history for keyword.
        
        Args:
            keyword (str): Search term
            limit (int): Max results to return
            
        Returns:
            str: Search results
        """
        try:
            memory = self.load_memory()
            history = memory.get("history", [])
            
            if not history:
                return "🔍 No conversation history yet"
            
            # Search for keyword in queries and replies
            matches = []
            for entry in history:
                query = entry.get("query", "").lower()
                reply = entry.get("reply", "").lower()
                
                if keyword.lower() in query or keyword.lower() in reply:
                    matches.append(entry)
            
            if not matches:
                return f"🔍 No conversations found matching '{keyword}'"
            
            # Limit results
            matches = matches[-limit:][::-1]  # Last N matches, reversed
            
            result = f"🔍 Found {len(matches)} conversation(s) mentioning '{keyword}':\n" + "=" * 50 + "\n"
            
            for entry in matches:
                time_str = entry.get("time", "Unknown time")
                query = entry.get("query", "")
                reply = entry.get("reply", "")
                
                # Truncate long replies
                reply_preview = reply[:200] + "..." if len(reply) > 200 else reply
                
                result += f"\n📅 {time_str}\n"
                result += f"You: {query}\n"
                result += f"JARVIS: {reply_preview}\n"
            
            return result
            
        except Exception as e:
            return f"❌ Search error: {str(e)}"
    
    def recent_conversations(self, limit=5):
        """
        Show recent conversations.
        
        Args:
            limit (int): Number of conversations to show
            
        Returns:
            str: Recent conversations
        """
        try:
            memory = self.load_memory()
            history = memory.get("history", [])
            
            if not history:
                return "🔍 No conversation history yet"
            
            recent = history[-limit:][::-1]  # Last N, reversed
            
            result = f"💬 **Recent Conversations** (showing {len(recent)} of {len(history)})\n" + "=" * 50 + "\n"
            
            for entry in recent:
                time_str = entry.get("time", "Unknown")
                query = entry.get("query", "")
                reply = entry.get("reply", "")[:150] + "..." if len(entry.get("reply", "")) > 150 else entry.get("reply", "")
                
                result += f"\n📅 {time_str}\n"
                result += f"You: {query}\n"
                result += f"JARVIS: {reply}\n"
            
            return result
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def conversation_stats(self):
        """
        Get conversation statistics.
        
        Returns:
            dict: Stats for daily briefing
        """
        try:
            memory = self.load_memory()
            history = memory.get("history", [])
            
            return {
                "total_conversations": len(history),
                "topics_discussed": len(set([h.get("query", "").split()[0] for h in history if h.get("query")]))
            }
        except Exception:
            return {"total_conversations": 0, "topics_discussed": 0}
