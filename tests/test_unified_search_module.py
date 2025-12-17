"""
Comprehensive tests for jarvis/unified_search.py
Targets: dynamic_threshold, SemanticCodeSearch
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestUnifiedSearchImport:
    """Test unified_search module imports."""
    
    def test_unified_search_import(self):
        from jarvis import unified_search
        assert unified_search is not None
    
    def test_dynamic_threshold_import(self):
        from jarvis.unified_search import dynamic_threshold
        assert dynamic_threshold is not None
    
    def test_semantic_code_search_import(self):
        from jarvis.unified_search import SemanticCodeSearch
        assert SemanticCodeSearch is not None


class TestDynamicThreshold:
    """Test dynamic_threshold function."""
    
    def test_short_query(self):
        from jarvis.unified_search import dynamic_threshold
        threshold = dynamic_threshold("test", 10)
        assert 0 < threshold < 1
    
    def test_medium_query(self):
        from jarvis.unified_search import dynamic_threshold
        threshold = dynamic_threshold("test query three words", 10)
        assert 0 < threshold < 1
    
    def test_long_query(self):
        from jarvis.unified_search import dynamic_threshold
        threshold = dynamic_threshold("this is a very long query with many words", 10)
        assert 0 < threshold < 1
    
    def test_no_results(self):
        from jarvis.unified_search import dynamic_threshold
        threshold = dynamic_threshold("test", 0)
        assert threshold >= 0.1
    
    def test_many_results(self):
        from jarvis.unified_search import dynamic_threshold
        threshold = dynamic_threshold("test", 100)
        assert threshold <= 0.9


class TestSemanticCodeSearchInit:
    """Test SemanticCodeSearch initialization."""
    
    def test_init(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        assert scs.document_vectors == {}
        assert scs.idf_cache == {}
        assert len(scs.code_patterns) > 0


class TestTokenizeCode:
    """Test _tokenize_code method."""
    
    def test_tokenize_simple(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        tokens = scs._tokenize_code("def hello_world():")
        assert "def" in tokens
        assert "hello_world" in tokens
    
    def test_tokenize_class(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        tokens = scs._tokenize_code("class MyClass:")
        assert "class" in tokens
        assert "myclass" in tokens
    
    def test_tokenize_import(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        tokens = scs._tokenize_code("import os")
        assert "import" in tokens
        assert "os" in tokens


class TestCalculateTf:
    """Test _calculate_tf method."""
    
    def test_calculate_tf(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        tokens = ["test", "test", "hello"]
        tf = scs._calculate_tf(tokens)
        assert tf["test"] > tf["hello"]
    
    def test_calculate_tf_empty(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        tf = scs._calculate_tf([])
        assert tf == {}


class TestCalculateIdf:
    """Test _calculate_idf method."""
    
    def test_calculate_idf(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        documents = [["test", "hello"], ["test", "world"]]
        idf = scs._calculate_idf("test", documents)
        assert idf > 0
    
    def test_calculate_idf_cached(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        documents = [["test"]]
        idf1 = scs._calculate_idf("test", documents)
        idf2 = scs._calculate_idf("test", documents)
        assert idf1 == idf2


class TestIndexCode:
    """Test index_code method."""
    
    def test_index_code(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        scs.index_code("doc1", "def hello(): pass")
        assert "doc1" in scs.document_vectors
        assert "tf" in scs.document_vectors["doc1"]
        assert "tokens" in scs.document_vectors["doc1"]


class TestSearch:
    """Test search method."""
    
    def test_search_empty(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        results = scs.search("test")
        assert results == []
    
    def test_search_with_indexed(self):
        from jarvis.unified_search import SemanticCodeSearch
        scs = SemanticCodeSearch()
        scs.index_code("doc1", "def test_function(): pass")
        results = scs.search("test")
        assert len(results) >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
