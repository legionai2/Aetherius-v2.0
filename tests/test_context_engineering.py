"""
Comprehensive Test Suite for Context Engineering (Prompt #4)
Tests context window management, compression, RAG integration, and token optimization.
"""

import pytest
import json
import os
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime


class TestContextCompression:
    """Tests for context compression and token management."""

    def test_compress_context_basic(self):
        """Test basic context compression functionality."""
        from jarvis.classes.vector_search import compress_context
        
        chunks = [
            "This is a critical piece of information about the mission.",
            "The enemy position was located at coordinates 123,456.",
            "Weather conditions are favorable for the operation.",
            "All units must maintain radio silence during approach."
        ]
        
        compressed = compress_context(chunks, max_tokens=50)
        
        assert compressed is not None
        assert len(compressed) > 0
        assert len(compressed) <= 50 * 4  # ~4 chars per token
        print(f"[COMPRESS] Original: {sum(len(c) for c in chunks)} chars → Compressed: {len(compressed)} chars")

    def test_compress_context_empty_input(self):
        """Test compression with empty input."""
        from jarvis.classes.vector_search import compress_context
        
        assert compress_context([]) == ""
        assert compress_context(None) == "" or compress_context(None) is None

    def test_compress_context_preserves_keywords(self):
        """Test that compression preserves critical keywords."""
        from jarvis.classes.vector_search import compress_context
        
        chunks = [
            "Critical mission objectives must be achieved.",
            "The enemy is heavily fortified at the target location.",
            "All units should proceed with extreme caution.",
            "Random filler text that is not important at all."
        ]
        
        compressed = compress_context(chunks, max_tokens=100)
        
        # Critical keywords should be preserved
        assert any(kw in compressed.lower() for kw in ['critical', 'mission', 'enemy', 'caution'])
        print(f"[COMPRESS] Preserved keywords: {compressed[:200]}...")

    def test_compress_context_respects_token_limit(self):
        """Test that compression respects maximum token budget."""
        from jarvis.classes.vector_search import compress_context
        
        # Generate large chunks
        chunks = [f"This is sentence number {i} with some content." for i in range(100)]
        
        for token_limit in [100, 500, 1000]:
            compressed = compress_context(chunks, max_tokens=token_limit)
            char_limit = token_limit * 4
            assert len(compressed) <= char_limit
            print(f"[COMPRESS] Token limit {token_limit}: {len(compressed)} chars (limit: {char_limit})")

    def test_compress_context_sentence_extraction(self):
        """Test that compression extracts complete sentences."""
        from jarvis.classes.vector_search import compress_context
        
        chunks = [
            "First sentence. Second sentence. Third sentence.",
            "Fourth sentence. Fifth sentence. Sixth sentence."
        ]
        
        compressed = compress_context(chunks, max_tokens=50)
        
        # Should contain complete sentences (ends with punctuation)
        sentences = [s.strip() for s in compressed.split('.') if s.strip()]
        assert len(sentences) > 0
        print(f"[COMPRESS] Extracted {len(sentences)} complete sentences")


class TestQueryComplexity:
    """Tests for query complexity analysis."""

    def test_compute_query_complexity_simple(self):
        """Test complexity computation for simple queries."""
        from jarvis.classes.vector_search import compute_query_complexity
        
        simple_queries = [
            "What is the weather?",
            "Hello",
            "Show me tasks"
        ]
        
        for query in simple_queries:
            complexity = compute_query_complexity(query)
            assert 0.0 <= complexity <= 1.0
            assert complexity < 0.5  # Simple queries should score low
            print(f"[COMPLEXITY] '{query}' → {complexity:.3f} (simple)")

    def test_compute_query_complexity_complex(self):
        """Test complexity computation for complex queries."""
        from jarvis.classes.vector_search import compute_query_complexity
        
        complex_queries = [
            "Analyze the tactical situation and provide reconnaissance data for flanking maneuver",
            "Coordinate suppression fire while maintaining bounding overwatch formation",
            "Execute strategic objective with ambush tactics and fallback positions"
        ]
        
        for query in complex_queries:
            complexity = compute_query_complexity(query)
            assert 0.0 <= complexity <= 1.0
            assert complexity > 0.5  # Complex queries should score high
            print(f"[COMPLEXITY] '{query[:50]}...' → {complexity:.3f} (complex)")

    def test_compute_query_complexity_edge_cases(self):
        """Test complexity with edge cases."""
        from jarvis.classes.vector_search import compute_query_complexity
        
        assert compute_query_complexity("") == 0.0
        assert compute_query_complexity("a") >= 0.0
        assert compute_query_complexity("a " * 100) <= 1.0
        print("[COMPLEXITY] Edge cases handled correctly")


