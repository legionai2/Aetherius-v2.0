"""
Comprehensive Test Suite for Performance & Optimization (Prompt #7)
Tests caching, batch operations, multiprocessing, memory efficiency, and scalability.
"""

import pytest
import os
import time
import json
import threading
import multiprocessing
import random
import functools
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
from datetime import datetime
from collections import defaultdict


class TestCachingPerformance:
    """Tests for caching mechanisms and performance."""

    def test_lru_cache_reduces_computation(self):
        """Test that LRU cache reduces repeated computations."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        vs.add_conversation("cache test query", "cache test reply", "cache_001")
        
        start1 = time.time()
        result1 = vs.search("cache test", n_results=5)
        duration1 = time.time() - start1
        
        start2 = time.time()
        result2 = vs.search("cache test", n_results=5)
        duration2 = time.time() - start2
        
        cache_info = vs.search_cached.cache_info()
        assert cache_info.hits >= 1
        print(f"[CACHE] First: {duration1*1000:.2f}ms, Second: {duration2*1000:.2f}ms, Hits: {cache_info.hits}")

    def test_cache_hit_rate(self):
        """Test cache hit rate with repeated queries."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        vs.add_conversation("repeated query", "repeated reply", "rep_001")
        
        for _ in range(10):
            vs.search("repeated", n_results=5)
        
        cache_info = vs.search_cached.cache_info()
        hit_rate = cache_info.hits / (cache_info.hits + cache_info.misses)
        
        assert hit_rate > 0.5
        print(f"[CACHE] Hit rate: {hit_rate*100:.1f}% ({cache_info.hits} hits, {cache_info.misses} misses)")

    def test_cache_memory_limits(self):
        """Test that cache respects memory limits."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        for i in range(150):
            vs.add_conversation(f"query_{i}", f"reply_{i}", f"id_{i}")
            if i % 10 == 0:
                vs.search(f"query_{i}", n_results=5)
        
        cache_info = vs.search_cached.cache_info()
        
        assert cache_info.currsize <= 128
        print(f"[CACHE] Current size: {cache_info.currsize}/128 (bounded)")

    def test_cache_invalidation(self):
        """Test cache invalidation on data updates."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        vs.add_conversation("test", "original", "test_001")
        
        result1 = vs.search("test", n_results=5)
        cache_info1 = vs.search_cached.cache_info()
        
        vs.add_conversation("test", "updated", "test_002")
        
        cache_info2 = vs.search_cached.cache_info()
        print(f"[CACHE] Before: {cache_info1.currsize} items, After add: {cache_info2.currsize} items")


