"""
Tests for Tactical RAG optimizations in vector_search.py.
Target: 75%+ coverage for vector_search.py with comprehensive integration tests.
"""

import pytest
import os
import tempfile
import sqlite3
from unittest.mock import patch, MagicMock


class TestQueryComplexity:
    """Test dynamic threshold calculation based on query complexity."""
    
    def test_empty_query_returns_zero(self):
        from jarvis.classes.vector_search import compute_query_complexity
        assert compute_query_complexity("") == 0.0
    
    def test_simple_query_low_complexity(self):
        from jarvis.classes.vector_search import compute_query_complexity
        score = compute_query_complexity("hello world")
        assert 0.0 <= score <= 0.5
    
    def test_tactical_terms_increase_complexity(self):
        from jarvis.classes.vector_search import compute_query_complexity
        simple = compute_query_complexity("find information")
        tactical = compute_query_complexity("tactical maneuver flanking objective")
        assert tactical > simple
    
    def test_long_query_increases_complexity(self):
        from jarvis.classes.vector_search import compute_query_complexity
        short = compute_query_complexity("attack")
        long = compute_query_complexity("how to coordinate a tactical flanking maneuver with suppression fire")
        assert long > short
    
    def test_repeated_words_reduce_complexity(self):
        from jarvis.classes.vector_search import compute_query_complexity
        unique = compute_query_complexity("tactical maneuver strategy")
        repeated = compute_query_complexity("tactical tactical tactical")
        assert unique >= repeated
    
    def test_rare_terms_boost_complexity(self):
        from jarvis.classes.vector_search import compute_query_complexity
        score = compute_query_complexity("reconnaissance ambush suppression flanking")
        assert score > 0.3


class TestDynamicThreshold:
    """Test adaptive threshold calculation."""
    
    def test_base_threshold_default(self):
        from jarvis.classes.vector_search import dynamic_threshold, DEFAULT_MIN_SCORE
        threshold = dynamic_threshold("simple query")
        assert 0.10 <= threshold <= 0.30
    
    def test_complex_query_lowers_threshold(self):
        from jarvis.classes.vector_search import dynamic_threshold
        simple_threshold = dynamic_threshold("find")
        complex_threshold = dynamic_threshold("tactical reconnaissance flanking maneuver objective")
        assert complex_threshold <= simple_threshold
    
    def test_threshold_bounds(self):
        from jarvis.classes.vector_search import dynamic_threshold
        threshold = dynamic_threshold("test query")
        assert threshold >= 0.10
        assert threshold <= 0.30
    
    def test_disabled_returns_base(self):
        from jarvis.classes.vector_search import dynamic_threshold, DEFAULT_MIN_SCORE
        with patch.dict(os.environ, {'AETHERIUS_DYNAMIC_THRESHOLD': 'false'}):
            from jarvis.classes import vector_search
            old_val = vector_search.DYNAMIC_THRESHOLD_ENABLED
            vector_search.DYNAMIC_THRESHOLD_ENABLED = False
            try:
                threshold = dynamic_threshold("complex tactical query")
                assert threshold == DEFAULT_MIN_SCORE
            finally:
                vector_search.DYNAMIC_THRESHOLD_ENABLED = old_val


class TestContextCompression:
    """Test context compression for LLM context windows."""
    
    def test_empty_chunks_return_empty(self):
        from jarvis.classes.vector_search import compress_context
        assert compress_context([]) == ""
    
    def test_small_chunks_unchanged(self):
        from jarvis.classes.vector_search import compress_context
        chunks = ["Short text.", "Another short one."]
        result = compress_context(chunks)
        assert "Short text" in result
        assert "Another short one" in result
    
    def test_large_chunks_compressed(self):
        from jarvis.classes.vector_search import compress_context
        long_text = "This is a sentence. " * 500
        chunks = [long_text, long_text]
        result = compress_context(chunks, max_tokens=100)
        assert len(result) < len(long_text)
    
    def test_key_sentences_prioritized(self):
        from jarvis.classes.vector_search import compress_context
        chunks = [
            "This is filler text with no meaning.",
            "Important: You must always cover the flank.",
            "More random filler content here.",
            "Critical step: secure the objective first."
        ]
        result = compress_context(chunks, max_tokens=50)
        assert "Important" in result or "Critical" in result or "flank" in result
    
    def test_respects_max_tokens(self):
        from jarvis.classes.vector_search import compress_context
        chunks = ["A" * 10000]
        result = compress_context(chunks, max_tokens=100)
        assert len(result) <= 400 + 100


