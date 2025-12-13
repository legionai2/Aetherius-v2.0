"""
Comprehensive tests for Workflow Orchestration with Chaining.
Tests NodeStatus, ChainNode, WorkflowChain, OrchestrationEngine.
50+ tests targeting retry logic, escalation, and pre-built chains.
"""
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime

from jarvis.classes.workflow import (
    NodeStatus, ChainNode, WorkflowChain, OrchestrationEngine,
    WorkflowEngine, WORKFLOW_CONFIG
)


class TestNodeStatus:
    def test_pending_status(self):
        assert NodeStatus.PENDING.value == "pending"
    
    def test_running_status(self):
        assert NodeStatus.RUNNING.value == "running"
    
    def test_success_status(self):
        assert NodeStatus.SUCCESS.value == "success"
    
    def test_failed_status(self):
        assert NodeStatus.FAILED.value == "failed"
    
    def test_escalated_status(self):
        assert NodeStatus.ESCALATED.value == "escalated"
    
    def test_all_statuses_unique(self):
        values = [s.value for s in NodeStatus]
        assert len(values) == len(set(values))


class TestChainNode:
    def test_node_creation(self):
        node = ChainNode("test", lambda x: x)
        assert node.name == "test"
        assert node.status == NodeStatus.PENDING
        assert node.output is None
        assert node.error is None
        assert node.retries == 0
    
    def test_node_with_retry_config(self):
        node = ChainNode("test", lambda x: x, retry_on_fail=True, max_retries=5)
        assert node.retry_on_fail is True
        assert node.max_retries == 5
    
    def test_node_with_escalation(self):
        node = ChainNode("test", lambda x: x, escalate_on_fail=True)
        assert node.escalate_on_fail is True
    
    def test_node_reset(self):
        node = ChainNode("test", lambda x: x)
        node.status = NodeStatus.SUCCESS
        node.output = "result"
        node.error = "error"
        node.retries = 3
        
        node.reset()
        
        assert node.status == NodeStatus.PENDING
        assert node.output is None
        assert node.error is None
        assert node.retries == 0
    
    @pytest.mark.asyncio
    async def test_successful_sync_execution(self):
        node = ChainNode("add_one", lambda x: x + 1)
        result = await node.execute(5)
        
        assert result["success"] is True
        assert result["output"] == 6
        assert node.status == NodeStatus.SUCCESS
    
    @pytest.mark.asyncio
    async def test_successful_async_execution(self):
        async def async_double(x):
            return x * 2
        
        node = ChainNode("double", async_double)
        result = await node.execute(5)
        
        assert result["success"] is True
        assert result["output"] == 10
        assert node.status == NodeStatus.SUCCESS
    
    @pytest.mark.asyncio
    async def test_execution_failure_no_retry(self):
        def always_fail(x):
            raise Exception("Test failure")
        
        node = ChainNode("fail", always_fail)
        result = await node.execute(5)
        
        assert result["success"] is False
        assert "Test failure" in result["error"]
        assert node.status == NodeStatus.FAILED
    
    @pytest.mark.asyncio
    async def test_execution_with_retry_success(self):
        attempts = {"count": 0}
        
        def flaky_function(x):
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise Exception("Temporary failure")
            return x * 2
        
        node = ChainNode("flaky", flaky_function, retry_on_fail=True, max_retries=3)
        result = await node.execute(5)
        
        assert result["success"] is True
        assert result["output"] == 10
        assert attempts["count"] == 2
    
    @pytest.mark.asyncio
    async def test_execution_max_retries_exceeded(self):
        def always_fail(x):
            raise Exception("Always fails")
        
        node = ChainNode("fail", always_fail, retry_on_fail=True, max_retries=2)
        result = await node.execute(5)
        
        assert result["success"] is False
        assert node.retries > node.max_retries
    
    @pytest.mark.asyncio
    async def test_escalation_triggered_on_failure(self):
        def always_fail(x):
            raise Exception("Critical failure")
        
        node = ChainNode("fail", always_fail, escalate_on_fail=True, max_retries=0)
        result = await node.execute(5)
        
        assert result["success"] is False
        assert result.get("escalate") is True
        assert node.status == NodeStatus.ESCALATED