class TestDynamicThreshold:
    """Tests for dynamic threshold adjustment."""

    def test_dynamic_threshold_simple_query(self):
        """Test that simple queries get higher thresholds."""
        from jarvis.classes.vector_search import dynamic_threshold
        
        simple_query = "What is the weather?"
        threshold = dynamic_threshold(simple_query)
        
        assert threshold >= 0.18  # Should be at or above base
        print(f"[THRESHOLD] Simple query: '{simple_query}' → {threshold:.3f} (higher for precision)")

    def test_dynamic_threshold_complex_query(self):
        """Test that complex queries get lower thresholds."""
        from jarvis.classes.vector_search import dynamic_threshold
        
        complex_query = "Analyze tactical reconnaissance for flanking maneuver with suppression"
        threshold = dynamic_threshold(complex_query)
        
        assert threshold <= 0.18  # Should be at or below base
        print(f"[THRESHOLD] Complex query: '{complex_query[:40]}...' → {threshold:.3f} (lower for recall)")

    def test_dynamic_threshold_disabled(self):
        """Test threshold behavior when dynamic adjustment is disabled."""
        from jarvis.classes.vector_search import dynamic_threshold
        
        with patch.dict('os.environ', {'AETHERIUS_DYNAMIC_THRESHOLD': 'false'}):
            threshold = dynamic_threshold("any query here")
            assert threshold == 0.18  # Should return base threshold
            print("[THRESHOLD] Dynamic threshold disabled - using base value")

    def test_dynamic_threshold_bounds(self):
        """Test that thresholds stay within valid bounds."""
        from jarvis.classes.vector_search import dynamic_threshold
        
        # Generate extreme queries
        extreme_simple = "a"
        extreme_complex = "tactical strategic reconnaissance suppression flanking maneuver coordinate ambush " * 10
        
        threshold_simple = dynamic_threshold(extreme_simple)
        threshold_complex = dynamic_threshold(extreme_complex)
        
        assert 0.10 <= threshold_simple <= 0.30
        assert 0.10 <= threshold_complex <= 0.30
        print(f"[THRESHOLD] Bounds enforced: {threshold_simple:.3f}, {threshold_complex:.3f}")


