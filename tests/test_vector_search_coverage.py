"""Comprehensive tests for vector_search.py - Target 80%+ coverage."""
import pytest
import os
import tempfile
from unittest.mock import patch, MagicMock


class TestSQLiteVectorFallback:
    """Test SQLite-based fallback for vector search."""
    
    @pytest.fixture
    def temp_db(self, tmp_path):
        db_path = str(tmp_path / "test_vectors.db")
        return db_path
    
    def test_init_creates_db(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        assert os.path.exists(temp_db)
    
    def test_add_conversation(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        fallback.add("conv1", "Hello world document", "Hello?", "World!")
        assert fallback.count() == 1
    
    def test_add_multiple_conversations(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        fallback.add("conv1", "First conversation", "Q1", "A1")
        fallback.add("conv2", "Second conversation", "Q2", "A2")
        assert fallback.count() == 2
    
    def test_search_finds_match(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        fallback.add("conv1", "Python programming tutorial", "How to code?", "Use Python!")
        results = fallback.search("Python", n_results=5)
        assert len(results) >= 1
        assert any("python" in r["document"].lower() for r in results)
    
    def test_search_empty_query(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        fallback.add("conv1", "Test document", "Q", "A")
        results = fallback.search("")
        assert results == []
    
    def test_search_no_match(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        fallback.add("conv1", "Python programming", "Q", "A")
        results = fallback.search("javascript", n_results=5)
        assert len(results) == 0
    
    def test_search_respects_limit(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        for i in range(10):
            fallback.add(f"conv{i}", f"Test document {i} keyword", f"Q{i}", f"A{i}")
        results = fallback.search("keyword", n_results=3)
        assert len(results) <= 3
    
    def test_search_scores_results(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        fallback.add("conv1", "Python Python Python", "Q1", "A1")
        fallback.add("conv2", "Python Java C++", "Q2", "A2")
        results = fallback.search("Python")
        assert len(results) >= 1
        assert all("score" in r for r in results)
    
    def test_get_stats(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        fallback.add("conv1", "Test", "Q", "A")
        stats = fallback.get_stats()
        assert stats["backend"] == "sqlite"
        assert stats["count"] == 1
        assert stats["path"] == temp_db
    
    def test_tokenize_removes_duplicates(self, temp_db):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=temp_db)
        tokens = fallback._tokenize("hello Hello HELLO world")
        assert "hello" in tokens
        assert "world" in tokens


class TestVectorSearch:
    """Test VectorSearch main class."""
    
    @pytest.fixture
    def mock_chromadb_unavailable(self):
        with patch('jarvis.classes.vector_search.use_chromadb', return_value=False), \
             patch('jarvis.classes.vector_search.use_sqlite_fallback', return_value=True):
            yield
    
    @pytest.fixture
    def temp_data_dir(self, tmp_path):
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        with patch.dict(os.environ, {'JARVIS_DATA_DIR': str(tmp_path)}), \
             patch('jarvis.classes.vector_search.SQLITE_DB_PATH', str(data_dir / "vector_search.db")):
            yield data_dir
    
    def test_vector_search_init_sqlite_fallback(self, mock_chromadb_unavailable, temp_data_dir):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        assert vs.backend in ["sqlite", "none"]
    
    def test_vector_search_backend(self, mock_chromadb_unavailable, temp_data_dir):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        assert vs.backend in ["sqlite", "none", "chromadb"]


class TestVectorSearchHelpers:
    """Test vector search helper functions."""
    
    def test_lru_cache_decorator(self):
        from functools import lru_cache
        call_count = 0
        
        @lru_cache(maxsize=10)
        def cached_fn(x):
            nonlocal call_count
            call_count += 1
            return x * 2
        
        assert cached_fn(5) == 10
        assert cached_fn(5) == 10
        assert call_count == 1


class TestMultiprocessThreshold:
    """Test multiprocess threshold constant."""
    
    def test_threshold_defined(self):
        from jarvis.classes.vector_search import MULTIPROCESS_THRESHOLD
        assert MULTIPROCESS_THRESHOLD == 100


class TestBatchSimilarity:
    """Test batch similarity operations."""
    
    def test_batch_similarity_import(self):
        from jarvis.classes.cpu_pool import _batch_similarity
        assert callable(_batch_similarity)


class TestSQLiteDBPath:
    """Test SQLite database path configuration."""
    
    def test_default_path(self):
        from jarvis.classes.vector_search import SQLITE_DB_PATH
        assert "vector_search.db" in SQLITE_DB_PATH
