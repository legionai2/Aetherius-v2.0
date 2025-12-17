"""
Comprehensive tests for jarvis/classes/research_handler.py
Targets: ResearchQuery, ResearchHandler
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestResearchHandlerImport:
    """Test research_handler module imports."""
    
    def test_research_handler_import(self):
        from jarvis.classes import research_handler
        assert research_handler is not None
    
    def test_research_query_import(self):
        from jarvis.classes.research_handler import ResearchQuery
        assert ResearchQuery is not None
    
    def test_research_handler_class_import(self):
        from jarvis.classes.research_handler import ResearchHandler
        assert ResearchHandler is not None


class TestResearchQuery:
    """Test ResearchQuery dataclass."""
    
    def test_basic_query(self):
        from jarvis.classes.research_handler import ResearchQuery
        rq = ResearchQuery(topic="laptops")
        assert rq.topic == "laptops"
        assert rq.budget is None
        assert rq.sources == 3
    
    def test_query_with_budget(self):
        from jarvis.classes.research_handler import ResearchQuery
        rq = ResearchQuery(topic="laptops", budget="$1000")
        assert rq.budget == "$1000"
    
    def test_query_with_constraints(self):
        from jarvis.classes.research_handler import ResearchQuery
        rq = ResearchQuery(topic="laptops", constraints=["lightweight", "gaming"])
        assert rq.constraints == ["lightweight", "gaming"]


class TestResearchHandlerInit:
    """Test ResearchHandler initialization."""
    
    def test_init_default(self):
        from jarvis.classes.research_handler import ResearchHandler
        rh = ResearchHandler()
        assert rh.web_search is None
        assert rh.summarize is None
        assert rh.aura is None
        assert rh.offline_mode is True
    
    def test_init_with_funcs(self):
        from jarvis.classes.research_handler import ResearchHandler
        mock_search = Mock()
        mock_summarize = Mock()
        rh = ResearchHandler(web_search_func=mock_search, summarize_func=mock_summarize)
        assert rh.web_search is mock_search
        assert rh.summarize is mock_summarize
        assert rh.offline_mode is False


class TestParseQuery:
    """Test parse_query method."""
    
    def test_parse_simple(self):
        from jarvis.classes.research_handler import ResearchHandler
        rh = ResearchHandler()
        result = rh.parse_query("best laptops 2024")
        assert result.topic == "best laptops 2024"
        assert result.budget is None
    
    def test_parse_with_budget(self):
        from jarvis.classes.research_handler import ResearchHandler
        rh = ResearchHandler()
        result = rh.parse_query("best laptops budget $1000")
        assert "$1000" in (result.budget or "")
    
    def test_parse_with_dollar_sign(self):
        from jarvis.classes.research_handler import ResearchHandler
        rh = ResearchHandler()
        result = rh.parse_query("laptops $500")
        assert result.budget == "$500"


class TestResearch:
    """Test research method."""
    
    def test_research_offline(self):
        from jarvis.classes.research_handler import ResearchHandler
        rh = ResearchHandler()
        result = rh.research("best laptops")
        assert result["topic"] == "best laptops"
        assert result["offline"] is True
        assert "sources" in result
    
    def test_research_with_web_search(self):
        from jarvis.classes.research_handler import ResearchHandler
        mock_search = Mock(return_value=[{"title": "Test", "snippet": "Test result"}])
        rh = ResearchHandler(web_search_func=mock_search)
        result = rh.research("test topic")
        assert mock_search.called


class TestOfflineResearch:
    """Test _offline_research method."""
    
    def test_offline_research(self):
        from jarvis.classes.research_handler import ResearchHandler, ResearchQuery
        rh = ResearchHandler()
        query = ResearchQuery(topic="laptops", budget="$1000")
        result = rh._offline_research(query)
        assert "laptops" in result["summary"]
        assert "$1000" in result["summary"]
        assert len(result["sources"]) == 2


class TestGetRecommendations:
    """Test get_recommendations method."""
    
    def test_recommendations_no_aura(self):
        from jarvis.classes.research_handler import ResearchHandler
        rh = ResearchHandler()
        recs = rh.get_recommendations()
        assert len(recs) > 0
    
    def test_recommendations_with_aura(self):
        from jarvis.classes.research_handler import ResearchHandler
        aura = Mock()
        aura.preferences = {"tech": True, "gaming": True}
        rh = ResearchHandler(aura=aura)
        recs = rh.get_recommendations()
        assert len(recs) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