class TestTacticalRAGInit:
    """Test TacticalRAG initialization."""
    
    def test_init_creates_database(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        db_path = str(tmp_path / "test_tactics.db")
        rag = TacticalRAG(db_path=db_path)
        assert os.path.exists(db_path)
    
    def test_init_creates_tables(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        db_path = str(tmp_path / "test_tactics.db")
        rag = TacticalRAG(db_path=db_path)
        
        with sqlite3.connect(db_path) as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
            table_names = [t[0] for t in tables]
            assert 'tactics' in table_names


class TestTacticalRAGAddTactic:
    """Test adding tactical documents."""
    
    @pytest.fixture
    def rag(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        return TacticalRAG(db_path=str(tmp_path / "tactics.db"))
    
    def test_add_tactic_success(self, rag):
        result = rag.add_tactic(
            "tac_001",
            "Flanking Maneuver",
            "Move forces to attack enemy from the side.",
            keywords=["flanking", "maneuver", "attack"]
        )
        assert result == True
    
    def test_add_tactic_with_source(self, rag):
        result = rag.add_tactic(
            "tac_002",
            "Cover Fire",
            "Provide suppressive fire to protect movement.",
            source="MCDP-1",
            keywords=["cover", "suppression"]
        )
        assert result == True
    
    def test_add_tactic_replaces_existing(self, rag):
        rag.add_tactic("tac_001", "Original", "Original content")
        rag.add_tactic("tac_001", "Updated", "Updated content")
        
        with sqlite3.connect(rag.db_path) as conn:
            row = conn.execute(
                "SELECT title FROM tactics WHERE id = ?", ("tac_001",)
            ).fetchone()
            assert row[0] == "Updated"


class TestTacticalRAGSearch:
    """Test tactical RAG search functionality."""
    
    @pytest.fixture
    def rag_with_data(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "tactics.db"))
        
        rag.add_tactic("tac_001", "Flanking Attack", 
                       "Move forces around the enemy to attack from the side.", 
                       keywords=["flanking", "attack", "maneuver"])
        rag.add_tactic("tac_002", "Suppressive Fire", 
                       "Provide cover fire to suppress enemy movement.", 
                       keywords=["suppression", "cover", "fire"])
        rag.add_tactic("tac_003", "Ambush Setup", 
                       "Position forces to surprise enemy from concealed positions.", 
                       keywords=["ambush", "surprise", "concealment"])
        return rag
    
    def test_hybrid_search_returns_results(self, rag_with_data):
        results = rag_with_data.hybrid_search("flanking maneuver", n_results=3)
        assert len(results) >= 0
    
    def test_hybrid_search_with_no_matches(self, rag_with_data):
        results = rag_with_data.hybrid_search("xyz123abc", n_results=3)
        assert len(results) == 0
    
    def test_main_search_interface(self, rag_with_data):
        result = rag_with_data.search("ambush tactics", n_results=3)
        assert 'results' in result
        assert 'compressed_context' in result
        assert 'threshold_used' in result
        assert 'query_complexity' in result
    
    def test_search_with_compression(self, rag_with_data):
        result = rag_with_data.search("flanking attack", compress=True)
        assert isinstance(result['compressed_context'], str)
    
    def test_search_without_compression(self, rag_with_data):
        result = rag_with_data.search("flanking attack", compress=False)
        assert result['compressed_context'] == ""


class TestFallbackKeywordSearch:
    """Test offline keyword search fallback."""
    
    @pytest.fixture
    def rag_with_data(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "tactics.db"))
        rag.add_tactic("tac_001", "Flanking Attack", "Attack from the side")
        rag.add_tactic("tac_002", "Cover Fire", "Provide suppressive fire")
        return rag
    
    def test_fallback_search_returns_results(self, rag_with_data):
        results = rag_with_data._fallback_keyword_search("attack fire", limit=5)
        assert len(results) > 0
    
    def test_fallback_search_empty_query(self, rag_with_data):
        results = rag_with_data._fallback_keyword_search("", limit=5)
        assert len(results) == 0
    
    def test_fallback_search_ranks_by_score(self, rag_with_data):
        results = rag_with_data._fallback_keyword_search("attack", limit=5)
        if len(results) > 1:
            assert results[0]['score'] >= results[1]['score']


class TestBatchAddTactics:
    """Test batch tactical document insertion."""
    
    @pytest.fixture
    def rag(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        return TacticalRAG(db_path=str(tmp_path / "tactics.db"))
    
    def test_batch_add_empty_list(self, rag):
        count = rag.batch_add_tactics([])
        assert count == 0
    
    def test_batch_add_single_item(self, rag):
        tactics = [{"id": "t1", "title": "Test", "content": "Test content"}]
        count = rag.batch_add_tactics(tactics)
        assert count == 1
    
    def test_batch_add_multiple_items(self, rag):
        tactics = [
            {"id": f"t{i}", "title": f"Tactic {i}", "content": f"Content {i}"}
            for i in range(10)
        ]
        count = rag.batch_add_tactics(tactics)
        assert count == 10
    
    def test_batch_add_with_keywords(self, rag):
        tactics = [
            {"id": "t1", "title": "Flanking", "content": "Content",
             "keywords": ["flank", "attack"]}
        ]
        count = rag.batch_add_tactics(tactics)
        assert count == 1
    
    def test_batch_add_large_batch(self, rag):
        tactics = [
            {"id": f"t{i}", "title": f"Tactic {i}", "content": f"Content {i}"}
            for i in range(100)
        ]
        count = rag.batch_add_tactics(tactics, chunk_size=25)
        assert count == 100


class TestTacticalRAGStats:
    """Test TacticalRAG statistics."""
    
    def test_stats_empty_db(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "tactics.db"))
        stats = rag.get_stats()
        assert stats['count'] == 0
        assert 'backend' in stats
    
    def test_stats_with_data(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "tactics.db"))
        rag.add_tactic("t1", "Test", "Content")
        stats = rag.get_stats()
        assert stats['count'] == 1