class TestTacticalRAGContext:
    """Tests for Tactical RAG context management."""

    @pytest.fixture
    def rag_system(self, tmp_path):
        """Create a TacticalRAG instance for testing."""
        from jarvis.classes.vector_search import TacticalRAG
        db_path = str(tmp_path / "test_tactics.db")
        return TacticalRAG(db_path=db_path)

    def test_rag_search_returns_compressed_context(self, rag_system):
        """Test that RAG search includes compressed context."""
        # Add some tactical documents
        rag_system.add_tactic(
            "tactic_001",
            "Flanking Maneuver",
            "A flanking maneuver involves moving forces to the side of an enemy position to attack from an unexpected direction.",
            keywords=["flanking", "maneuver", "tactics"]
        )
        
        result = rag_system.search("flanking maneuver", n_results=5, compress=True)
        
        assert 'compressed_context' in result
        assert isinstance(result['compressed_context'], str)
        print(f"[RAG] Compressed context: {result['compressed_context'][:100]}...")

    def test_rag_search_respects_threshold(self, rag_system):
        """Test that RAG search uses dynamic threshold."""
        rag_system.add_tactic("tactic_002", "Test Tactic", "Test content", keywords=["test"])
        
        result = rag_system.search("complex tactical reconnaissance", n_results=5)
        
        assert 'threshold_used' in result
        assert 'query_complexity' in result
        assert 0.10 <= result['threshold_used'] <= 0.30
        print(f"[RAG] Threshold: {result['threshold_used']:.3f}, Complexity: {result['query_complexity']:.3f}")

    def test_rag_hybrid_search_combines_scores(self, rag_system):
        """Test that hybrid search combines keyword and vector scores."""
        rag_system.add_tactic("tactic_003", "Ambush Tactics", "Ambush requires stealth", keywords=["ambush"])
        
        results = rag_system.hybrid_search("ambush tactics", n_results=5)
        
        for r in results:
            assert 'combined_score' in r or 'score' in r
        print(f"[RAG] Hybrid search returned {len(results)} results")

    def test_rag_batch_add_performance(self, rag_system):
        """Test batch add for large document sets."""
        tactics = [
            {
                'id': f'batch_{i}',
                'title': f'Tactic {i}',
                'content': f'Content for tactic {i}',
                'keywords': [f'keyword{i}']
            }
            for i in range(100)
        ]
        
        start = datetime.now()
        count = rag_system.batch_add_tactics(tactics)
        duration = (datetime.now() - start).total_seconds()
        
        assert count == 100
        assert duration < 5.0  # Should complete in reasonable time
        print(f"[RAG] Batch added {count} tactics in {duration:.2f}s")


class TestVectorSearchContext:
    """Tests for VectorSearch context management."""

    @pytest.fixture
    def vector_search(self):
        """Create VectorSearch instance."""
        from jarvis.classes.vector_search import VectorSearch
        return VectorSearch()

    def test_vector_search_adds_conversation(self, vector_search):
        """Test adding conversation to vector database."""
        success = vector_search.add_conversation(
            query="What are tactical formations?",
            reply="Tactical formations include line, column, wedge, and echelon.",
            conversation_id="test_001"
        )
        
        assert success is True
        print("[VECTOR] Conversation added successfully")

    def test_vector_search_batch_add(self, vector_search):
        """Test batch adding multiple conversations."""
        conversations = [
            ("Query 1", "Reply 1", f"conv_{i}")
            for i in range(50)
        ]
        
        count = vector_search.batch_add_conversations(conversations)
        
        assert count == 50
        print(f"[VECTOR] Batch added {count} conversations")

    def test_vector_search_caching(self, vector_search):
        """Test that search results are cached."""
        vector_search.add_conversation(
            "test query for caching",
            "test reply",
            "cache_test_001"
        )
        
        # First search
        result1 = vector_search.search("test query", n_results=5)
        
        # Second search (should hit cache)
        result2 = vector_search.search("test query", n_results=5)
        
        cache_info = vector_search.search_cached.cache_info()
        assert cache_info.hits >= 1
        print(f"[VECTOR] Cache hits: {cache_info.hits}, misses: {cache_info.misses}")

    def test_vector_search_parallel_similarity(self, vector_search):
        """Test parallel similarity search with large document set."""
        documents = [f"Document {i} with some tactical content" for i in range(200)]
        
        results = vector_search.parallel_similarity_search(
            query="tactical content",
            documents=documents,
            top_k=10,
            use_multiprocessing=True
        )
        
        assert len(results) <= 10
        assert all(isinstance(r, tuple) and len(r) == 2 for r in results)
        print(f"[VECTOR] Parallel search returned {len(results)} results from {len(documents)} docs")


