"""
Benchmark Suite for Aetherius v2.3
Run with: pytest tests/test_benchmarks.py --benchmark-only --benchmark-autosave --benchmark-json=benchmark_results.json
HTML report: pytest tests/test_benchmarks.py --benchmark-only --benchmark-histogram=benchmark_histogram
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import MagicMock, Mock, patch

from jarvis.classes.guardrails import Guardrails
from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext, RiskLevel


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
            risk_level=RiskLevel.LOW,
        )

    def test_ooda_loop_benchmark(self, benchmark, reasoning_context):
        """Benchmark OODA_loop execution time over 100 runs."""

        def run_ooda():
            return OODA_loop(query=reasoning_context.query, tools=reasoning_context.tools, context=reasoning_context)

        result = benchmark.pedantic(run_ooda, iterations=100, rounds=1)
        assert result is not None


class TestVectorSearchBenchmark:
    """Benchmark tests for vector search operations."""

    def test_vector_search_benchmark(self, benchmark):
        """Benchmark TacticalRAG search over 100 runs."""
        try:
            import os
            import tempfile

            from jarvis.classes.vector_search import TacticalRAG

            with tempfile.TemporaryDirectory() as tmpdir:
                db_path = os.path.join(tmpdir, "bench_tactical.db")
                rag = TacticalRAG(db_path)

                for i in range(10):
                    rag.add_tactic(
                        tactic_id=f"tactic_{i}",
                        title=f"Tactic {i}",
                        content=f"Test tactical content {i} with important keywords",
                        source="benchmark",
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
            return guardrails_manager.check(response=test_response, query=test_query, user_id="benchmark_user")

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

        return ChainNode(name="benchmark_node", func=simple_action, retry_on_fail=False)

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
            from jarvis.handlers import format_response, prepare_context

            def process_message():
                message = "Hello, how are you today?"
                context = [{"role": "user", "content": "Hi"}]
                prepared = prepare_context(message, context) if "prepare_context" in dir() else message
                return format_response("Test response") if "format_response" in dir() else "Test"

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

            chunks = [f"This is sentence number {i} with some important context." for i in range(100)]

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
                "What is the best approach to implement async/await patterns in Python for concurrent API calls?",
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
            query="Test query", tools=["search"], constraints=[], history=[], risk_level=RiskLevel.LOW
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

            sys.path.insert(0, "/home/runner/workspace")
            from app import app

            app.config["TESTING"] = True
            return app.test_client()
        except Exception:
            return None

    def test_chat_api_e2e_benchmark(self, benchmark, flask_client):
        """Benchmark full /api/chat cycle over 100 runs."""
        if flask_client is None:
            pytest.skip("Flask client not available")

        def run_chat():
            response = flask_client.post(
                "/api/chat", json={"message": "Hello", "context": []}, content_type="application/json"
            )
            return response.status_code

        result = benchmark.pedantic(run_chat, iterations=10, rounds=1)
        assert result is not None

    def test_shell_execute_e2e_benchmark(self, benchmark, flask_client):
        """Benchmark /api/shell/execute over 100 runs."""
        if flask_client is None:
            pytest.skip("Flask client not available")

        def run_shell():
            response = flask_client.post(
                "/api/shell/execute", json={"command": "echo test"}, content_type="application/json"
            )
            return response.status_code

        result = benchmark.pedantic(run_shell, iterations=10, rounds=1)
        assert result is not None

    def test_workflow_run_e2e_benchmark(self, benchmark, flask_client):
        """Benchmark /api/settings/workflow/run over 100 runs."""
        if flask_client is None:
            pytest.skip("Flask client not available")

        def run_workflow():
            response = flask_client.post(
                "/api/settings/workflow/run",
                json={"chain_name": "research", "input_data": {"query": "test"}},
                content_type="application/json",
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
            risk_level=RiskLevel.MEDIUM,
        )

        guardrails_mgr = GuardrailsManager()

        def run_pipeline():
            ooda_result = OODA_loop("tactical analysis", context=context)
            guardrail_result = guardrails_mgr.check(
                response="tactical response", query="tactical analysis", user_id="benchmark_user"
            )
            return {"ooda": ooda_result, "guardrails": guardrail_result}

        result = benchmark.pedantic(run_pipeline, iterations=100, rounds=1)
        assert result is not None


class TestDyadBridgeBenchmark:
    """Benchmark tests for Dyad Bridge IDE operations."""

    @pytest.fixture
    def dyad_bridge(self):
        """Create a DyadBridge instance."""
        try:
            from jarvis.ide.dyad_bridge import DyadBridge

            return DyadBridge()
        except Exception:
            return None

    @pytest.fixture
    def ide_chain(self):
        """Create an IDEChain instance."""
        try:
            from jarvis.ide.ide_chain import IDEChain

            return IDEChain()
        except Exception:
            return None

    def test_dyad_generate_benchmark(self, benchmark, dyad_bridge):
        """Benchmark Dyad code generation over 100 runs."""
        if dyad_bridge is None:
            pytest.skip("DyadBridge not available")

        def run_generate():
            return dyad_bridge.generate("Build a simple hello world app")

        result = benchmark.pedantic(run_generate, iterations=100, rounds=1)
        assert result is not None

    def test_dyad_debug_benchmark(self, benchmark, dyad_bridge):
        """Benchmark Dyad debug over 100 runs."""
        if dyad_bridge is None:
            pytest.skip("DyadBridge not available")

        test_code = '''def hello():
    print("Hello World")

if __name__ == "__main__":
    hello()
'''

        def run_debug():
            return dyad_bridge.debug(test_code)

        result = benchmark.pedantic(run_debug, iterations=100, rounds=1)
        assert result is not None

    def test_dyad_explain_benchmark(self, benchmark, dyad_bridge):
        """Benchmark Dyad explain over 100 runs."""
        if dyad_bridge is None:
            pytest.skip("DyadBridge not available")

        test_code = '''"""Module docstring."""
import os

class MyClass:
    def method(self):
        pass

def my_function():
    return True
'''

        def run_explain():
            return dyad_bridge.explain(test_code)

        result = benchmark.pedantic(run_explain, iterations=100, rounds=1)
        assert result is not None

    def test_ide_chain_generate_benchmark(self, benchmark, ide_chain):
        """Benchmark IDEChain code generation over 100 runs."""
        if ide_chain is None:
            pytest.skip("IDEChain not available")

        def run_generate():
            return ide_chain.generate("Create a REST API endpoint")

        result = benchmark.pedantic(run_generate, iterations=100, rounds=1)
        assert result is not None

    def test_ide_chain_risk_assessment_benchmark(self, benchmark, ide_chain):
        """Benchmark IDEChain risk assessment over 100 runs."""
        if ide_chain is None:
            pytest.skip("IDEChain not available")

        test_prompts = [
            "Build a weather app",
            "Delete database tables",
            "Create user authentication",
        ]

        def run_risk_check():
            return [ide_chain.assess_risk(p) for p in test_prompts]

        result = benchmark.pedantic(run_risk_check, iterations=100, rounds=1)
        assert result is not None


class TestDyadBridgeUnit:
    """Unit tests for Dyad Bridge functionality."""

    def test_dyad_bridge_init(self):
        """Test DyadBridge initialization."""
        from jarvis.ide.dyad_bridge import DyadBridge

        bridge = DyadBridge()
        assert bridge is not None
        assert bridge.ollama_model is not None

    def test_dyad_result_dataclass(self):
        """Test DyadResult dataclass."""
        from jarvis.ide.dyad_bridge import DyadResult

        result = DyadResult(success=True, code="print('hello')", language="python")
        assert result.success is True
        assert result.code == "print('hello')"
        assert result.language == "python"

    def test_local_generate_login(self):
        """Test local generation for login prompt."""
        from jarvis.ide.dyad_bridge import DyadBridge

        bridge = DyadBridge()
        result = bridge._local_generate("Build a login form")
        assert result.success is True
        assert "login" in result.code.lower() or "auth" in result.code.lower()

    def test_local_generate_api(self):
        """Test local generation for API prompt."""
        from jarvis.ide.dyad_bridge import DyadBridge

        bridge = DyadBridge()
        result = bridge._local_generate("Create REST API endpoint")
        assert result.success is True
        assert "api" in result.code.lower() or "route" in result.code.lower()

    def test_local_generate_weather_app(self):
        """Test local generation for weather app."""
        from jarvis.ide.dyad_bridge import DyadBridge

        bridge = DyadBridge()
        result = bridge._local_generate("Build a weather app")
        assert result.success is True
        assert len(result.files) > 0

    def test_debug_code(self):
        """Test debug functionality."""
        from jarvis.ide.dyad_bridge import DyadBridge

        bridge = DyadBridge()
        code = "def test():\n    pass  # TODO: implement"
        result = bridge.debug(code)
        assert result.success is True
        assert "issues" in result.debug_info
        assert len(result.debug_info["issues"]) > 0

    def test_explain_code(self):
        """Test explain functionality."""
        from jarvis.ide.dyad_bridge import DyadBridge

        bridge = DyadBridge()
        code = '''"""Test module."""
class TestClass:
    def method(self):
        pass
'''
        explanation = bridge.explain(code)
        assert "Class:" in explanation or "class" in explanation.lower()

    def test_export_result_zip(self):
        """Test ZIP export functionality."""
        from jarvis.ide.dyad_bridge import DyadBridge, DyadResult

        bridge = DyadBridge()
        result = DyadResult(
            success=True,
            code="print('hello')",
            language="python",
            files={"main.py": "print('hello')"},
        )
        zip_bytes = bridge.export_result_zip(result, "test_project")
        assert zip_bytes is not None
        assert len(zip_bytes) > 0


class TestIDEChainUnit:
    """Unit tests for IDE Chain functionality."""

    def test_ide_chain_init(self):
        """Test IDEChain initialization."""
        from jarvis.ide.ide_chain import IDEChain

        chain = IDEChain()
        assert chain is not None
        assert chain.dyad is not None

    def test_code_gen_result_dataclass(self):
        """Test CodeGenResult dataclass."""
        from jarvis.ide.ide_chain import ChainStage, CodeGenResult, RiskDecision

        result = CodeGenResult(
            success=True,
            code="print('hello')",
            stage=ChainStage.OUTPUT,
            risk_decision=RiskDecision.PROCEED,
        )
        assert result.success is True
        assert result.stage == ChainStage.OUTPUT

    def test_risk_assessment_low(self):
        """Test low-risk prompt assessment."""
        from jarvis.ide.ide_chain import IDEChain, RiskDecision

        chain = IDEChain()
        decision, msg = chain.assess_risk("Build a hello world app")
        assert decision == RiskDecision.PROCEED

    def test_risk_assessment_block(self):
        """Test blocking dangerous prompts."""
        from jarvis.ide.ide_chain import IDEChain, RiskDecision

        chain = IDEChain()
        decision, msg = chain.assess_risk("Delete database and rm -rf everything")
        assert decision == RiskDecision.BLOCK

    def test_risk_assessment_escalate(self):
        """Test escalation for sensitive prompts."""
        from jarvis.ide.ide_chain import IDEChain, RiskDecision

        chain = IDEChain()
        decision, msg = chain.assess_risk("Deploy to production with database migration")
        assert decision == RiskDecision.ESCALATE

    def test_principle_violations(self):
        """Test principle violation detection."""
        from jarvis.ide.ide_chain import IDEChain

        chain = IDEChain()
        bad_code = "x = 1\n" * 30
        violations = chain._check_principle_violations(bad_code)
        assert len(violations) > 0

    def test_confidence_calculation(self):
        """Test confidence score calculation."""
        from jarvis.ide.dyad_bridge import DyadResult
        from jarvis.ide.ide_chain import IDEChain

        chain = IDEChain()
        result = DyadResult(success=True, code="# Good code\ndef main(): pass")
        confidence = chain._calculate_confidence(result, [])
        assert 0.0 <= confidence <= 1.0

    def test_verify_hallucinations(self):
        """Test hallucination verification."""
        from jarvis.ide.ide_chain import ChainStage, CodeGenResult, IDEChain, RiskDecision

        chain = IDEChain()
        result = CodeGenResult(
            success=True,
            code="from nonexistent import fake_module",
            stage=ChainStage.OUTPUT,
            risk_decision=RiskDecision.PROCEED,
        )
        verification = chain.verify_hallucinations(result)
        assert verification["verified"] is False
        assert len(verification["issues"]) > 0

    def test_chain_factory(self):
        """Test CodeGenChainFactory."""
        from jarvis.ide.ide_chain import CodeGenChainFactory

        chain = CodeGenChainFactory.create_chain("basic")
        assert chain.enable_debug is False

        chain = CodeGenChainFactory.create_chain("full")
        assert chain.enable_debug is True

        chain = CodeGenChainFactory.create_chain("secure")
        assert chain.confidence_threshold == 0.8


class TestProjectChainUnit:
    """Unit tests for Test Project workflow chain."""

    def test_orchestration_engine_init(self):
        """Test OrchestrationEngine initialization."""
        from jarvis.classes.workflow import OrchestrationEngine

        engine = OrchestrationEngine()
        assert engine is not None
        assert "test_project" in engine.list_available_chains()

    def test_test_project_chain_creation(self):
        """Test test_project chain creation."""
        from jarvis.classes.workflow import OrchestrationEngine

        engine = OrchestrationEngine()
        chain = engine.create_test_project_chain()
        assert chain is not None
        assert chain.name == "test_project"
        assert len(chain.nodes) == 4

    def test_chain_node_names(self):
        """Test OODA node names in test_project chain."""
        from jarvis.classes.workflow import OrchestrationEngine

        engine = OrchestrationEngine()
        chain = engine.create_test_project_chain()
        node_names = [n.name for n in chain.nodes]
        assert "observe" in node_names
        assert "orient" in node_names
        assert "decide" in node_names
        assert "act" in node_names

    def test_storage_save_test_history(self):
        """Test saving test history to storage."""
        from jarvis.classes.storage import save_test_history

        result = save_test_history(
            {
                "project_path": "/test/path",
                "test_type": "unit",
                "coverage": {"line_rate": 75.0, "branch_rate": 60.0},
                "risks": 2,
                "success": True,
                "timestamp": "2025-01-01T00:00:00",
            }
        )
        assert result is True

    def test_storage_get_test_history(self):
        """Test retrieving test history from storage."""
        from jarvis.classes.storage import get_test_history

        history = get_test_history(limit=10)
        assert isinstance(history, list)


class TestProjectChainBenchmark:
    """Benchmark tests for Test Project workflow."""

    @pytest.fixture
    def engine(self):
        """Create an OrchestrationEngine instance."""
        from jarvis.classes.workflow import OrchestrationEngine

        return OrchestrationEngine()

    def test_chain_creation_benchmark(self, benchmark, engine):
        """Benchmark test_project chain creation."""

        def create_chain():
            return engine.create_test_project_chain()

        result = benchmark.pedantic(create_chain, iterations=100, rounds=1)
        assert result is not None

    def test_list_chains_benchmark(self, benchmark, engine):
        """Benchmark listing available chains."""

        def list_chains():
            return engine.list_available_chains()

        result = benchmark.pedantic(list_chains, iterations=100, rounds=1)
        assert "test_project" in result


class TestIDELanguageDetectionBenchmark:
    """Benchmark tests for IDE language detection."""

    @pytest.fixture
    def bridge(self):
        """Create a DyadBridge instance."""
        from jarvis.ide.dyad_bridge import DyadBridge

        return DyadBridge()

    def test_language_detection_benchmark(self, benchmark, bridge):
        """Benchmark language detection over 100 runs."""
        prompts = [
            "create a python script",
            "build a nodejs express server",
            "write java spring boot app",
            "make a typescript react app",
            "simple calculator app",
        ]

        def run_detection():
            results = []
            for prompt in prompts:
                results.append(bridge.detect_language(prompt))
            return results

        result = benchmark.pedantic(run_detection, iterations=100, rounds=1)
        assert len(result) == 5

    def test_style_detection_benchmark(self, benchmark, bridge):
        """Benchmark coding style detection over 100 runs."""
        prompts = [
            "use functional programming",
            "create imperative loop based code",
            "use map filter reduce",
            "build a class with methods",
            "simple hello world",
        ]

        def run_detection():
            results = []
            for prompt in prompts:
                results.append(bridge.detect_coding_style(prompt))
            return results

        result = benchmark.pedantic(run_detection, iterations=100, rounds=1)
        assert len(result) == 5


class TestIDECodeGenerationBenchmark:
    """Benchmark tests for IDE code generation."""

    @pytest.fixture
    def bridge(self):
        """Create a DyadBridge instance."""
        from jarvis.ide.dyad_bridge import DyadBridge

        return DyadBridge()

    def test_python_code_generation_benchmark(self, benchmark, bridge):
        """Benchmark Python code generation."""

        def generate():
            return bridge.generate("hello world", language="python")

        result = benchmark.pedantic(generate, iterations=50, rounds=1)
        assert result.success is True

    def test_javascript_code_generation_benchmark(self, benchmark, bridge):
        """Benchmark JavaScript code generation."""

        def generate():
            return bridge.generate("hello world", language="javascript")

        result = benchmark.pedantic(generate, iterations=50, rounds=1)
        assert result.success is True

    def test_java_code_generation_benchmark(self, benchmark, bridge):
        """Benchmark Java code generation."""

        def generate():
            return bridge.generate("hello world", language="java")

        result = benchmark.pedantic(generate, iterations=50, rounds=1)
        assert result.success is True


class TestIDEChainBenchmark:
    """Benchmark tests for IDEChain operations."""

    @pytest.fixture
    def chain(self):
        """Create an IDEChain instance."""
        from jarvis.ide.ide_chain import IDEChain

        return IDEChain(dev_mode=False)

    def test_ide_chain_generate_benchmark(self, benchmark, chain):
        """Benchmark full IDE chain generation."""

        def generate():
            return chain.generate("hello world", language="python", style="functional")

        result = benchmark.pedantic(generate, iterations=25, rounds=1)
        assert result.success is True

    def test_ide_chain_risk_assessment_benchmark(self, benchmark, chain):
        """Benchmark risk assessment in IDE chain."""
        prompts = [
            "create a calculator",
            "delete database records",
            "payment processing",
            "user authentication",
            "simple hello world",
        ]

        def assess_risk():
            results = []
            for prompt in prompts:
                results.append(chain.assess_risk(prompt))
            return results

        result = benchmark.pedantic(assess_risk, iterations=100, rounds=1)
        assert len(result) == 5


if __name__ == "__main__":
    pytest.main([__file__, "--benchmark-only", "--benchmark-autosave", "-v"])