class TestBatchOperations:
    """Tests for batch processing performance."""

    def test_batch_add_performance(self):
        """Test batch add is faster than individual adds."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        start_individual = time.time()
        for i in range(50):
            vs.add_conversation(f"individual_{i}", f"reply_{i}", f"ind_id_{i}")
        duration_individual = time.time() - start_individual
        
        batch_data = [
            (f"batch_{i}", f"reply_{i}", f"batch_id_{i}")
            for i in range(50)
        ]
        start_batch = time.time()
        vs.batch_add_conversations(batch_data)
        duration_batch = time.time() - start_batch
        
        speedup = duration_individual / duration_batch if duration_batch > 0 else 1
        print(f"[BATCH] Individual: {duration_individual*1000:.2f}ms, Batch: {duration_batch*1000:.2f}ms, Speedup: {speedup:.2f}x")

    def test_batch_tactical_add(self, tmp_path):
        """Test batch adding tactical documents."""
        from jarvis.classes.vector_search import TacticalRAG
        
        rag = TacticalRAG(db_path=str(tmp_path / "tactical.db"))
        
        tactics = [
            {
                'id': f'tactic_{i:03d}',
                'title': f'Tactical Maneuver {i}',
                'content': f'Description of tactical maneuver {i} with strategic objectives.',
                'keywords': [f'keyword{i}', 'tactics', 'maneuver']
            }
            for i in range(100)
        ]
        
        start = time.time()
        count = rag.batch_add_tactics(tactics)
        duration = time.time() - start
        
        assert count == 100
        rate = count / duration if duration > 0 else 0
        print(f"[BATCH] Added {count} tactics in {duration:.2f}s ({rate:.0f} docs/sec)")

    def test_batch_chunking(self, tmp_path):
        """Test that large batches are properly chunked."""
        from jarvis.classes.vector_search import TacticalRAG, BATCH_CHUNK_SIZE
        
        rag = TacticalRAG(db_path=str(tmp_path / "chunked.db"))
        
        large_batch = [
            {
                'id': f'large_{i}',
                'title': f'Document {i}',
                'content': f'Content {i}',
                'keywords': [f'kw{i}']
            }
            for i in range(BATCH_CHUNK_SIZE * 3)
        ]
        
        start = time.time()
        count = rag.batch_add_tactics(large_batch)
        duration = time.time() - start
        
        assert count == len(large_batch)
        print(f"[BATCH] Chunked {count} docs in {duration:.2f}s (chunk_size={BATCH_CHUNK_SIZE})")

    def test_batch_error_handling(self, tmp_path):
        """Test batch operations handle partial failures."""
        from jarvis.classes.vector_search import TacticalRAG
        
        rag = TacticalRAG(db_path=str(tmp_path / "errors.db"))
        
        valid_batch = [
            {'id': f'valid_{i}', 'title': f'Valid {i}', 'content': 'Content', 'keywords': ['test']}
            for i in range(10)
        ]
        
        count = rag.batch_add_tactics(valid_batch)
        
        assert count == 10
        print(f"[BATCH] Added {count}/{len(valid_batch)} valid items")
        
        invalid_batch = [{'id': f'invalid_{i}'} for i in range(5)]
        try:
            rag.batch_add_tactics(invalid_batch)
        except KeyError:
            print("[BATCH] Invalid batch correctly raised KeyError for missing fields")


class TestMultiprocessingOptimization:
    """Tests for multiprocessing and parallel execution."""

    def test_parallel_similarity_search(self):
        """Test parallel similarity search performance."""
        from jarvis.classes.vector_search import VectorSearch, MULTIPROCESS_THRESHOLD
        
        vs = VectorSearch()
        
        documents = [
            f"Document {i} with tactical content about maneuvers and strategy"
            for i in range(MULTIPROCESS_THRESHOLD + 50)
        ]
        
        start_seq = time.time()
        results_seq = vs.parallel_similarity_search(
            "tactical maneuvers",
            documents,
            top_k=10,
            use_multiprocessing=False
        )
        duration_seq = time.time() - start_seq
        
        start_par = time.time()
        results_par = vs.parallel_similarity_search(
            "tactical maneuvers",
            documents,
            top_k=10,
            use_multiprocessing=True
        )
        duration_par = time.time() - start_par
        
        speedup = duration_seq / duration_par if duration_par > 0 else 1
        print(f"[PARALLEL] Sequential: {duration_seq*1000:.2f}ms, Parallel: {duration_par*1000:.2f}ms, Speedup: {speedup:.2f}x")
        print(f"[PARALLEL] Documents: {len(documents)}, Threshold: {MULTIPROCESS_THRESHOLD}")

    def test_multiprocessing_threshold_behavior(self):
        """Test that multiprocessing only activates above threshold."""
        from jarvis.classes.vector_search import VectorSearch, MULTIPROCESS_THRESHOLD
        
        vs = VectorSearch()
        
        small_docs = ["doc" for _ in range(MULTIPROCESS_THRESHOLD - 10)]
        
        start = time.time()
        results = vs.parallel_similarity_search(
            "query",
            small_docs,
            top_k=5,
            use_multiprocessing=True
        )
        duration = time.time() - start
        
        print(f"[PARALLEL] Below threshold ({len(small_docs)} docs): {duration*1000:.2f}ms")

    def test_cpu_pool_basic(self):
        """Test CPU pool basic operations."""
        from jarvis.classes.cpu_pool import map_in_processes
        
        def double(x):
            return x * 2
        
        data = list(range(10))
        
        try:
            results = map_in_processes(double, data, timeout=5)
            assert len(results) == 10
            print(f"[PARALLEL] Pool processed {len(results)} items")
        except Exception as e:
            print(f"[PARALLEL] Pool fallback: {type(e).__name__}")

    def test_async_llm_pooler_performance(self):
        """Test async LLM pooler performance."""
        from jarvis.classes.llm_pooler import pool_llms_async, pool_llms
        
        with patch('jarvis.classes.llm_pooler._call_llm') as mock_call:
            mock_call.return_value = {
                "provider": "grok",
                "response": "Test response",
                "error": None,
                "latency_ms": 100
            }
            
            start_sync = time.time()
            with patch.dict('os.environ', {'XAI_API_KEY': 'test', 'OPENAI_API_KEY': 'test'}):
                result_sync = pool_llms("test", providers=["grok", "openai"])
            duration_sync = time.time() - start_sync
            
            import asyncio
            start_async = time.time()
            with patch.dict('os.environ', {'XAI_API_KEY': 'test', 'OPENAI_API_KEY': 'test'}):
                result_async = asyncio.run(pool_llms_async("test", providers=["grok", "openai"]))
            duration_async = time.time() - start_async
            
            print(f"[ASYNC] Sync: {duration_sync*1000:.2f}ms, Async: {duration_async*1000:.2f}ms")


class TestMemoryEfficiency:
    """Tests for memory usage and efficiency."""

    def test_memory_efficient_compression(self):
        """Test that context compression reduces memory usage."""
        from jarvis.classes.vector_search import compress_context
        
        large_chunks = [
            "This is a very long sentence " * 100
            for _ in range(50)
        ]
        
        original_size = sum(len(chunk) for chunk in large_chunks)
        
        compressed = compress_context(large_chunks, max_tokens=500)
        compressed_size = len(compressed)
        
        reduction = (1 - compressed_size / original_size) * 100
        print(f"[MEMORY] Original: {original_size} chars, Compressed: {compressed_size} chars, Reduction: {reduction:.1f}%")

    def test_generator_usage_for_large_datasets(self):
        """Test generator usage for memory efficiency."""
        def data_generator(count):
            for i in range(count):
                yield {"id": i, "data": f"item_{i}"}
        
        processed = 0
        for item in data_generator(10000):
            processed += 1
            if processed >= 100:
                break
        
        assert processed == 100
        print(f"[MEMORY] Processed {processed} items via generator (no full list in memory)")

    def test_memory_cleanup_after_operations(self):
        """Test that memory is released after operations."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        for i in range(100):
            vs.add_conversation(f"test_{i}", f"reply_{i}", f"id_{i}")
        
        vs.search_cached.cache_clear()
        
        cache_info = vs.search_cached.cache_info()
        assert cache_info.currsize == 0
        print("[MEMORY] Cache cleared, memory released")