class TestLLMPoolerContext:
    """Tests for LLM Pooler context handling."""

    @patch('jarvis.classes.llm_pooler._call_llm')
    def test_pooler_handles_context_limits(self, mock_call):
        """Test that pooler respects context limits."""
        from jarvis.classes.llm_pooler import pool_llms
        
        mock_call.return_value = {
            "provider": "grok",
            "response": "Test response",
            "error": None,
            "latency_ms": 100
        }
        
        # Test with very long prompt
        long_prompt = "Context " * 10000  # Simulate large context
        
        with patch.dict('os.environ', {'XAI_API_KEY': 'test_key'}):
            result = pool_llms(long_prompt, providers=["grok"])
        
        assert 'responses' in result
        print(f"[POOLER] Handled long context ({len(long_prompt)} chars)")

    @patch('jarvis.classes.llm_pooler._call_llm')
    def test_pooler_async_context_handling(self, mock_call):
        """Test async pooler context management."""
        from jarvis.classes.llm_pooler import run_pool_async
        
        mock_call.return_value = {
            "provider": "grok",
            "response": "Async response",
            "error": None,
            "latency_ms": 50
        }
        
        with patch.dict('os.environ', {'XAI_API_KEY': 'test_key'}):
            result = run_pool_async("Test prompt", providers=["grok"])
        
        assert 'responses' in result
        assert 'metrics' in result
        print("[POOLER] Async context handling successful")


class TestOODAContextManagement:
    """Tests for OODA loop context management."""

    def test_ooda_loop_preserves_context(self):
        """Test that OODA loop maintains context through iterations."""
        from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext
        
        context = ReasoningContext(
            query="Execute tactical maneuver",
            tools=["search", "analyze"],
            constraints=["no_casualties"],
            history=[
                {"action": "recon", "result": "enemy_spotted"},
                {"action": "plan", "result": "route_calculated"}
            ]
        )
        
        result = OODA_loop("Execute maneuver", context=context)
        
        assert result.observation is not None
        assert result.orientation is not None
        assert len(context.history) == 2  # History preserved
        print(f"[OODA] Context preserved: {len(context.history)} history items")

    def test_ooda_loop_context_with_hypotheses(self):
        """Test OODA loop generates and maintains hypotheses."""
        from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext
        
        context = ReasoningContext(
            query="Analyze error condition",
            hypotheses=["config_error", "network_failure"]
        )
        
        result = OODA_loop("Analyze error", context=context)
        
        assert 'hypotheses' in result.orientation
        assert len(result.orientation['hypotheses']) > 0
        print(f"[OODA] Generated {len(result.orientation['hypotheses'])} hypotheses")

    def test_meta_prompt_refine_adds_context(self):
        """Test that meta-prompting adds contextual refinements."""
        from jarvis.classes.reasoning_manager import meta_prompt_refine
        
        context = {
            'constraints': ['no_external_calls', 'offline_mode'],
            'preferences': ['concise_output', 'technical_detail']
        }
        
        refined = meta_prompt_refine("Analyze the system", context=context)
        
        assert 'constraints' in refined.lower()
        assert 'preferences' in refined.lower()
        print(f"[META] Refined prompt: {refined[:100]}...")


