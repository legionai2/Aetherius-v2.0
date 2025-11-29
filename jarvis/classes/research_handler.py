"""
Research Mode Handler for interactive curation.
Combines web search, summarization, and AURA preferences.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class ResearchQuery:
    """Represents a research request."""
    topic: str
    budget: Optional[str] = None
    constraints: List[str] = None
    sources: int = 3


class ResearchHandler:
    """
    Interactive research curation with web search and summarization.
    Integrates with AURA for personalized preferences.
    """
    
    def __init__(self, web_search_func=None, summarize_func=None, aura=None):
        self.web_search = web_search_func
        self.summarize = summarize_func
        self.aura = aura
        self.offline_mode = not web_search_func
        self.research_history: List[Dict[str, Any]] = []
    
    def parse_query(self, query: str) -> ResearchQuery:
        """Parse natural language research query."""
        topic = query
        budget = None
        
        # Extract budget if mentioned
        if "budget" in query.lower() or "$" in query:
            import re
            match = re.search(r'\$(\d+)', query)
            if match:
                budget = f"${match.group(1)}"
                topic = re.sub(r'budget\s*\$?\d+', '', query, flags=re.I).strip()
        
        return ResearchQuery(topic=topic, budget=budget)
    
    def research(self, query: str) -> Dict[str, Any]:
        """Execute research and return curated results."""
        parsed = self.parse_query(query)
        
        if self.offline_mode:
            return self._offline_research(parsed)
        
        results = {"topic": parsed.topic, "budget": parsed.budget, "sources": []}
        
        if self.web_search:
            search_results = self.web_search(parsed.topic)
            results["sources"] = search_results[:parsed.sources]
        
        if self.summarize and results["sources"]:
            results["summary"] = self.summarize(str(results["sources"]))
        
        self.research_history.append(results)
        return results
    
    def _offline_research(self, query: ResearchQuery) -> Dict[str, Any]:
        """Provide mock research results for offline mode."""
        return {
            "topic": query.topic,
            "budget": query.budget,
            "sources": [
                {"title": f"Top {query.topic} Guide", "snippet": "Comprehensive overview..."},
                {"title": f"Best {query.topic} Reviews", "snippet": "Expert recommendations..."},
            ],
            "summary": f"Research on '{query.topic}'" + (f" within {query.budget}" if query.budget else ""),
            "offline": True
        }
    
    def get_recommendations(self) -> List[str]:
        """Get personalized recommendations based on AURA prefs."""
        if self.aura:
            prefs = getattr(self.aura, 'preferences', {})
            if prefs:
                return [f"Based on your interests: {k}" for k in list(prefs.keys())[:3]]
        return ["Try 'research best laptops budget $1000'", "Research any topic with budget constraints"]