class TestWorkflowChain:
    def test_chain_creation(self):
        chain = WorkflowChain("test_chain")
        assert chain.name == "test_chain"
        assert len(chain.nodes) == 0
        assert chain.paused is False
        assert chain.current_node_index == 0
    
    def test_add_node(self):
        chain = WorkflowChain("test")
        node = ChainNode("step1", lambda x: x)
        chain.add_node(node)
        
        assert len(chain.nodes) == 1
        assert chain.nodes[0].name == "step1"
    
    def test_add_node_chaining(self):
        chain = WorkflowChain("test")
        result = chain.add_node(ChainNode("a", lambda x: x))
        assert result is chain
    
    def test_max_chain_length_exceeded(self):
        chain = WorkflowChain("test")
        original_max = WORKFLOW_CONFIG.get("max_chain_length", 10)
        
        for i in range(original_max):
            chain.add_node(ChainNode(f"node_{i}", lambda x: x))
        
        with pytest.raises(ValueError):
            chain.add_node(ChainNode("overflow", lambda x: x))
    
    def test_set_escalation_callback(self):
        chain = WorkflowChain("test")
        callback = Mock()
        result = chain.set_escalation_callback(callback)
        
        assert chain.escalation_callback is callback
        assert result is chain
    
    def test_reset_chain(self):
        chain = WorkflowChain("test")
        chain.add_node(ChainNode("a", lambda x: x))
        chain.current_node_index = 2
        chain.paused = True
        chain.history = [{"node": "a"}]
        chain.nodes[0].status = NodeStatus.SUCCESS
        
        chain.reset()
        
        assert chain.current_node_index == 0
        assert chain.paused is False
        assert len(chain.history) == 0
        assert chain.nodes[0].status == NodeStatus.PENDING
    
    @pytest.mark.asyncio
    async def test_simple_chain_execution(self):
        chain = WorkflowChain("math")
        chain.add_node(ChainNode("add", lambda x: x + 1))
        chain.add_node(ChainNode("multiply", lambda x: x * 2))
        
        result = await chain.execute(5)
        
        assert result["success"] is True
        assert result["output"] == 12
        assert result["completed_nodes"] == 2
    
    @pytest.mark.asyncio
    async def test_chain_with_async_nodes(self):
        async def async_add(x):
            return x + 10
        
        chain = WorkflowChain("async_test")
        chain.add_node(ChainNode("async_add", async_add))
        
        result = await chain.execute(5)
        
        assert result["success"] is True
        assert result["output"] == 15
    
    @pytest.mark.asyncio
    async def test_chain_failure_stops_execution(self):
        def fail(x):
            raise Exception("Node failed")
        
        chain = WorkflowChain("fail_test")
        chain.add_node(ChainNode("step1", lambda x: x + 1))
        chain.add_node(ChainNode("fail", fail))
        chain.add_node(ChainNode("step3", lambda x: x + 1))
        
        result = await chain.execute(5)
        
        assert result["success"] is False
        assert result["completed_nodes"] == 1
    
    @pytest.mark.asyncio
    async def test_chain_escalation_with_callback_approved(self):
        def requires_approval(x):
            raise Exception("Approval needed")
        
        async def callback(node, error, chain, history):
            return {"approved": True, "input": 100}
        
        wf_chain = WorkflowChain("approval_test")
        wf_chain.add_node(ChainNode("approve", requires_approval, escalate_on_fail=True, max_retries=0))
        wf_chain.add_node(ChainNode("final", lambda x: x * 2))
        wf_chain.set_escalation_callback(callback)
        
        result = await wf_chain.execute(5)
        
        assert result["success"] is True
        assert result["output"] == 200
    
    @pytest.mark.asyncio
    async def test_chain_escalation_with_callback_denied(self):
        def requires_approval(x):
            raise Exception("Approval needed")
        
        async def callback(node, error, chain, history):
            return {"approved": False, "reason": "Denied by user"}
        
        wf_chain = WorkflowChain("denial_test")
        wf_chain.add_node(ChainNode("approve", requires_approval, escalate_on_fail=True, max_retries=0))
        wf_chain.set_escalation_callback(callback)
        
        result = await wf_chain.execute(5)
        
        assert result["success"] is False
        assert result.get("aborted") is True
    
    @pytest.mark.asyncio
    async def test_chain_escalation_no_callback(self):
        def requires_approval(x):
            raise Exception("Approval needed")
        
        chain = WorkflowChain("no_callback_test")
        chain.add_node(ChainNode("approve", requires_approval, escalate_on_fail=True, max_retries=0))
        
        result = await chain.execute(5)
        
        assert result["success"] is False
        assert result.get("escalation_pending") is True
    
    @pytest.mark.asyncio
    async def test_chain_history_recorded(self):
        chain = WorkflowChain("history_test")
        chain.add_node(ChainNode("a", lambda x: x + 1))
        chain.add_node(ChainNode("b", lambda x: x * 2))
        
        result = await chain.execute(5)
        
        assert len(result["history"]) == 2
        assert result["history"][0]["node"] == "a"
        assert result["history"][1]["node"] == "b"