class TestContextIntegration:
    """Integration tests for context management across components."""

    def test_rag_to_llm_context_flow(self, tmp_path):
        """Test context flowing from RAG to LLM pooler."""
        from jarvis.classes.vector_search import TacticalRAG, compress_context
        
        # Simulate RAG retrieval with temp file
        db_path = str(tmp_path / "test_rag.db")
        rag = TacticalRAG(db_path=db_path)
        rag.add_tactic("int_001", "Test", "Content for context flow test", keywords=["test"])
        
        result = rag.search("test", compress=True)
        compressed = result['compressed_context']
        
        # Verify compressed context is usable
        assert isinstance(compressed, str)
        assert len(compressed) < 10000  # Reasonable size for LLM
        print(f"[INTEGRATION] RAG→LLM context: {len(compressed)} chars")

    def test_vector_search_to_rag_context(self):
        """Test context from vector search feeding into RAG."""
        from jarvis.classes.vector_search import VectorSearch, TacticalRAG
        
        vs = VectorSearch()
        vs.add_conversation("Previous tactical query", "Previous tactical answer", "int_002")
        
        # Search for context
        search_result = vs.search("tactical", n_results=3)
        
        assert search_result is not None
        assert len(search_result) > 0
        print("[INTEGRATION] Vector→RAG context pipeline working")

    @patch('jarvis.classes.llm_pooler._call_llm')
    def test_full_context_pipeline(self, mock_call, tmp_path):
        """Test full context engineering pipeline."""
        from jarvis.classes.vector_search import VectorSearch, TacticalRAG, compress_context
        from jarvis.classes.llm_pooler import pool_llms
        from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext
        
        mock_call.return_value = {
            "provider": "grok",
            "response": "Pipeline test response",
            "error": None,
            "latency_ms": 100
        }
        
        # 1. Vector search for context
        vs = VectorSearch()
        vs.add_conversation("Context query", "Context answer", "pipeline_001")
        
        # 2. RAG retrieval with temp file
        db_path = str(tmp_path / "pipeline.db")
        rag = TacticalRAG(db_path=db_path)
        rag.add_tactic("pipe_001", "Test", "Pipeline content", keywords=["test"])
        rag_result = rag.search("test", compress=True)
        
        # 3. OODA reasoning
        context = ReasoningContext(query="Execute with context")
        ooda_result = OODA_loop("Execute", context=context)
        
        # 4. LLM pooler with compressed context
        with patch.dict('os.environ', {'XAI_API_KEY': 'test_key'}):
            final_result = pool_llms(
                f"Query with context: {rag_result['compressed_context'][:500]}",
                providers=["grok"]
            )
        
        assert final_result is not None
        print("[INTEGRATION] Full pipeline: Vector→RAG→OODA→LLM successful")


class TestContextEdgeCases:
    """Edge cases for context management."""

    def test_empty_context_handling(self):
        """Test handling of empty context."""
        from jarvis.classes.vector_search import compress_context
        
        assert compress_context([]) == ""
        result = compress_context(["", "", ""])
        # Empty strings joined produce separator-only result or empty
        assert result is not None
        print("[EDGE] Empty context handled gracefully")

    def test_extremely_large_context(self):
        """Test handling of extremely large context."""
        from jarvis.classes.vector_search import compress_context
        
        huge_chunks = [f"Sentence {i}. " * 100 for i in range(1000)]
        compressed = compress_context(huge_chunks, max_tokens=1000)
        
        assert len(compressed) <= 1000 * 4
        print(f"[EDGE] Huge context compressed from {sum(len(c) for c in huge_chunks)} to {len(compressed)} chars")

    def test_unicode_in_context(self):
        """Test handling of unicode characters in context."""
        from jarvis.classes.vector_search import compress_context
        
        unicode_chunks = [
            "Tactical manœuvre with émphasis",
            "Coördination required: ñ, ü, é",
            "日本語のコンテキスト"
        ]
        
        compressed = compress_context(unicode_chunks)
        assert compressed is not None
        print(f"[EDGE] Unicode context: {compressed[:100]}...")

    def test_special_characters_in_context(self):
        """Test handling of special characters."""
        from jarvis.classes.vector_search import compress_context
        
        special_chunks = [
            "Code snippet: if (x > 5) { return true; }",
            "Math: 2 + 2 = 4, π ≈ 3.14",
            "Symbols: @#$%^&*()_+-=[]{}|;:',.<>?/"
        ]
        
        compressed = compress_context(special_chunks)
        assert compressed is not None
        print("[EDGE] Special characters handled correctly")


if __name__ == "__main__":
    print("=" * 80)
    print("CONTEXT ENGINEERING TEST SUITE (PROMPT #4)")
    print("=" * 80)
    pytest.main([__file__, "-v", "--tb=short"])
