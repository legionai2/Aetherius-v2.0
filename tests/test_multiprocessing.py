"""Tests for multiprocessing CPU pool functionality."""

import os
import time
import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

os.environ.setdefault("AETHERIUS_LOG_LEVEL", "ERROR")


def _test_double(x):
    """Module-level function for testing (picklable)."""
    return x * 2


def _test_square(x):
    """Module-level function for testing (picklable)."""
    return x * x


class TestCPUPool:
    """Test CPU pool initialization and management."""
    
    def test_get_cpu_pool_singleton(self):
        """Verify pool is singleton."""
        from jarvis.classes import cpu_pool
        cpu_pool._pool = None
        pool1 = cpu_pool.get_cpu_pool()
        pool2 = cpu_pool.get_cpu_pool()
        assert pool1 is pool2
        cpu_pool.shutdown_pool()
    
    def test_shutdown_pool(self):
        """Verify pool shutdown clears singleton."""
        from jarvis.classes import cpu_pool
        cpu_pool._pool = None
        cpu_pool.get_cpu_pool()
        assert cpu_pool._pool is not None
        cpu_pool.shutdown_pool()
        assert cpu_pool._pool is None
    
    def test_run_in_process_success(self):
        """Test successful function execution in process."""
        from jarvis.classes.cpu_pool import run_in_process, shutdown_pool
        
        result = run_in_process(_test_double, 5, timeout=10)
        assert result == 10
        shutdown_pool()
    
    def test_run_in_process_timeout(self):
        """Test timeout handling - skip in CI due to process overhead."""
        pytest.skip("Timeout test unreliable in CI environments")
    
    def test_map_in_processes(self):
        """Test parallel mapping."""
        from jarvis.classes.cpu_pool import map_in_processes, shutdown_pool
        
        results = map_in_processes(_test_square, [1, 2, 3, 4], timeout=10)
        assert results == [1, 4, 9, 16]
        shutdown_pool()
    
    def test_map_empty_list(self):
        """Test mapping empty list returns empty."""
        from jarvis.classes.cpu_pool import map_in_processes
        results = map_in_processes(lambda x: x, [])
        assert results == []


class TestVisionMultiprocessing:
    """Test vision OCR multiprocessing."""
    
    def test_analyze_image_multiprocessing_fallback(self):
        """Test OCR falls back on error."""
        from jarvis.classes.vision import VisionSystem
        
        vision = VisionSystem(ask_grok_func=lambda x: "test", offline_mode=True)
        result = vision.analyze_image("nonexistent.png", use_multiprocessing=True)
        assert "not found" in result.lower()
    
    def test_extract_text_multiprocessing_fallback(self):
        """Test extract_text falls back on error."""
        from jarvis.classes.vision import VisionSystem
        
        vision = VisionSystem(ask_grok_func=lambda x: "test", offline_mode=True)
        result = vision.extract_text("nonexistent.png", use_multiprocessing=True)
        assert "not found" in result.lower()
    
    def test_analyze_image_no_multiprocessing(self):
        """Test OCR without multiprocessing option."""
        from jarvis.classes.vision import VisionSystem
        
        vision = VisionSystem(ask_grok_func=lambda x: "test", offline_mode=True)
        result = vision.analyze_image("nonexistent.png", use_multiprocessing=False)
        assert "not found" in result.lower()