class TestOrchestrationEngine:
    def test_engine_creation(self):
        engine = OrchestrationEngine()
        assert engine.chains == {}
        assert engine.escalation_queue == []
    
    def test_create_research_chain(self):
        engine = OrchestrationEngine()
        chain = engine.create_research_chain()
        
        assert chain.name == "research"
        assert len(chain.nodes) == 4
        assert chain.nodes[0].name == "rag_search"
        assert chain.nodes[3].name == "summarize"
    
    def test_create_code_generation_chain(self):
        engine = OrchestrationEngine()
        chain = engine.create_code_generation_chain()
        
        assert chain.name == "code_generation"
        assert len(chain.nodes) == 3
        assert chain.nodes[0].name == "generate"
        assert chain.nodes[1].name == "validate"
        assert chain.nodes[2].name == "add_tests"
    
    def test_create_data_export_chain(self):
        engine = OrchestrationEngine()
        chain = engine.create_data_export_chain()
        
        assert chain.name == "data_export"
        assert len(chain.nodes) == 5
        assert chain.nodes[2].name == "approval"
        assert chain.nodes[2].escalate_on_fail is True
    
    def test_list_available_chains(self):
        engine = OrchestrationEngine()
        chains = engine.list_available_chains()
        
        assert "research" in chains
        assert "code_generation" in chains
        assert "data_export" in chains
    
    @pytest.mark.asyncio
    async def test_run_unknown_chain(self):
        engine = OrchestrationEngine()
        result = await engine.run_chain("nonexistent", {})
        
        assert result["success"] is False
        assert "Unknown chain" in result["error"]
    
    @pytest.mark.asyncio
    async def test_run_chain_creates_chain_on_demand(self):
        engine = OrchestrationEngine()
        assert "research" not in engine.chains
        
        await engine.run_chain("research", "test query")
        assert "research" in engine.chains
    
    def test_add_to_escalation_queue(self):
        engine = OrchestrationEngine()
        escalation_id = engine.add_to_escalation_queue({
            "node": "test",
            "error": "test error"
        })
        
        assert len(engine.escalation_queue) == 1
        assert engine.escalation_queue[0]["id"] == escalation_id
        assert engine.escalation_queue[0]["resolved"] is False
    
    def test_get_pending_escalations(self):
        engine = OrchestrationEngine()
        engine.add_to_escalation_queue({"node": "a"})
        engine.add_to_escalation_queue({"node": "b"})
        engine.escalation_queue[0]["resolved"] = True
        
        pending = engine.get_pending_escalations()
        
        assert len(pending) == 1
        assert pending[0]["node"] == "b"
    
    def test_resolve_escalation_approve(self):
        engine = OrchestrationEngine()
        esc_id = engine.add_to_escalation_queue({"node": "test"})
        
        result = engine.resolve_escalation(esc_id, approved=True, user_input="go ahead")
        
        assert result["success"] is True
        assert engine.escalation_queue[0]["approved"] is True
        assert engine.escalation_queue[0]["resolved"] is True
    
    def test_resolve_escalation_deny(self):
        engine = OrchestrationEngine()
        esc_id = engine.add_to_escalation_queue({"node": "test"})
        
        result = engine.resolve_escalation(esc_id, approved=False, reason="Too risky")
        
        assert result["success"] is True
        assert engine.escalation_queue[0]["approved"] is False
        assert engine.escalation_queue[0]["reason"] == "Too risky"
    
    def test_resolve_nonexistent_escalation(self):
        engine = OrchestrationEngine()
        result = engine.resolve_escalation("fake_id", approved=True)
        
        assert result["success"] is False
        assert "not found" in result["error"]
    
    def test_get_chain_status_nonexistent(self):
        engine = OrchestrationEngine()
        status = engine.get_chain_status("nonexistent")
        
        assert status["exists"] is False
    
    def test_get_chain_status_existing(self):
        engine = OrchestrationEngine()
        engine.create_research_chain()
        
        status = engine.get_chain_status("research")
        
        assert status["exists"] is True
        assert status["name"] == "research"
        assert status["node_count"] == 4


