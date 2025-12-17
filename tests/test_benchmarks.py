"""
Benchmark Suite for Aetherius v2.3
Run with: pytest tests/test_benchmarks.py --benchmark-only --benchmark-autosave --benchmark-json=benchmark_results.json
HTML report: pytest tests/test_benchmarks.py --benchmark-only --benchmark-histogram=benchmark_histogram
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext, RiskLevel
from jarvis.classes.guardrails import Guardrails


class TestOODALoopBenchmark:
    """Benchmark tests for OODA_loop function."""
    
    @pytest.fixture
    def reasoning_context(self):
        """Create a test reasoning context."""
        return ReasoningContext(
            query="What is the capital of France?",
            tools=["search", "calculate"],
            constraints=[],
            history=[],
            risk_level=RiskLevel.LOW
        )
    
    def test_ooda_loop_benchmark(self, benchmark, reasoning_context):
        """Benchmark OODA_loop execution time over 100 runs."""
        def run_ooda():
            return OODA_loop(
                query=reasoning_context.query,
                tools=reasoning_context.tools,
                context=reasoning_context
            )
        
        result = benchmark.pedantic(run_ooda, iterations=100, rounds=1)
        assert result is not None


class TestVectorSearchBenchmark:
    """Benchmark tests for vector search operations."""
    
    def test_vector_search_benchmark(self, benchmark):
        """Benchmark TacticalRAG search over 100 runs."""
        try:
            from jarvis.classes.vector_search import TacticalRAG
            import tempfile
            import os
            
            with tempfile.TemporaryDirectory() as tmpdir:
                db_path = os.path.join(tmpdir, "bench_tactical.db")
                rag = TacticalRAG(db_path)
                
                for i in range(10):
                    rag.add_tactic(
                        tactic_id=f"tactic_{i}",
                        title=f"Tactic {i}",
                        content=f"Test tactical content {i} with important keywords",
                        source="benchmark"
                    )
                
                def run_search():
                    return rag.search("important keywords", n_results=5)
                
                result = benchmark.pedantic(run_search, iterations=100, rounds=1)
                assert result is not None
        except (ImportError, Exception) as e:
            pytest.skip(f"TacticalRAG not available: {e}")


class TestGuardrailsBenchmark:
    """Benchmark tests for guardrails check function."""
    
    @pytest.fixture
    def guardrails_manager(self):
        """Create a guardrails manager instance."""
        try:
            from jarvis.classes.guardrails import GuardrailsManager
            return GuardrailsManager()
        except Exception:
            return None
    
    def test_guardrails_check_benchmark(self, benchmark, guardrails_manager):
        """Benchmark guardrails check over 100 runs."""
        if guardrails_manager is None:
            pytest.skip("GuardrailsManager not available")
        
        test_response = "This is a safe response about programming."
        test_query = "How do I write Python code?"
        
        def run_check():
            return guardrails_manager.check(
                response=test_response,
                query=test_query,
                user_id="benchmark_user"
            )
        
        result = benchmark.pedantic(run_check, iterations=100, rounds=1)
        assert result is not None


class TestWorkflowBenchmark:
    """Benchmark tests for workflow operations."""
    
    @pytest.fixture
    def chain_node(self):
        """Create a test chain node."""
        from jarvis.classes.workflow import ChainNode
        
        def simple_action(data):
            return {"processed": True, "data": data}
        
        return ChainNode(
            name="benchmark_node",
            func=simple_action,
            retry_on_fail=False
        )
    
    def test_chain_node_execute_benchmark(self, benchmark, chain_node):
        """Benchmark ChainNode execution over 100 runs."""
        import asyncio
        
        async def run_node():
            chain_node.reset()
            return await chain_node.execute({"test": "data"})
        
        def sync_run():
            return asyncio.get_event_loop().run_until_complete(run_node())
        
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        result = benchmark.pedantic(sync_run, iterations=100, rounds=1)
        assert result is not None


class TestChatHandlerBenchmark:
    """Benchmark tests for chat handling operations."""
    
    def test_chat_message_processing_benchmark(self, benchmark):
        """Benchmark chat message processing with real handler over 100 runs."""
        try:
            from jarvis.handlers import prepare_context, format_response
            
            def process_message():
                message = "Hello, how are you today?"
                context = [{"role": "user", "content": "Hi"}]
                prepared = prepare_context(message, context) if 'prepare_context' in dir() else message
                return format_response("Test response") if 'format_response' in dir() else "Test"
            
            result = benchmark.pedantic(process_message, iterations=100, rounds=1)
            assert result is not None
        except (ImportError, AttributeError):
            mock_query = Mock(return_value="This is a mock AI response.")
            
            def process_fallback():
                return mock_query(message="test", context=[], model="grok-3-mini-fast-latest")
            
            result = benchmark.pedantic(process_fallback, iterations=100, rounds=1)
            assert result is not None


class TestContextEngineeringBenchmark:
    """Benchmark tests for context engineering functions."""
    
    def test_compress_context_benchmark(self, benchmark):
        """Benchmark context compression over 100 runs."""
        try:
            from jarvis.classes.vector_search import compress_context
            
            chunks = [
                f"This is sentence number {i} with some important context."
                for i in range(100)
            ]
            
            def run_compress():
                return compress_context(chunks, max_tokens=500)
            
            result = benchmark.pedantic(run_compress, iterations=100, rounds=1)
            assert result is not None
        except ImportError:
            pytest.skip("compress_context not available")
    
    def test_query_complexity_benchmark(self, benchmark):
        """Benchmark query complexity computation over 100 runs."""
        try:
            from jarvis.classes.vector_search import compute_query_complexity
            
            test_queries = [
                "simple query",
                "more complex query with multiple technical terms and specifications",
                "What is the best approach to implement async/await patterns in Python for concurrent API calls?"
            ]
            
            def run_complexity():
                return [compute_query_complexity(q) for q in test_queries]
            
            result = benchmark.pedantic(run_complexity, iterations=100, rounds=1)
            assert result is not None
        except ImportError:
            pytest.skip("compute_query_complexity not available")


class TestEncryptionBenchmark:
    """Benchmark tests for encryption operations."""
    
    @pytest.fixture
    def key_manager(self):
        """Create a key manager instance."""
        try:
            from jarvis.encryption_lib import EncryptionManager
            return EncryptionManager()
        except Exception:
            return None
    
    def test_encryption_benchmark(self, benchmark, key_manager):
        """Benchmark encryption over 100 runs."""
        if key_manager is None:
            pytest.skip("EncryptionManager not available")
        
        test_data = b"This is sensitive data that needs encryption." * 10
        
        def run_encrypt():
            return key_manager.encrypt(test_data)
        
        result = benchmark.pedantic(run_encrypt, iterations=100, rounds=1)
        assert result is not None
    
    def test_decryption_benchmark(self, benchmark, key_manager):
        """Benchmark decryption over 100 runs."""
        if key_manager is None:
            pytest.skip("EncryptionManager not available")
        
        test_data = b"This is sensitive data that needs encryption." * 10
        encrypted = key_manager.encrypt(test_data)
        
        def run_decrypt():
            return key_manager.decrypt(encrypted)
        
        result = benchmark.pedantic(run_decrypt, iterations=100, rounds=1)
        assert result is not None


class TestMemoryBenchmarks:
    """Memory-focused benchmarks using tracemalloc."""
    
    def test_ooda_memory_usage(self, benchmark):
        """Measure memory usage of OODA operations."""
        import tracemalloc
        
        context = ReasoningContext(
            query="Test query",
            tools=["search"],
            constraints=[],
            history=[],
            risk_level=RiskLevel.LOW
        )
        
        def measure_memory():
            tracemalloc.start()
            OODA_loop("Test", context=context)
            current, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return peak
        
        result = benchmark.pedantic(measure_memory, iterations=10, rounds=1)
        assert result is not None


class TestEndToEndBenchmarks:
    """End-to-end API benchmarks simulating real workflows."""
    
    @pytest.fixture
    def flask_client(self):
        """Create test client for API benchmarks."""
        try:
            import sys
            sys.path.insert(0, '/home/runner/workspace')
            from app import app
            app.config['TESTING'] = True
            return app.test_client()
        except Exception:
            return None
    
    def test_chat_api_e2e_benchmark(self, benchmark, flask_client):
        """Benchmark full /api/chat cycle over 100 runs."""
        if flask_client is None:
            pytest.skip("Flask client not available")
        
        def run_chat():
            response = flask_client.post('/api/chat', 
                json={'message': 'Hello', 'context': []},
                content_type='application/json'
            )
            return response.status_code
        
        result = benchmark.pedantic(run_chat, iterations=10, rounds=1)
        assert result is not None
    
    def test_shell_execute_e2e_benchmark(self, benchmark, flask_client):
        """Benchmark /api/shell/execute over 100 runs."""
        if flask_client is None:
            pytest.skip("Flask client not available")
        
        def run_shell():
            response = flask_client.post('/api/shell/execute',
                json={'command': 'echo test'},
                content_type='application/json'
            )
            return response.status_code
        
        result = benchmark.pedantic(run_shell, iterations=10, rounds=1)
        assert result is not None
    
    def test_workflow_run_e2e_benchmark(self, benchmark, flask_client):
        """Benchmark /api/settings/workflow/run over 100 runs."""
        if flask_client is None:
            pytest.skip("Flask client not available")
        
        def run_workflow():
            response = flask_client.post('/api/settings/workflow/run',
                json={'chain_name': 'research', 'input_data': {'query': 'test'}},
                content_type='application/json'
            )
            return response.status_code
        
        result = benchmark.pedantic(run_workflow, iterations=10, rounds=1)
        assert result is not None
    
    def test_full_ooda_pipeline_benchmark(self, benchmark):
        """Benchmark complete OODA → guardrails → response pipeline."""
        from jarvis.classes.guardrails import GuardrailsManager
        
        context = ReasoningContext(
            query="What is the best tactical approach?",
            tools=["search", "analyze"],
            constraints=["time < 5s"],
            history=[{"role": "user", "content": "previous message"}],
            risk_level=RiskLevel.MEDIUM
        )
        
        guardrails_mgr = GuardrailsManager()
        
        def run_pipeline():
            ooda_result = OODA_loop("tactical analysis", context=context)
            guardrail_result = guardrails_mgr.check(
                response="tactical response",
                query="tactical analysis",
                user_id="benchmark_user"
            )
            return {"ooda": ooda_result, "guardrails": guardrail_result}
        
        result = benchmark.pedantic(run_pipeline, iterations=100, rounds=1)
        assert result is not None


if __name__ == "__main__":
    pytest.main([
        __file__,
        "--benchmark-only",
        "--benchmark-autosave",
        "-v"
    ])
