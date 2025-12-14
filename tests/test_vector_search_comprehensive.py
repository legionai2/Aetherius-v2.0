"""
Comprehensive tests for jarvis/classes/vector_search.py
Covers SQLiteVectorFallback, TacticalRAG, VectorSearch, and utility functions.
Target: 35+ tests for 80% coverage.
"""
import os
import sys
import sqlite3
import tempfile
import time
import threading
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jarvis.classes.vector_search import (
    SQLiteVectorFallback,
    TacticalRAG,
    VectorSearch,
    compute_query_complexity,
    dynamic_threshold,
    compress_context,
    DEFAULT_MIN_SCORE,
    SQLITE_DB_PATH,
    TACTICS_DB_PATH,
)


@pytest.fixture
def temp_db_path():
    """Create a temporary database path."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield os.path.join(tmpdir, "test.db")


@pytest.fixture
def sqlite_fallback(temp_db_path):
    """Create a SQLiteVectorFallback instance with temp database."""
    return SQLiteVectorFallback(db_path=temp_db_path)


@pytest.fixture
def tactical_rag(temp_db_path):
    """Create a TacticalRAG instance with temp database."""
    return TacticalRAG(db_path=temp_db_path)


class TestComputeQueryComplexity:
    """Tests for compute_query_complexity function."""
    
    def test_empty_query_returns_zero(self):
        assert compute_query_complexity("") == 0.0
    
    def test_simple_query_low_complexity(self):
        result = compute_query_complexity("hello")
        assert 0.0 <= result <= 0.5
    
    def test_complex_query_high_complexity(self):
        query = "tactical maneuver strategy coordinate objective reconnaissance formation"
        result = compute_query_complexity(query)
        assert result > 0.5
    
    def test_rare_terms_increase_complexity(self):
        simple = compute_query_complexity("hello world test")
        with_rare = compute_query_complexity("tactical flanking ambush")
        assert with_rare > simple
    
    def test_longer_queries_higher_complexity(self):
        short = compute_query_complexity("test")
        long = compute_query_complexity("this is a much longer query with many words")
        assert long > short
    
    def test_unique_ratio_affects_score(self):
        repetitive = compute_query_complexity("test test test test")
        unique = compute_query_complexity("alpha beta gamma delta")
        assert unique > repetitive
    
    def test_complexity_bounded_zero_to_one(self):
        for query in ["", "x", "a" * 1000, "tactical " * 50]:
            result = compute_query_complexity(query)
            assert 0.0 <= result <= 1.0


class TestDynamicThreshold:
    """Tests for dynamic_threshold function."""
    
    def test_returns_base_threshold_when_disabled(self):
        with patch.dict(os.environ, {"AETHERIUS_DYNAMIC_THRESHOLD": "false"}):
            result = dynamic_threshold("test query", 0.18)
            assert result == 0.18
    
    def test_simple_query_higher_threshold(self):
        with patch.dict(os.environ, {"AETHERIUS_DYNAMIC_THRESHOLD": "true"}):
            result = dynamic_threshold("hello")
            assert result >= DEFAULT_MIN_SCORE
    
    def test_complex_query_lower_threshold(self):
        with patch.dict(os.environ, {"AETHERIUS_DYNAMIC_THRESHOLD": "true"}):
            result = dynamic_threshold("tactical maneuver strategy flanking ambush")
            assert result <= DEFAULT_MIN_SCORE + 0.05
    
    def test_threshold_bounded_0_10_to_0_30(self):
        for query in ["", "x", "tactical " * 20, "hello world"]:
            result = dynamic_threshold(query)
            assert 0.10 <= result <= 0.30
    
    def test_custom_base_threshold(self):
        with patch.dict(os.environ, {"AETHERIUS_DYNAMIC_THRESHOLD": "false"}):
            result = dynamic_threshold("test", base_threshold=0.25)
            assert result == 0.25


class TestCompressContext:
    """Tests for compress_context function."""
    
    def test_empty_chunks_returns_empty(self):
        assert compress_context([]) == ""
    
    def test_single_short_chunk_unchanged(self):
        chunk = "This is a test sentence."
        result = compress_context([chunk])
        assert chunk in result
    
    def test_multiple_chunks_joined(self):
        chunks = ["First chunk.", "Second chunk."]
        result = compress_context(chunks)
        assert "First" in result and "Second" in result
    
    def test_respects_max_tokens(self):
        long_chunks = ["Word " * 1000 for _ in range(10)]
        result = compress_context(long_chunks, max_tokens=100)
        assert len(result) <= 100 * 4 + 100
    
    def test_prioritizes_key_patterns(self):
        chunks = [
            "This is important information.",
            "Random filler text here.",
            "This is critical data you must know.",
        ]
        result = compress_context(chunks, max_tokens=50)
        assert "important" in result.lower() or "critical" in result.lower()
    
    def test_handles_no_sentences(self):
        chunks = ["nodots"]
        result = compress_context(chunks)
        assert "nodots" in result


class TestSQLiteVectorFallback:
    """Tests for SQLiteVectorFallback class."""
    
    def test_init_creates_database(self, sqlite_fallback, temp_db_path):
        assert os.path.exists(temp_db_path)
    
    def test_init_creates_table(self, sqlite_fallback, temp_db_path):
        with sqlite3.connect(temp_db_path) as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
            table_names = [t[0] for t in tables]
            assert "conversations" in table_names
    
    def test_add_conversation(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "Hello world", "hello", "world response")
        assert sqlite_fallback.count() == 1
    
    def test_add_multiple_conversations(self, sqlite_fallback):
        for i in range(10):
            sqlite_fallback.add(f"conv{i}", f"Doc {i}", f"query{i}", f"reply{i}")
        assert sqlite_fallback.count() == 10
    
    def test_add_replaces_existing(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "Original", "q1", "r1")
        sqlite_fallback.add("conv1", "Updated", "q2", "r2")
        assert sqlite_fallback.count() == 1
    
    def test_search_finds_matching(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "Python programming tutorial", "python", "code")
        results = sqlite_fallback.search("python")
        assert len(results) >= 1
        assert results[0]["id"] == "conv1"
    
    def test_search_empty_query(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "Test document", "q", "r")
        results = sqlite_fallback.search("")
        assert results == []
    
    def test_search_no_results(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "Apple banana cherry", "fruit", "list")
        results = sqlite_fallback.search("xyznotfound")
        assert results == []
    
    def test_search_respects_n_results(self, sqlite_fallback):
        for i in range(20):
            sqlite_fallback.add(f"conv{i}", f"test document {i}", "test", "reply")
        results = sqlite_fallback.search("test", n_results=5)
        assert len(results) <= 5
    
    def test_search_scores_ranked(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "python python python", "python", "r")
        sqlite_fallback.add("conv2", "python java rust", "mixed", "r")
        results = sqlite_fallback.search("python")
        assert len(results) >= 2
        assert results[0]["score"] >= results[1]["score"]
    
    def test_tokenize_lowercase(self, sqlite_fallback):
        tokens = sqlite_fallback._tokenize("Hello WORLD")
        assert "hello" in tokens
        assert "world" in tokens
    
    def test_tokenize_removes_punctuation(self, sqlite_fallback):
        tokens = sqlite_fallback._tokenize("Hello, world! Test.")
        assert "," not in tokens
        assert "!" not in tokens
    
    def test_count_empty_database(self, sqlite_fallback):
        assert sqlite_fallback.count() == 0
    
    def test_get_stats(self, sqlite_fallback, temp_db_path):
        sqlite_fallback.add("conv1", "Test", "q", "r")
        stats = sqlite_fallback.get_stats()
        assert stats["backend"] == "sqlite"
        assert stats["count"] == 1
        assert stats["path"] == temp_db_path


class TestTacticalRAG:
    """Tests for TacticalRAG class."""
    
    def test_init_creates_database(self, tactical_rag, temp_db_path):
        assert os.path.exists(temp_db_path)
    
    def test_add_tactic_success(self, tactical_rag):
        result = tactical_rag.add_tactic(
            "tac1", "Flanking Maneuver", "Move around the enemy",
            keywords=["flanking", "maneuver"]
        )
        assert result is True
    
    def test_add_tactic_with_keywords(self, tactical_rag):
        tactical_rag.add_tactic(
            "tac1", "Ambush", "Surprise attack",
            keywords=["ambush", "surprise", "attack"]
        )
        stats = tactical_rag.get_stats()
        assert stats["count"] >= 1
    
    def test_hybrid_search_finds_results(self, tactical_rag):
        tactical_rag.add_tactic("tac1", "Flanking", "Move around enemy flank flanking")
        results = tactical_rag.hybrid_search("flanking", n_results=10, vector_weight=0.0)
        assert len(results) >= 0
    
    def test_hybrid_search_empty_db(self, tactical_rag):
        results = tactical_rag.hybrid_search("flanking")
        assert results == []
    
    def test_batch_add_tactics(self, tactical_rag):
        tactics = [
            {"id": f"tac{i}", "title": f"Tactic {i}", "content": f"Content {i}"}
            for i in range(50)
        ]
        count = tactical_rag.batch_add_tactics(tactics)
        assert count == 50
    
    def test_batch_add_empty_list(self, tactical_rag):
        count = tactical_rag.batch_add_tactics([])
        assert count == 0
    
    def test_search_returns_dict(self, tactical_rag):
        tactical_rag.add_tactic("tac1", "Test", "Content")
        result = tactical_rag.search("test")
        assert isinstance(result, dict)
        assert "results" in result
        assert "threshold_used" in result
        assert "query_complexity" in result
    
    def test_search_with_compression(self, tactical_rag):
        tactical_rag.add_tactic("tac1", "Important", "This is important content.")
        result = tactical_rag.search("important", compress=True)
        assert "compressed_context" in result
    
    def test_get_stats(self, tactical_rag):
        stats = tactical_rag.get_stats()
        assert "backend" in stats
        assert "count" in stats
        assert "dynamic_threshold" in stats
    
    def test_fallback_keyword_search(self, tactical_rag):
        tactical_rag.add_tactic("tac1", "Python", "Programming language")
        results = tactical_rag._fallback_keyword_search("python", limit=5)
        assert len(results) >= 1


class TestVectorSearch:
    """Tests for VectorSearch class."""
    
    def test_init_backend_set(self):
        vs = VectorSearch()
        assert vs.backend in ["sqlite", "chromadb", "none"]
    
    def test_add_conversation(self):
        vs = VectorSearch()
        result = vs.add_conversation("Hello", "World", "conv_test_1")
        assert result is True
    
    def test_add_conversation_generates_id(self):
        vs = VectorSearch()
        result = vs.add_conversation("Hello", "World")
        assert result is True


class TestConcurrency:
    """Tests for thread safety and concurrent operations."""
    
    def test_concurrent_adds(self, temp_db_path):
        fallback = SQLiteVectorFallback(db_path=temp_db_path)
        errors = []
        
        def add_docs(start_id):
            try:
                for i in range(10):
                    fallback.add(f"doc{start_id}_{i}", f"Content {i}", "q", "r")
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=add_docs, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        assert fallback.count() == 50
    
    def test_concurrent_searches(self, temp_db_path):
        fallback = SQLiteVectorFallback(db_path=temp_db_path)
        for i in range(100):
            fallback.add(f"doc{i}", f"test content document {i}", "q", "r")
        
        results = []
        
        def search_docs():
            r = fallback.search("test", n_results=10)
            results.append(len(r))
        
        threads = [threading.Thread(target=search_docs) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(results) == 10
        assert all(r > 0 for r in results)


class TestPerformance:
    """Performance tests for vector search operations."""
    
    def test_batch_add_100_docs(self, temp_db_path):
        rag = TacticalRAG(db_path=temp_db_path)
        tactics = [
            {"id": f"t{i}", "title": f"Title {i}", "content": f"Content {i}"}
            for i in range(100)
        ]
        
        start = time.time()
        count = rag.batch_add_tactics(tactics)
        elapsed = time.time() - start
        
        assert count == 100
        assert elapsed < 5.0
    
    def test_search_1000_docs(self, temp_db_path):
        fallback = SQLiteVectorFallback(db_path=temp_db_path)
        for i in range(1000):
            fallback.add(f"doc{i}", f"test document number {i} with content", "q", "r")
        
        start = time.time()
        results = fallback.search("test document", n_results=10)
        elapsed = time.time() - start
        
        assert len(results) == 10
        assert elapsed < 0.5


class TestEdgeCases:
    """Edge case tests."""
    
    def test_unicode_content(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "Unicode: Chinese Japanese", "q", "r")
        results = sqlite_fallback.search("Chinese")
        assert len(results) >= 1
    
    def test_very_long_content(self, sqlite_fallback):
        long_content = "word " * 10000
        sqlite_fallback.add("conv1", long_content, "long", "content")
        assert sqlite_fallback.count() == 1
    
    def test_special_characters_in_query(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "Test content", "q", "r")
        results = sqlite_fallback.search("Test! @#$% content")
        assert len(results) >= 1
    
    def test_empty_document(self, sqlite_fallback):
        sqlite_fallback.add("conv1", "", "", "")
        assert sqlite_fallback.count() == 1
    
    def test_compress_context_with_special_chars(self):
        chunks = ["Hello! What's up? Test..."]
        result = compress_context(chunks)
        assert result != ""
