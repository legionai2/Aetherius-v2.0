"""
Non-Roadmap Feature Tests.
Covers: Meme Errors, Research Handler, Theme support verification.
"""

import pytest
from unittest.mock import MagicMock


class TestMemeErrors:
    """Tests for Void Pup meme error messages (Step 3)."""
    
    def test_minor_error_includes_pup(self):
        """Test minor errors include Void Pup ASCII."""
        from jarvis.utils_error import get_meme_error
        result = get_meme_error("minor", include_pup=True)
        assert "o.o" in result or "Void Pup" in result
    
    def test_medium_error_phrases(self):
        """Test medium severity phrases."""
        from jarvis.utils_error import get_meme_error
        result = get_meme_error("medium")
        assert any(phrase in result for phrase in ["Hidalgo", "growls", "horses"])
    
    def test_serious_error_phrases(self):
        """Test serious severity phrases."""
        from jarvis.utils_error import get_meme_error
        result = get_meme_error("serious")
        assert any(phrase in result for phrase in ["behoove", "Critical", "serious"])
    
    def test_format_meme_error(self):
        """Test full error formatting."""
        from jarvis.utils_error import format_meme_error
        result = format_meme_error("Connection failed", "minor")
        assert "Details:" in result
        assert "Connection failed" in result


class TestResearchHandler:
    """Tests for Research Mode (Step 5)."""
    
    def test_query_parsing_with_budget(self):
        """Test parsing budget from query."""
        from jarvis.classes.research_handler import ResearchHandler
        handler = ResearchHandler()
        query = handler.parse_query("research best TVs budget $800")
        assert query.budget == "$800"
        assert "TVs" in query.topic
    
    def test_offline_research(self):
        """Test offline research fallback."""
        from jarvis.classes.research_handler import ResearchHandler
        handler = ResearchHandler()  # No web_search = offline
        result = handler.research("best laptops")
        assert result["offline"] is True
        assert len(result["sources"]) >= 1
    
    def test_research_with_mock_search(self):
        """Test research with mocked web search."""
        from jarvis.classes.research_handler import ResearchHandler
        mock_search = MagicMock(return_value=[{"title": "Test", "snippet": "Result"}])
        handler = ResearchHandler(web_search_func=mock_search)
        result = handler.research("test topic")
        assert mock_search.called
    
    def test_recommendations(self):
        """Test getting recommendations."""
        from jarvis.classes.research_handler import ResearchHandler
        handler = ResearchHandler()
        recs = handler.get_recommendations()
        assert len(recs) >= 1


class TestThemeSupport:
    """Tests for Theme CSS existence (Steps 1-2)."""
    
    def test_theme_css_exists(self):
        """Verify theme.css exists."""
        from pathlib import Path
        assert Path("static/css/theme.css").exists()
    
    def test_tron_variables_defined(self):
        """Verify Tron/Cyber theme variables in CSS."""
        with open("static/css/theme.css") as f:
            content = f.read()
        assert "--cyber-primary" in content or "--tron-cyan" in content
    
    def test_amethyst_variables_defined(self):
        """Verify Amethyst/Purple theme variables in CSS."""
        with open("static/css/theme.css") as f:
            content = f.read()
        assert "--amethyst-primary" in content
        assert "#a020f0" in content


class TestShellExamples:
    """Tests for Shell Examples (Step 4)."""
    
    def test_shell_examples_exists(self):
        """Verify SHELL_EXAMPLES.md exists."""
        from pathlib import Path
        assert Path("docs/SHELL_EXAMPLES.md").exists()
    
    def test_shell_examples_content(self):
        """Verify shell examples have key commands."""
        with open("docs/SHELL_EXAMPLES.md") as f:
            content = f.read()
        assert "git pull" in content
        assert "pytest" in content
        assert "whitelisting" in content