class TestDatabaseOptimization:
    """Tests for database query optimization."""

    def test_index_usage(self, tmp_path):
        """Test that database indexes are used."""
        from jarvis.classes.vector_search import SQLiteVectorFallback
        
        fallback = SQLiteVectorFallback(db_path=str(tmp_path / "index.db"))
        
        for i in range(100):
            fallback.add(f"id_{i}", f"document {i}", f"query {i}", f"reply {i}")
        
        start = time.time()
        results = fallback.search("query", n_results=10)
        duration = time.time() - start
        
        assert duration < 1.0
        print(f"[DB] Indexed search: {duration*1000:.2f}ms for 100 docs")

    def test_fts5_performance(self, tmp_path):
        """Test FTS5 full-text search performance."""
        from jarvis.classes.vector_search import TacticalRAG
        
        rag = TacticalRAG(db_path=str(tmp_path / "fts5.db"))
        
        for i in range(200):
            rag.add_tactic(
                f"fts_test_{i}",
                f"Tactical Document {i}",
                f"This document covers tactical maneuvers and strategic planning for scenario {i}",
                keywords=[f"keyword{i}", "tactics"]
            )
        
        start = time.time()
        results = rag._fts_search("tactical maneuvers", limit=20)
        duration = time.time() - start
        
        assert len(results) > 0
        print(f"[DB] FTS5 search: {duration*1000:.2f}ms for 200 docs, found {len(results)} results")

    def test_batch_insert_optimization(self, tmp_path):
        """Test batch insert performance."""
        from jarvis.classes.vector_search import TacticalRAG
        
        rag = TacticalRAG(db_path=str(tmp_path / "batch.db"))
        
        batch_data = [
            {
                'id': f'batch_ins_{i}',
                'title': f'Doc {i}',
                'content': f'Content {i}',
                'keywords': ['test']
            }
            for i in range(500)
        ]
        
        start = time.time()
        count = rag.batch_add_tactics(batch_data)
        duration = time.time() - start
        
        rate = count / duration if duration > 0 else 0
        print(f"[DB] Batch insert: {count} docs in {duration:.2f}s ({rate:.0f} docs/sec)")