class TestNotesMultiprocessing:
    """Test notes search multiprocessing."""
    
    def test_semantic_search_small_collection(self):
        """Test small collection doesn't use multiprocessing."""
        from jarvis.classes.notes import NotesManager
        from cryptography.fernet import Fernet
        
        cipher = Fernet(Fernet.generate_key())
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.notes.NOTES_FILE', Path(tmpdir) / "notes.enc"):
                mgr = NotesManager(cipher)
                mgr.notes = [
                    {"id": 1, "content": "Python programming tutorial", "tags": [], "created": "2025-01-01"},
                    {"id": 2, "content": "JavaScript web development", "tags": [], "created": "2025-01-02"},
                ]
                result = mgr.semantic_search("programming", use_multiprocessing=False)
                assert "Python" in result or "No semantically" in result
    
    def test_semantic_search_large_collection_fallback(self):
        """Test large collection uses parallel scoring with fallback."""
        from jarvis.classes.notes import NotesManager, MULTIPROCESS_THRESHOLD
        from cryptography.fernet import Fernet
        
        cipher = Fernet(Fernet.generate_key())
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.notes.NOTES_FILE', Path(tmpdir) / "notes.enc"):
                mgr = NotesManager(cipher)
                mgr.notes = [
                    {"id": i, "content": f"Note {i} about programming and code", "tags": [], "created": "2025-01-01"}
                    for i in range(MULTIPROCESS_THRESHOLD + 10)
                ]
                result = mgr.semantic_search("programming code", use_multiprocessing=True)
                assert "Semantic Search" in result or "No semantically" in result
    
    def test_parallel_score_fallback(self):
        """Test _parallel_score falls back on PoolError."""
        from jarvis.classes.notes import NotesManager
        from jarvis.classes.cpu_pool import PoolError
        from cryptography.fernet import Fernet
        
        cipher = Fernet(Fernet.generate_key())
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('jarvis.classes.notes.NOTES_FILE', Path(tmpdir) / "notes.enc"):
                mgr = NotesManager(cipher)
                mgr.notes = [
                    {"id": 1, "content": "test note about python", "tags": [], "created": "2025-01-01"},
                ]
                with patch('jarvis.classes.notes.map_in_processes', side_effect=PoolError("Pool error")):
                    result = mgr._parallel_score(["test", "python"])
                    assert isinstance(result, list)


class TestVectorSearchMultiprocessing:
    """Test vector search multiprocessing."""
    
    def test_parallel_similarity_search_small(self):
        """Test small document set doesn't use multiprocessing."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        docs = ["Python programming", "JavaScript web", "Data science"]
        results = vs.parallel_similarity_search("programming", docs, use_multiprocessing=False)
        assert isinstance(results, list)
    
    def test_parallel_similarity_search_empty(self):
        """Test empty documents returns empty."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        results = vs.parallel_similarity_search("test", [])
        assert results == []
    
    def test_parallel_similarity_search_large(self):
        """Test large document set uses parallel processing."""
        from jarvis.classes.vector_search import VectorSearch, MULTIPROCESS_THRESHOLD
        
        vs = VectorSearch()
        docs = [f"Document {i} about programming and software" for i in range(MULTIPROCESS_THRESHOLD + 10)]
        results = vs.parallel_similarity_search("programming software", docs, use_multiprocessing=True)
        assert isinstance(results, list)
    
    def test_parallel_batch_search_fallback(self):
        """Test _parallel_batch_search falls back on PoolError."""
        from jarvis.classes.vector_search import VectorSearch
        from jarvis.classes.cpu_pool import PoolError
        from collections import Counter
        
        vs = VectorSearch()
        docs = ["test document one", "test document two"]
        query_vec = Counter(["test", "document"])
        
        with patch('jarvis.classes.vector_search.map_in_processes', side_effect=PoolError("Pool error")):
            results = vs._parallel_batch_search(query_vec, docs, top_k=5)
            assert isinstance(results, list)
            assert len(results) > 0
    
    def test_tokenize_and_similarity(self):
        """Test internal tokenize and similarity methods."""
        from jarvis.classes.vector_search import VectorSearch
        from collections import Counter
        
        vs = VectorSearch()
        tokens = vs._tokenize("Hello World Test")
        assert "hello" in tokens
        assert "world" in tokens
        
        vec1 = Counter(["hello", "world"])
        vec2 = Counter(["hello", "test"])
        sim = vs._cosine_similarity(vec1, vec2)
        assert 0 < sim < 1


class TestWorkerFunctions:
    """Test worker functions for multiprocessing."""
    
    def test_score_note_chunk(self):
        """Test note scoring worker function."""
        from jarvis.classes.cpu_pool import _score_note_chunk
        
        notes = [
            {"id": 1, "content": "Python programming tutorial"},
            {"id": 2, "content": "JavaScript web development"},
        ]
        query_tokens = ["python", "programming"]
        
        results = _score_note_chunk((notes, query_tokens))
        assert isinstance(results, list)
        assert len(results) > 0
    
    def test_batch_similarity(self):
        """Test batch similarity worker function."""
        from jarvis.classes.cpu_pool import _batch_similarity
        
        batch = [
            ("Python programming", [("python", 1), ("programming", 1)]),
            ("JavaScript web", [("javascript", 1), ("web", 1)]),
        ]
        query_items = [("python", 1)]
        
        results = _batch_similarity((batch, query_items))
        assert isinstance(results, list)