class TestCodeGenerationChainValidation:
    @pytest.mark.asyncio
    async def test_validate_rejects_dangerous_patterns(self):
        engine = OrchestrationEngine()
        chain = engine.create_code_generation_chain()
        validate_node = chain.nodes[1]
        
        dangerous_code = "import os; os.system('rm -rf /')"
        result = await validate_node.execute(dangerous_code)
        
        assert result["success"] is False
        assert "Dangerous pattern" in result["error"]
    
    @pytest.mark.asyncio
    async def test_validate_rejects_syntax_errors(self):
        engine = OrchestrationEngine()
        chain = engine.create_code_generation_chain()
        validate_node = chain.nodes[1]
        
        bad_code = "def broken(\n    return"
        result = await validate_node.execute(bad_code)
        
        assert result["success"] is False
        assert "Syntax error" in result["error"]
    
    @pytest.mark.asyncio
    async def test_validate_accepts_safe_code(self):
        engine = OrchestrationEngine()
        chain = engine.create_code_generation_chain()
        validate_node = chain.nodes[1]
        
        safe_code = "def hello():\n    return 'world'"
        result = await validate_node.execute(safe_code)
        
        assert result["success"] is True


class TestDataExportChainValidation:
    @pytest.mark.asyncio
    async def test_validates_authentication(self):
        engine = OrchestrationEngine()
        chain = engine.create_data_export_chain()
        validate_node = chain.nodes[0]
        
        result = await validate_node.execute({"user_authenticated": False})
        
        assert result["success"] is False
        assert "not authenticated" in result["error"]
    
    @pytest.mark.asyncio
    async def test_validates_data_presence(self):
        engine = OrchestrationEngine()
        chain = engine.create_data_export_chain()
        validate_node = chain.nodes[0]
        
        result = await validate_node.execute({"user_authenticated": True})
        
        assert result["success"] is False
        assert "No data" in result["error"]
    
    @pytest.mark.asyncio
    async def test_approval_always_escalates(self):
        engine = OrchestrationEngine()
        chain = engine.create_data_export_chain()
        approval_node = chain.nodes[2]
        approval_node.max_retries = 0
        
        result = await approval_node.execute({
            "user_authenticated": True,
            "data": [1, 2, 3],
            "item_count": 3
        })
        
        assert result["success"] is False
        assert result.get("escalate") is True


class TestWorkflowConfig:
    def test_default_config_values(self):
        assert WORKFLOW_CONFIG["enable_chaining"] is True
        assert WORKFLOW_CONFIG["max_chain_length"] == 10
        assert WORKFLOW_CONFIG["escalation_timeout"] == 300
        assert WORKFLOW_CONFIG["retry_backoff_factor"] == 2.0
        assert WORKFLOW_CONFIG["max_retries_per_node"] == 3


class TestIntegration:
    @pytest.mark.asyncio
    async def test_full_simple_chain_execution(self):
        engine = OrchestrationEngine()
        
        chain = WorkflowChain("simple")
        chain.add_node(ChainNode("double", lambda x: x * 2))
        chain.add_node(ChainNode("add_ten", lambda x: x + 10))
        chain.add_node(ChainNode("stringify", lambda x: f"Result: {x}"))
        
        engine.chains["simple"] = chain
        
        result = await engine.run_chain("simple", 5)
        
        assert result["success"] is True
        assert result["output"] == "Result: 20"
    
    @pytest.mark.asyncio
    async def test_escalation_flow_integration(self):
        engine = OrchestrationEngine()
        
        def requires_approval(x):
            if x.get("needs_approval"):
                raise Exception(f"Approve export of {x.get('count', 0)} items?")
            return x
        
        chain = WorkflowChain("escalation_flow")
        chain.add_node(ChainNode("approve", requires_approval, escalate_on_fail=True, max_retries=0))
        
        engine.chains["escalation_flow"] = chain
        
        result = await engine.run_chain("escalation_flow", {"needs_approval": True, "count": 100})
        
        assert result["success"] is False
        assert result.get("escalation_pending") is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