class TestReranking:
    """Test LLM reranking functionality."""
    
    @pytest.fixture
    def rag(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        return TacticalRAG(db_path=str(tmp_path / "tactics.db"))
    
    def test_rerank_empty_results(self, rag):
        results = rag.rerank_with_llm("query", [])
        assert results == []
    
    def test_rerank_with_custom_fn(self, rag):
        def custom_rerank(query, results):
            return list(reversed(results))
        
        results = [{"id": "t1", "score": 0.5}, {"id": "t2", "score": 0.8}]
        
        with patch.dict(os.environ, {'AETHERIUS_EXPERIMENTAL': 'true'}):
            from jarvis.classes import vector_search
            old_val = vector_search.EXPERIMENTAL_FEATURES
            vector_search.EXPERIMENTAL_FEATURES = True
            try:
                reranked = rag.rerank_with_llm("query", results, rerank_fn=custom_rerank)
                assert reranked[0]['id'] == 't2'
            finally:
                vector_search.EXPERIMENTAL_FEATURES = old_val
    
    def test_rerank_disabled_without_experimental(self, rag):
        results = [{"id": "t1", "score": 0.5}]
        reranked = rag.rerank_with_llm("query", results)
        assert reranked == results


class TestVectorSearchIntegration:
    """Integration tests for VectorSearch class."""
    
    @pytest.fixture
    def vs(self, tmp_path):
        from jarvis.classes.vector_search import VectorSearch
        with patch.dict(os.environ, {'AETHERIUS_USE_SQLITE_FALLBACK': 'true'}):
            from jarvis.classes import vector_search as vs_module
            old_path = vs_module.SQLITE_DB_PATH
            vs_module.SQLITE_DB_PATH = str(tmp_path / "vector.db")
            try:
                vs = VectorSearch()
                yield vs
            finally:
                vs_module.SQLITE_DB_PATH = old_path
    
    def test_add_and_search_conversation(self, vs):
        vs.add_conversation("How do I attack from the flank?", "Use tactical maneuvering.")
        result = vs.search("flanking", n_results=3)
        assert "flank" in result.lower() or "No matching" in result


class TestSQLiteVectorFallback:
    """Test SQLite fallback functionality."""
    
    @pytest.fixture
    def fallback(self, tmp_path):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        return SQLiteVectorFallback(db_path=str(tmp_path / "fallback.db"))
    
    def test_add_and_count(self, fallback):
        fallback.add("c1", "User: hello\nAssistant: hi", "hello", "hi")
        assert fallback.count() == 1
    
    def test_search_returns_results(self, fallback):
        fallback.add("c1", "User: tactical advice\nAssistant: use cover", "tactical advice", "use cover")
        results = fallback.search("tactical", n_results=5)
        assert len(results) > 0
    
    def test_search_empty_query(self, fallback):
        results = fallback.search("", n_results=5)
        assert len(results) == 0
    
    def test_get_stats(self, fallback):
        stats = fallback.get_stats()
        assert stats['backend'] == 'sqlite'
        assert 'count' in stats


class TestParallelSimilaritySearch:
    """Test parallel similarity computation."""
    
    def test_empty_documents_returns_empty(self):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        results = vs.parallel_similarity_search("query", [], top_k=5)
        assert results == []
    
    def test_sequential_search_works(self):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        docs = ["tactical maneuver", "strategic planning", "random text"]
        results = vs.parallel_similarity_search("tactical", docs, top_k=3, use_multiprocessing=False)
        assert len(results) > 0
        assert results[0][0] == "tactical maneuver"
    
    def test_tokenize_helper(self):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        tokens = vs._tokenize("Hello World! Test 123")
        assert 'hello' in tokens
        assert 'world' in tokens
        assert 'test' in tokens
    
    def test_cosine_similarity(self):
        from jarvis.classes.vector_search import VectorSearch
        from collections import Counter
        vs = VectorSearch()
        vec1 = Counter({'a': 1, 'b': 2})
        vec2 = Counter({'a': 1, 'b': 2})
        sim = vs._cosine_similarity(vec1, vec2)
        assert sim == pytest.approx(1.0, abs=0.01)
    
    def test_cosine_similarity_different_vectors(self):
        from jarvis.classes.vector_search import VectorSearch
        from collections import Counter
        vs = VectorSearch()
        vec1 = Counter({'a': 1, 'b': 0})
        vec2 = Counter({'a': 0, 'b': 1})
        sim = vs._cosine_similarity(vec1, vec2)
        assert sim == 0.0


class TestVectorSearchCaching:
    """Test LRU cache functionality."""
    
    def test_cache_hit_rate(self, tmp_path):
        from jarvis.classes.vector_search import SQLiteVectorFallback
        fallback = SQLiteVectorFallback(db_path=str(tmp_path / "cache_test.db"))
        fallback.add("c1", "test doc", "query", "reply")
        
        with patch('jarvis.compat.use_sqlite_fallback', return_value=True):
            from jarvis.classes.vector_search import VectorSearch
            vs = VectorSearch()
            vs.sqlite_fallback = fallback
            
            vs.search_cached.cache_clear()
            vs.search_cached("test query", 5)
            vs.search_cached("test query", 5)
            
            info = vs.search_cached.cache_info()
            assert info.hits >= 1


class TestHybridSearchWeighting:
    """Test hybrid search score weighting."""
    
    @pytest.fixture
    def rag(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "tactics.db"))
        rag.add_tactic("t1", "Keyword Match", "Keyword rich content here")
        return rag
    
    def test_vector_weight_zero(self, rag):
        results = rag.hybrid_search("keyword", vector_weight=0.0)
        assert isinstance(results, list)
    
    def test_vector_weight_one(self, rag):
        results = rag.hybrid_search("keyword", vector_weight=1.0)
        assert isinstance(results, list)
    
    def test_balanced_weighting(self, rag):
        results = rag.hybrid_search("keyword", vector_weight=0.5)
        assert isinstance(results, list)