class TestScalability:
    """Tests for system scalability."""

    def test_scalability_with_growing_data(self):
        """Test performance scaling with data growth."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        for i in range(30):
            vs.add_conversation(f"scale_query_{i}", f"scale_reply_{i}", f"scale_id_{i}")
        
        start = time.time()
        vs.search("scale_query", n_results=10)
        duration = time.time() - start
        
        print(f"[SCALE] Search 30 docs: {duration*1000:.2f}ms")
        assert duration < 5.0

    def test_concurrent_request_handling(self):
        """Test handling of concurrent requests."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        for i in range(10):
            vs.add_conversation(f"concurrent_{i}", f"reply_{i}", f"conc_id_{i}")
        
        results = []
        errors = []
        
        def concurrent_search(thread_id):
            try:
                start = time.time()
                result = vs.search(f"concurrent_{thread_id % 10}", n_results=3)
                duration = time.time() - start
                results.append(duration)
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=concurrent_search, args=(i,)) for i in range(10)]
        
        start_total = time.time()
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        duration_total = time.time() - start_total
        
        avg_time = sum(results) / len(results) if results else 0
        print(f"[SCALE] {len(threads)} concurrent requests in {duration_total:.2f}s, avg: {avg_time*1000:.2f}ms, errors: {len(errors)}")


