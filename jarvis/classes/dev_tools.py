"""
AI Coding Assistance with Context-Aware Auto-Complete.
Uses Ollama for local completions with tactical strategy integration.
"""

import os
import json
from typing import Dict, Any, Optional, List
from datetime import datetime

TACTICS_PATH = "data/tactics_dataset.json"


class CodeAssistant:
    """
    AI-powered coding assistance with OODA-based strategic editing.
    Integrates tactics for bug fixes and code improvements.
    """

    STRATEGIES = {
        "bug_fix": "OODA: Observe error → Orient context → Decide fix → Act implement",
        "refactor": "Bounding overwatch: one function advances, others cover",
        "optimize": "Recon by fire: probe with profiler, observe, adjust",
        "new_feature": "Fire and maneuver: advance code while tests cover",
    }

    def __init__(self, model: str = "llama2"):
        self.model = model
        self.history: List[Dict] = []
        self.tactics = self._load_tactics()

    def _load_tactics(self) -> List[Dict]:
        """Load tactics for strategic code suggestions."""
        try:
            with open(TACTICS_PATH, 'r') as f:
                return json.load(f).get('tactics', [])
        except Exception:
            return []

    def _get_strategy(self, task_type: str) -> str:
        """Get tactical strategy for task type."""
        return self.STRATEGIES.get(task_type, self.STRATEGIES["bug_fix"])

    def _ollama_complete(self, prompt: str) -> Optional[str]:
        """Query Ollama for code completion (offline-capable)."""
        try:
            import ollama
            response = ollama.generate(model=self.model, prompt=prompt)
            return response.get('response', '')
        except Exception:
            return None

    def code_assist(self, query: str, context: str = "", task_type: str = "bug_fix") -> Dict[str, Any]:
        """
        Generate code suggestions with tactical strategy.

        Args:
            query: User's coding question or request
            context: Surrounding code context
            task_type: bug_fix, refactor, optimize, new_feature

        Returns:
            Dict with suggestion, explanation, strategy
        """
        strategy = self._get_strategy(task_type)

        prompt = f"""You are a coding assistant using tactical methodology.
Strategy: {strategy}

Context:
{context[:500] if context else 'No context provided'}

Query: {query}

Provide:
1. Code suggestion (concise, working code)
2. Brief explanation
3. Next tactical step"""

        ollama_response = self._ollama_complete(prompt)

        if ollama_response:
            result = {
                "suggestion": ollama_response[:800],
                "strategy": strategy,
                "source": "ollama",
                "timestamp": datetime.now().isoformat(),
            }
        else:
            tactical_hint = self._find_tactical_hint(query)
            result = {
                "suggestion": f"# Apply {task_type} strategy:\n# {strategy}\n\n# Tactical hint: {tactical_hint}",
                "strategy": strategy,
                "source": "offline_tactics",
                "timestamp": datetime.now().isoformat(),
            }

        self.history.append({"query": query, "result": result})
        return result

    def _find_tactical_hint(self, query: str) -> str:
        """Find relevant tactical hint for query."""
        query_lower = query.lower()
        for t in self.tactics[:10]:
            if any(word in t.get('prompt', '').lower() for word in query_lower.split()[:3]):
                return t.get('response', '')[:150]
        return "Observe → Orient → Decide → Act"

    def get_history(self) -> List[Dict]:
        """Return assistance history for context."""
        return self.history[-10:]
