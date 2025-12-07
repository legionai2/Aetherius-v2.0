"""
Web Searcher - DuckDuckGo search with top results (no API key required).
"""

import requests
from functools import lru_cache
from urllib.parse import quote_plus


class WebSearcher:
    """
    Web search using DuckDuckGo Instant Answer API (free, no key required).
    """
    
    def __init__(self, offline_mode=False):
        """Initialize web searcher."""
        self.offline_mode = offline_mode
        self.api_url = "https://api.duckduckgo.com/"
        self.html_search_url = "https://html.duckduckgo.com/html/"
        self._cache = {}
        self._cache_hits = 0
        self._cache_misses = 0
    
    def search(self, query, num_results=3):
        """
        Search the web using DuckDuckGo.
        
        Args:
            query (str): Search query
            num_results (int): Number of results to return (max 10)
            
        Returns:
            str: Search results
        """
        if self.offline_mode:
            return "🔍 Offline Mode: Web search unavailable"
        
        try:
            # Use DuckDuckGo Instant Answer API
            params = {
                "q": query,
                "format": "json",
                "no_html": 1,
                "skip_disambig": 1
            }
            
            response = requests.get(self.api_url, params=params, timeout=10)
            if response.status_code != 200:
                return f"❌ Search error: HTTP {response.status_code}"
            
            data = response.json()
            
            result = f"🔍 **Search Results for:** {query}\n" + "=" * 50 + "\n"
            
            # Try Abstract (main result)
            if data.get("Abstract"):
                result += f"\n📌 **Top Result:**\n{data['Abstract']}\n"
                if data.get("AbstractURL"):
                    result += f"🔗 {data['AbstractURL']}\n"
            
            # Try Related Topics
            if data.get("RelatedTopics"):
                result += "\n📚 **Related Topics:**\n"
                count = 0
                for topic in data["RelatedTopics"][:num_results]:
                    if isinstance(topic, dict) and "Text" in topic:
                        result += f"\n• {topic.get('Text', 'No description')}\n"
                        if topic.get("FirstURL"):
                            result += f"  🔗 {topic['FirstURL']}\n"
                        count += 1
                        if count >= num_results:
                            break
            
            # If no results found
            if not data.get("Abstract") and not data.get("RelatedTopics"):
                result += f"\n💡 No instant results found for '{query}'"
                result += f"\n🌐 Try: https://duckduckgo.com/?q={quote_plus(query)}"
            
            return result
            
        except requests.exceptions.Timeout:
            return "⏱️ Search timed out. Please try again."
        except requests.exceptions.RequestException as e:
            return f"❌ Network error: {str(e)}"
        except Exception as e:
            return f"❌ Search error: {str(e)}"
    
    def quick_search(self, query):
        """
        Quick search with concise results.
        
        Args:
            query (str): Search query
            
        Returns:
            str: Concise results
        """
        if self.offline_mode:
            return "🔍 Offline Mode: Web search unavailable"
        
        try:
            params = {"q": query, "format": "json"}
            response = requests.get(self.api_url, params=params, timeout=10)
            data = response.json()
            
            if data.get("AbstractText"):
                result = f"🔍 {query}:\n{data['AbstractText']}"
                if data.get("AbstractURL"):
                    result += f"\n🔗 {data['AbstractURL']}"
                return result
            elif data.get("RelatedTopics") and len(data["RelatedTopics"]) > 0:
                topic = data["RelatedTopics"][0]
                if isinstance(topic, dict) and "Text" in topic:
                    return f"🔍 {topic['Text']}"
            
            return f"💡 No quick answer found. Try: https://duckduckgo.com/?q={quote_plus(query)}"
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