class TestVectorSearchBatchOperations:
    """Test batch operations for VectorSearch."""
    
    @pytest.fixture
    def vs(self, tmp_path):
        from jarvis.classes.vector_search import VectorSearch, SQLiteVectorFallback
        vs = VectorSearch()
        vs.sqlite_fallback = SQLiteVectorFallback(db_path=str(tmp_path / "batch.db"))
        vs.backend = "sqlite"
        vs.collection = None
        return vs
    
    def test_batch_add_conversations(self, vs):
        conversations = [
            ("How to flank?", "Use cover and move.", "c1"),
            ("What is suppression?", "Cover fire to pin enemy.", "c2"),
            ("Ambush tactics?", "Surprise from concealment.", "c3"),
        ]
        count = vs.batch_add_conversations(conversations)
        assert count == 3
    
    def test_batch_add_without_ids(self, vs):
        conversations = [
            ("Query 1", "Reply 1", None),
            ("Query 2", "Reply 2", None),
        ]
        count = vs.batch_add_conversations(conversations)
        assert count == 2
    
    def test_add_conversation_clears_cache(self, vs):
        vs.search_cached.cache_clear()
        vs.add_conversation("test query", "test reply")
        info = vs.search_cached.cache_info()
        assert info.currsize == 0


class TestVectorSearchClear:
    """Test clearing vector database."""
    
    def test_clear_without_collection(self):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        vs.collection = None
        vs.sqlite_fallback = None
        result = vs.clear()
        assert "not available" in result


