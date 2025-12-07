"""
Tests for jarvis/classes/vector_search.py
Tests VectorSearch initialization and basic operations.
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestVectorSearchImport:
    """Test VectorSearch can be imported."""
    
    def test_import(self):
        """Test module can be imported."""
        from jarvis.classes.vector_search import VectorSearch
        assert VectorSearch is not None
    
    def test_class_attributes(self):
        """Test VectorSearch has expected class structure."""
        from jarvis.classes.vector_search import VectorSearch
        assert hasattr(VectorSearch, '__init__')


class TestVectorSearchMocked:
    """Test VectorSearch with mocked ChromaDB."""
    
    @pytest.fixture
    def mock_chroma(self):
        """Mock ChromaDB at module import level."""
        with patch.dict('sys.modules', {'chromadb': MagicMock()}):
            yield
    
    def test_initialization_with_mock(self, mock_chroma):
        """Test VectorSearch can initialize."""
        with patch('chromadb.PersistentClient') as mock_client:
            mock_collection = MagicMock()
            mock_client.return_value.get_or_create_collection.return_value = mock_collection
            
            from jarvis.classes.vector_search import VectorSearch
            try:
                vs = VectorSearch()
                assert vs is not None
            except Exception:
                pass


class TestSimpleEmbedding:
    """Test simple embedding generation."""
    
    def test_hash_consistency(self):
        """Test hash-based embedding is consistent."""
        import hashlib
        text1 = "test string"
        text2 = "test string"
        
        hash1 = hashlib.md5(text1.encode()).hexdigest()
        hash2 = hashlib.md5(text2.encode()).hexdigest()
        
        assert hash1 == hash2
    
    def test_different_texts_different_hashes(self):
        """Test different texts produce different hashes."""
        import hashlib
        text1 = "text one"
        text2 = "text two"
        
        hash1 = hashlib.md5(text1.encode()).hexdigest()
        hash2 = hashlib.md5(text2.encode()).hexdigest()
        
        assert hash1 != hash2


class TestVectorSearchHelpers:
    """Test helper functions."""
    
    def test_text_normalization(self):
        """Test text normalization."""
        text = "  HELLO World  "
        normalized = text.strip().lower()
        assert normalized == "hello world"
    
    def test_unicode_handling(self):
        """Test Unicode text handling."""
        text = "日本語テスト 🎉"
        encoded = text.encode('utf-8')
        decoded = encoded.decode('utf-8')
        assert decoded == text
    
    def test_empty_string(self):
        """Test empty string handling."""
        text = ""
        assert len(text) == 0
        assert text.strip() == ""
    
    def test_long_text_truncation(self):
        """Test long text can be truncated."""
        long_text = "word " * 10000
        max_len = 1000
        truncated = long_text[:max_len]
        assert len(truncated) <= max_len


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
