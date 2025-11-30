"""Tests for optional dependencies and SQLite fallback behaviors."""

import pytest
import os
import tempfile
from unittest.mock import patch, MagicMock


class TestOptionalDepsFlags:
    """Test optional dependency flags in compat.py."""
    
    def test_chromadb_flag_default_true(self):
        """USE_CHROMADB should default to true."""
        with patch.dict(os.environ, {}, clear=False):
            if 'AETHERIUS_USE_CHROMADB' in os.environ:
                del os.environ['AETHERIUS_USE_CHROMADB']
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.USE_CHROMADB is True
    
    def test_chromadb_flag_disabled(self):
        """USE_CHROMADB can be disabled via env var."""
        with patch.dict(os.environ, {'AETHERIUS_USE_CHROMADB': 'false'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.USE_CHROMADB is False
    
    def test_use_chromadb_function(self):
        """use_chromadb() checks both flag and availability."""
        from jarvis.compat import use_chromadb, CHROMADB_AVAILABLE
        result = use_chromadb()
        assert isinstance(result, bool)
    
    def test_use_sqlite_fallback_inverse(self):
        """use_sqlite_fallback() is inverse of use_chromadb()."""
        from jarvis.compat import use_chromadb, use_sqlite_fallback
        assert use_sqlite_fallback() == (not use_chromadb())
    
    def test_check_optional_dep_existing(self):
        """_check_optional_dep returns True for stdlib modules."""
        from jarvis.compat import _check_optional_dep
        assert _check_optional_dep("json") is True
        assert _check_optional_dep("os") is True
    
    def test_check_optional_dep_missing(self):
        """_check_optional_dep returns False for non-existent modules."""
        from jarvis.compat import _check_optional_dep
        assert _check_optional_dep("nonexistent_module_xyz") is False


class TestSQLiteVectorFallback:
    """Test SQLiteVectorFallback class."""
    
    def test_sqlite_fallback_init(self):
        """SQLiteVectorFallback initializes correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.vector_search import SQLiteVectorFallback
            fb = SQLiteVectorFallback(db_path)
            assert fb.db_path == db_path
            assert os.path.exists(db_path)
    
    def test_sqlite_fallback_add_and_search(self):
        """SQLiteVectorFallback can add and search conversations."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.vector_search import SQLiteVectorFallback
            fb = SQLiteVectorFallback(db_path)
            
            fb.add("id1", "User: hello world\nAssistant: hi", "hello world", "hi")
            fb.add("id2", "User: python code\nAssistant: here's code", "python code", "code")
            
            results = fb.search("hello", 5)
            assert len(results) > 0
            assert any("hello" in r["document"].lower() for r in results)
    
    def test_sqlite_fallback_count(self):
        """SQLiteVectorFallback count returns correct number."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.vector_search import SQLiteVectorFallback
            fb = SQLiteVectorFallback(db_path)
            
            assert fb.count() == 0
            fb.add("id1", "doc1", "q1", "r1")
            assert fb.count() == 1
            fb.add("id2", "doc2", "q2", "r2")
            assert fb.count() == 2
    
    def test_sqlite_fallback_get_stats(self):
        """SQLiteVectorFallback get_stats returns dict with backend info."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.vector_search import SQLiteVectorFallback
            fb = SQLiteVectorFallback(db_path)
            
            stats = fb.get_stats()
            assert stats["backend"] == "sqlite"
            assert "count" in stats
            assert "path" in stats
    
    def test_sqlite_fallback_empty_search(self):
        """SQLiteVectorFallback search returns empty list for no matches."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            from jarvis.classes.vector_search import SQLiteVectorFallback
            fb = SQLiteVectorFallback(db_path)
            
            results = fb.search("xyz_nonexistent_term", 5)
            assert results == []


class TestVectorSearchWithFallback:
    """Test VectorSearch class with fallback logic."""
    
    def test_vector_search_uses_sqlite_when_chromadb_disabled(self):
        """VectorSearch uses SQLite when ChromaDB disabled."""
        with patch.dict(os.environ, {'AETHERIUS_USE_CHROMADB': 'false'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            
            from jarvis.classes.vector_search import VectorSearch
            vs = VectorSearch()
            assert vs.backend == "sqlite"
            assert vs.sqlite_fallback is not None
    
    def test_vector_search_add_with_fallback(self):
        """VectorSearch add_conversation works with SQLite fallback."""
        with patch.dict(os.environ, {'AETHERIUS_USE_CHROMADB': 'false'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            
            from jarvis.classes.vector_search import VectorSearch
            vs = VectorSearch()
            result = vs.add_conversation("test query", "test reply", "test_id")
            assert result is True
    
    def test_vector_search_stats_shows_backend(self):
        """VectorSearch get_stats shows correct backend."""
        with patch.dict(os.environ, {'AETHERIUS_USE_CHROMADB': 'false'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            
            from jarvis.classes.vector_search import VectorSearch
            vs = VectorSearch()
            stats = vs.get_stats()
            assert "SQLite" in stats or "sqlite" in stats.lower()
    
    def test_vector_search_backend_attribute(self):
        """VectorSearch has backend attribute indicating storage type."""
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        assert vs.backend in ["chromadb", "sqlite", "none"]
    
    def test_vector_search_batch_add_with_fallback(self):
        """VectorSearch batch_add_conversations works with SQLite fallback."""
        with patch.dict(os.environ, {'AETHERIUS_USE_CHROMADB': 'false'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            
            from jarvis.classes.vector_search import VectorSearch
            vs = VectorSearch()
            convos = [("q1", "r1", "id1"), ("q2", "r2", "id2")]
            result = vs.batch_add_conversations(convos)
            assert result == 2
    
    def test_vector_search_cache_cleared_on_add(self):
        """VectorSearch clears cache after adding with fallback."""
        with patch.dict(os.environ, {'AETHERIUS_USE_CHROMADB': 'false'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            
            from jarvis.classes.vector_search import VectorSearch
            vs = VectorSearch()
            vs.add_conversation("test query", "test reply")
            cache_info = vs.search_cached.cache_info()
            assert cache_info.currsize == 0