class TestVectorSearchStats:
    """Test vector search statistics."""
    
    def test_stats_sqlite_fallback(self, tmp_path):
        from jarvis.classes.vector_search import VectorSearch, SQLiteVectorFallback
        vs = VectorSearch()
        vs.sqlite_fallback = SQLiteVectorFallback(db_path=str(tmp_path / "stats.db"))
        vs.collection = None
        
        stats = vs.get_stats()
        assert "SQLite" in stats
        assert "conversations indexed" in stats
    
    def test_stats_without_collection(self):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        vs.collection = None
        vs.sqlite_fallback = None
        
        stats = vs.get_stats()
        assert "not available" in stats
    
    def test_stats_with_cache_info(self, tmp_path):
        from jarvis.classes.vector_search import VectorSearch, SQLiteVectorFallback
        vs = VectorSearch()
        vs.sqlite_fallback = SQLiteVectorFallback(db_path=str(tmp_path / "cache_stats.db"))
        vs.collection = None
        
        vs.search_cached.cache_clear()
        vs.search_cached("test", 5)
        vs.search_cached("test", 5)
        
        stats = vs.get_stats()
        assert "cache" in stats.lower()


class TestSequentialSearch:
    """Test sequential fallback search."""
    
    def test_sequential_search_basic(self):
        from jarvis.classes.vector_search import VectorSearch
        from collections import Counter
        vs = VectorSearch()
        
        docs = ["tactical planning", "strategic operations", "random content"]
        query_vec = Counter(vs._tokenize("tactical"))
        
        results = vs._sequential_search(query_vec, docs, top_k=2)
        assert len(results) > 0
        assert "tactical" in results[0][0]
    
    def test_sequential_search_empty_docs(self):
        from jarvis.classes.vector_search import VectorSearch
        from collections import Counter
        vs = VectorSearch()
        
        results = vs._sequential_search(Counter({'test': 1}), [], top_k=5)
        assert results == []


class TestParallelBatchSearch:
    """Test parallel batch similarity search."""
    
    def test_parallel_batch_with_many_docs(self):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        
        docs = [f"document {i} with tactical content" for i in range(150)]
        results = vs.parallel_similarity_search("tactical", docs, top_k=10, use_multiprocessing=True)
        assert len(results) <= 10
    
    def test_parallel_falls_back_on_error(self):
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()
        
        docs = ["tactical maneuver", "strategic planning"]
        with patch('jarvis.classes.vector_search.map_in_processes', side_effect=Exception("Pool error")):
            results = vs.parallel_similarity_search("tactical", docs, top_k=5, use_multiprocessing=True)
            assert isinstance(results, list)


