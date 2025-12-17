"""
Comprehensive tests for jarvis/classes/philosophy.py
Targets: PhilosophyCorner, philosophy_db
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestPhilosophyImport:
    """Test philosophy module imports."""
    
    def test_philosophy_import(self):
        from jarvis.classes import philosophy
        assert philosophy is not None
    
    def test_philosophy_corner_import(self):
        from jarvis.classes.philosophy import PhilosophyCorner
        assert PhilosophyCorner is not None
    
    def test_philosophy_db_import(self):
        from jarvis.classes.philosophy import philosophy_db
        assert 'stoic_quotes' in philosophy_db


class TestPhilosophyDb:
    """Test philosophy database content."""
    
    def test_stoic_quotes_exist(self):
        from jarvis.classes.philosophy import philosophy_db
        assert len(philosophy_db['stoic_quotes']) > 0
    
    def test_aurelius_musashi_fusion(self):
        from jarvis.classes.philosophy import philosophy_db
        assert len(philosophy_db['aurelius_musashi_fusion']) > 0
    
    def test_tactical_wisdom(self):
        from jarvis.classes.philosophy import philosophy_db
        assert len(philosophy_db['tactical_wisdom']) > 0


class TestPhilosophyCornerInit:
    """Test PhilosophyCorner initialization."""
    
    def test_init(self):
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        assert pc is not None


class TestGetQuote:
    """Test get_quote method."""
    
    def test_get_random_quote(self):
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        quote = pc.get_random_quote()
        assert isinstance(quote, dict)
        assert 'quote' in quote
        assert 'author' in quote


class TestQuotesByTheme:
    """Test themed quote retrieval."""
    
    def test_quotes_have_themes(self):
        from jarvis.classes.philosophy import philosophy_db
        for quote in philosophy_db['stoic_quotes']:
            assert 'theme' in quote


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
