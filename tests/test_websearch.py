"""
Tests for web search functionality.

Increases coverage for jarvis/classes/websearch.py (currently 10%).
"""

import pytest
from jarvis.classes.websearch import WebSearcher


@pytest.fixture
def searcher_offline():
    """Create web searcher in offline mode."""
    return WebSearcher(offline_mode=True)


@pytest.fixture
def searcher_online():
    """Create web searcher in online mode (will use mock in tests)."""
    return WebSearcher(offline_mode=False)


class TestWebSearchOffline:
    """Test web search in offline mode."""
    
    def test_offline_search_returns_message(self, searcher_offline):
        """Test offline mode returns appropriate message."""
        result = searcher_offline.search("Python tutorial")
        assert result is not None
        assert isinstance(result, str)
        assert "offline" in result.lower() or "unavailable" in result.lower()
    
    def test_offline_search_different_queries(self, searcher_offline):
        """Test various queries in offline mode."""
        queries = ["test query", "how to code", "weather today"]
        for query in queries:
            result = searcher_offline.search(query)
            assert result is not None
            assert isinstance(result, str)


class TestWebSearchInitialization:
    """Test web searcher initialization."""
    
    def test_init_offline_mode(self):
        """Test initialization in offline mode."""
        searcher = WebSearcher(offline_mode=True)
        assert searcher.offline_mode is True
    
    def test_init_online_mode(self):
        """Test initialization in online mode."""
        searcher = WebSearcher(offline_mode=False)
        assert searcher.offline_mode is False


class TestWebSearchInputValidation:
    """Test input validation and edge cases."""
    
    def test_empty_query(self, searcher_offline):
        """Test search with empty query."""
        result = searcher_offline.search("")
        assert result is not None
        assert isinstance(result, str)
    
    def test_whitespace_query(self, searcher_offline):
        """Test search with whitespace query."""
        result = searcher_offline.search("   ")
        assert result is not None
        assert isinstance(result, str)
    
    def test_special_characters(self, searcher_offline):
        """Test search with special characters."""
        result = searcher_offline.search("C++ programming")
        assert result is not None
        
        result = searcher_offline.search("What's the weather?")
        assert result is not None
    
    def test_long_query(self, searcher_offline):
        """Test search with very long query."""
        long_query = "How do I " + "implement " * 50 + "a web application?"
        result = searcher_offline.search(long_query)
        assert result is not None


class TestWebSearchMethods:
    """Test various search methods."""
    
    def test_search_returns_string(self, searcher_offline):
        """Test search always returns a string."""
        result = searcher_offline.search("test")
        assert isinstance(result, str)
    
    def test_multiple_searches(self, searcher_offline):
        """Test performing multiple searches."""
        results = []
        for i in range(5):
            result = searcher_offline.search(f"query {i}")
            results.append(result)
            assert result is not None
        
        # All results should be strings
        assert all(isinstance(r, str) for r in results)