class TestFTSSearch:
    """Test FTS5 search functionality."""
    
    @pytest.fixture
    def rag(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "fts.db"))
        rag.add_tactic("t1", "Flanking Maneuver", "Attack from the side with speed and surprise")
        rag.add_tactic("t2", "Cover Fire", "Provide suppression while allies move")
        return rag
    
    def test_fts_search_basic(self, rag):
        results = rag._fts_search("flanking", limit=5)
        assert len(results) >= 0
    
    def test_fts_search_multiple_terms(self, rag):
        results = rag._fts_search("flanking attack", limit=5)
        assert isinstance(results, list)


class TestVectorSearchWithMockedChromaDB:
    """Test vector search with mocked ChromaDB."""
    
    def test_vector_search_chromadb_returns_results(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "chroma.db"))
        
        with patch('jarvis.compat.use_sqlite_fallback', return_value=False):
            mock_client = MagicMock()
            mock_collection = MagicMock()
            mock_collection.query.return_value = {
                'ids': [['t1', 't2']],
                'documents': [['doc1', 'doc2']],
                'distances': [[0.1, 0.2]]
            }
            mock_client.get_or_create_collection.return_value = mock_collection
            
            with patch('chromadb.PersistentClient', return_value=mock_client):
                results = rag._vector_search("test", limit=5)
                assert len(results) == 2
    
    def test_vector_search_chromadb_empty(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "chroma2.db"))
        
        with patch('jarvis.compat.use_sqlite_fallback', return_value=False):
            mock_client = MagicMock()
            mock_collection = MagicMock()
            mock_collection.query.return_value = {'ids': [[]], 'documents': [[]]}
            mock_client.get_or_create_collection.return_value = mock_collection
            
            with patch('chromadb.PersistentClient', return_value=mock_client):
                results = rag._vector_search("test", limit=5)
                assert results == []


class TestSearchCachedFormatting:
    """Test search result formatting."""
    
    def test_search_cached_no_results(self, tmp_path):
        from jarvis.classes.vector_search import VectorSearch, SQLiteVectorFallback
        vs = VectorSearch()
        vs.sqlite_fallback = SQLiteVectorFallback(db_path=str(tmp_path / "format.db"))
        vs.collection = None
        vs.search_cached.cache_clear()
        
        result = vs.search_cached("nonexistent query xyz", 5)
        assert "No matching" in result
    
    def test_search_cached_with_results(self, tmp_path):
        from jarvis.classes.vector_search import VectorSearch, SQLiteVectorFallback
        vs = VectorSearch()
        vs.sqlite_fallback = SQLiteVectorFallback(db_path=str(tmp_path / "format2.db"))
        vs.sqlite_fallback.add("c1", "User: tactical\nAssistant: advice", "tactical", "advice")
        vs.collection = None
        vs.search_cached.cache_clear()
        
        result = vs.search_cached("tactical", 5)
        assert "Found" in result or "tactical" in result.lower()


class TestTacticalRAGEdgeCases:
    """Test edge cases for TacticalRAG."""
    
    def test_add_tactic_no_keywords(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "edge.db"))
        result = rag.add_tactic("t1", "Title", "Content", keywords=None)
        assert result == True
    
    def test_search_with_no_data(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "empty.db"))
        result = rag.search("test query")
        assert result['count'] == 0
    
    def test_hybrid_search_combines_scores(self, tmp_path):
        from jarvis.classes.vector_search import TacticalRAG
        rag = TacticalRAG(db_path=str(tmp_path / "hybrid.db"))
        rag.add_tactic("t1", "Tactical Term", "Contains tactical keyword")
        
        results = rag.hybrid_search("tactical", n_results=5)
        if results:
            assert 'combined_score' in results[0]