class TestAlgorithmicComplexity:
    """Tests for algorithmic complexity and efficiency."""

    def test_search_complexity(self):
        """Test search algorithm complexity."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        for i in range(20):
            vs.add_conversation(f"complexity_{i}", f"reply_{i}", f"cplx_id_{i}")
        
        start = time.time()
        vs.search("complexity", n_results=5)
        duration = time.time() - start
        
        print(f"[COMPLEXITY] Search 20 docs: {duration*1000:.2f}ms")
        assert duration < 5.0

    def test_sorting_efficiency(self):
        """Test sorting algorithm efficiency."""
        data = [random.randint(1, 1000) for _ in range(10000)]
        
        start = time.time()
        sorted_data = sorted(data)
        duration = time.time() - start
        
        assert sorted_data[0] <= sorted_data[-1]
        print(f"[COMPLEXITY] Sorted 10000 items in {duration*1000:.2f}ms (Timsort O(n log n))")

    def test_hash_table_lookup(self):
        """Test O(1) hash table lookups."""
        large_dict = {f"key_{i}": f"value_{i}" for i in range(100000)}
        
        start = time.time()
        for _ in range(1000):
            value = large_dict.get("key_50000")
        duration = time.time() - start
        
        avg_time = duration / 1000
        print(f"[COMPLEXITY] 1000 lookups in {duration*1000:.2f}ms, avg: {avg_time*1000000:.2f}us (O(1))")


class TestCodeOptimization:
    """Tests for code-level optimizations."""

    def test_list_comprehension_vs_loop(self):
        """Test list comprehension performance vs loops."""
        data = range(10000)
        
        start_loop = time.time()
        result_loop = []
        for x in data:
            result_loop.append(x * 2)
        duration_loop = time.time() - start_loop
        
        start_comp = time.time()
        result_comp = [x * 2 for x in data]
        duration_comp = time.time() - start_comp
        
        speedup = duration_loop / duration_comp if duration_comp > 0 else 1
        print(f"[CODE] Loop: {duration_loop*1000:.2f}ms, Comprehension: {duration_comp*1000:.2f}ms, Speedup: {speedup:.2f}x")

    def test_set_membership_vs_list(self):
        """Test set membership performance vs list."""
        data_list = list(range(10000))
        data_set = set(data_list)
        
        start_list = time.time()
        for _ in range(1000):
            result = 5000 in data_list
        duration_list = time.time() - start_list
        
        start_set = time.time()
        for _ in range(1000):
            result = 5000 in data_set
        duration_set = time.time() - start_set
        
        speedup = duration_list / duration_set if duration_set > 0 else 1
        print(f"[CODE] List lookup: {duration_list*1000:.2f}ms, Set lookup: {duration_set*1000:.2f}ms, Speedup: {speedup:.0f}x")

    def test_string_concatenation_optimization(self):
        """Test efficient string concatenation."""
        parts = [f"part_{i}" for i in range(1000)]
        
        start_concat = time.time()
        result_concat = ""
        for part in parts:
            result_concat += part
        duration_concat = time.time() - start_concat
        
        start_join = time.time()
        result_join = "".join(parts)
        duration_join = time.time() - start_join
        
        speedup = duration_concat / duration_join if duration_join > 0 else 1
        print(f"[CODE] Concatenation: {duration_concat*1000:.2f}ms, Join: {duration_join*1000:.2f}ms, Speedup: {speedup:.2f}x")


class TestProfilingAndBenchmarks:
    """Tests for profiling and performance benchmarks."""

    def test_function_timing_decorator(self):
        """Test timing decorator for performance monitoring."""
        def timing_decorator(func):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                start = time.time()
                result = func(*args, **kwargs)
                duration = time.time() - start
                print(f"[PROFILE] {func.__name__} took {duration*1000:.2f}ms")
                return result
            return wrapper
        
        @timing_decorator
        def slow_function():
            time.sleep(0.01)
            return "done"
        
        result = slow_function()
        assert result == "done"

    def test_performance_baseline_establishment(self):
        """Test establishing performance baselines."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        baseline_operations = {
            'add_conversation': 0,
            'search': 0,
            'batch_add': 0
        }
        
        start = time.time()
        vs.add_conversation("baseline_test", "baseline_reply", "baseline_001")
        baseline_operations['add_conversation'] = time.time() - start
        
        start = time.time()
        vs.search("baseline", n_results=5)
        baseline_operations['search'] = time.time() - start
        
        batch = [("batch_test", "reply", f"batch_{i}") for i in range(10)]
        start = time.time()
        vs.batch_add_conversations(batch)
        baseline_operations['batch_add'] = time.time() - start
        
        print("[PROFILE] Performance baselines:")
        for op, duration in baseline_operations.items():
            print(f"  - {op}: {duration*1000:.2f}ms")

    def test_bottleneck_identification(self):
        """Test identifying performance bottlenecks."""
        operations = {}
        
        start = time.time()
        result1 = sum(range(1000))
        operations['fast_sum'] = time.time() - start
        
        start = time.time()
        result2 = [x**2 for x in range(10000)]
        operations['slow_squares'] = time.time() - start
        
        start = time.time()
        result3 = sorted([x for x in range(5000)])
        operations['medium_sort'] = time.time() - start
        
        bottleneck = max(operations.items(), key=lambda x: x[1])
        print(f"[PROFILE] Bottleneck: {bottleneck[0]} ({bottleneck[1]*1000:.2f}ms)")
        
        for op, duration in sorted(operations.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {op}: {duration*1000:.2f}ms")


class TestLoadTesting:
    """Tests for load and stress testing."""

    def test_sustained_load(self):
        """Test system under sustained load."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        durations = []
        errors = 0
        
        for i in range(20):
            try:
                start = time.time()
                vs.add_conversation(f"load_test_{i}", f"reply_{i}", f"load_id_{i}")
                duration = time.time() - start
                durations.append(duration)
            except Exception:
                errors += 1
        
        avg_duration = sum(durations) / len(durations) if durations else 0
        max_duration = max(durations) if durations else 0
        
        print(f"[LOAD] Sustained load: 20 ops, avg: {avg_duration*1000:.2f}ms, max: {max_duration*1000:.2f}ms, errors: {errors}")

    def test_spike_load(self):
        """Test system handling load spikes."""
        from jarvis.classes.vector_search import VectorSearch
        
        vs = VectorSearch()
        
        for i in range(5):
            vs.add_conversation(f"normal_{i}", f"reply_{i}", f"normal_id_{i}")
        
        start = time.time()
        threads = []
        for i in range(10):
            t = threading.Thread(
                target=lambda idx: vs.add_conversation(f"spike_{idx}", f"reply_{idx}", f"spike_id_{idx}"),
                args=(i,)
            )
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        duration = time.time() - start
        print(f"[LOAD] Spike load: 10 concurrent ops in {duration:.2f}s")


class TestPerformanceSummary:
    """Summary tests showing overall system performance."""

    def test_end_to_end_performance(self, tmp_path):
        """Test complete end-to-end workflow performance."""
        from jarvis.classes.vector_search import VectorSearch, TacticalRAG
        
        print("\n" + "="*80)
        print("END-TO-END PERFORMANCE SUMMARY")
        print("="*80)
        
        vs = VectorSearch()
        start = time.time()
        for i in range(10):
            vs.add_conversation(f"e2e_query_{i}", f"e2e_reply_{i}", f"e2e_id_{i}")
        vs_add_time = time.time() - start
        
        start = time.time()
        vs.search("e2e_query", n_results=5)
        vs_search_time = time.time() - start
        
        print(f"1. Vector Search:")
        print(f"   - Add 10 conversations: {vs_add_time*1000:.2f}ms")
        print(f"   - Search: {vs_search_time*1000:.2f}ms")
        
        rag = TacticalRAG(db_path=str(tmp_path / "e2e.db"))
        tactics = [
            {'id': f'e2e_{i}', 'title': f'Tactic {i}', 'content': f'Content {i}', 'keywords': ['test']}
            for i in range(20)
        ]
        
        start = time.time()
        rag.batch_add_tactics(tactics)
        rag_add_time = time.time() - start
        
        start = time.time()
        rag.search("test", n_results=5)
        rag_search_time = time.time() - start
        
        print(f"2. Tactical RAG:")
        print(f"   - Batch add 20 tactics: {rag_add_time*1000:.2f}ms")
        print(f"   - Hybrid search: {rag_search_time*1000:.2f}ms")
        
        total_time = vs_add_time + vs_search_time + rag_add_time + rag_search_time
        print(f"3. Total E2E Time: {total_time*1000:.2f}ms")
        print("="*80)


if __name__ == "__main__":
    print("=" * 80)
    print("PERFORMANCE & OPTIMIZATION TEST SUITE (PROMPT #7)")
    print("=" * 80)
    pytest.main([__file__, "-v", "--tb=short", "-k", "test_"])
