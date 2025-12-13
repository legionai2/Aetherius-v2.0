"""
Comprehensive test suite for jarvis/classes/workflow.py.
Target: 45+ tests, 85% coverage.
Tests workflow nodes, chains, orchestration, OODA execution, and async operations.
"""

import os
import pytest
import asyncio
from unittest.mock import patch, MagicMock, AsyncMock
from datetime import datetime


class TestNodeType:
    """Tests for NodeType enum."""
    
    def test_action_type_exists(self):
        from jarvis.classes.workflow import NodeType
        assert NodeType.ACTION.value == "action"
    
    def test_condition_type_exists(self):
        from jarvis.classes.workflow import NodeType
        assert NodeType.CONDITION.value == "condition"
    
    def test_trigger_type_exists(self):
        from jarvis.classes.workflow import NodeType
        assert NodeType.TRIGGER.value == "trigger"
    
    def test_output_type_exists(self):
        from jarvis.classes.workflow import NodeType
        assert NodeType.OUTPUT.value == "output"


class TestNodeStatus:
    """Tests for NodeStatus enum."""
    
    def test_pending_status(self):
        from jarvis.classes.workflow import NodeStatus
        assert NodeStatus.PENDING.value == "pending"
    
    def test_running_status(self):
        from jarvis.classes.workflow import NodeStatus
        assert NodeStatus.RUNNING.value == "running"
    
    def test_success_status(self):
        from jarvis.classes.workflow import NodeStatus
        assert NodeStatus.SUCCESS.value == "success"
    
    def test_failed_status(self):
        from jarvis.classes.workflow import NodeStatus
        assert NodeStatus.FAILED.value == "failed"
    
    def test_escalated_status(self):
        from jarvis.classes.workflow import NodeStatus
        assert NodeStatus.ESCALATED.value == "escalated"


class TestChainNode:
    """Tests for ChainNode class."""
    
    def test_init_default_values(self):
        from jarvis.classes.workflow import ChainNode, NodeStatus
        node = ChainNode("test", lambda x: x)
        assert node.name == "test"
        assert node.retry_on_fail is False
        assert node.max_retries == 3
        assert node.escalate_on_fail is False
        assert node.status == NodeStatus.PENDING
    
    def test_init_custom_values(self):
        from jarvis.classes.workflow import ChainNode
        node = ChainNode("test", lambda x: x, retry_on_fail=True, max_retries=5, escalate_on_fail=True)
        assert node.retry_on_fail is True
        assert node.max_retries == 5
        assert node.escalate_on_fail is True
    
    def test_reset_clears_state(self):
        from jarvis.classes.workflow import ChainNode, NodeStatus
        node = ChainNode("test", lambda x: x)
        node.status = NodeStatus.SUCCESS
        node.output = "some output"
        node.error = "some error"
        node.retries = 3
        
        node.reset()
        
        assert node.status == NodeStatus.PENDING
        assert node.output is None
        assert node.error is None
        assert node.retries == 0
    
    @pytest.mark.asyncio
    async def test_execute_sync_function_success(self):
        from jarvis.classes.workflow import ChainNode, NodeStatus
        node = ChainNode("test", lambda x: x * 2)
        result = await node.execute(5)
        
        assert result["success"] is True
        assert result["output"] == 10
        assert node.status == NodeStatus.SUCCESS
    
    @pytest.mark.asyncio
    async def test_execute_async_function_success(self):
        from jarvis.classes.workflow import ChainNode, NodeStatus
        
        async def async_func(x):
            return x * 3
        
        node = ChainNode("test", async_func)
        result = await node.execute(4)
        
        assert result["success"] is True
        assert result["output"] == 12
        assert node.status == NodeStatus.SUCCESS
    
    @pytest.mark.asyncio
    async def test_execute_failure_no_retry(self):
        from jarvis.classes.workflow import ChainNode, NodeStatus
        
        def failing_func(x):
            raise ValueError("test error")
        
        node = ChainNode("test", failing_func, retry_on_fail=False)
        result = await node.execute("input")
        
        assert result["success"] is False
        assert "test error" in result["error"]
        assert node.status == NodeStatus.FAILED
    
    @pytest.mark.asyncio
    async def test_execute_failure_with_retry(self):
        from jarvis.classes.workflow import ChainNode, NodeStatus
        
        call_count = 0
        def sometimes_fails(x):
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ValueError("retry me")
            return "success"
        
        node = ChainNode("test", sometimes_fails, retry_on_fail=True, max_retries=3)
        with patch('asyncio.sleep', return_value=None):
            result = await node.execute("input")
        
        assert result["success"] is True
        assert call_count == 2
    
    @pytest.mark.asyncio
    async def test_execute_escalation_on_fail(self):
        from jarvis.classes.workflow import ChainNode, NodeStatus
        
        def failing_func(x):
            raise ValueError("escalate me")
        
        node = ChainNode("test", failing_func, escalate_on_fail=True)
        result = await node.execute("input")
        
        assert result["success"] is False
        assert result["escalate"] is True
        assert node.status == NodeStatus.ESCALATED


class TestWorkflowChain:
    """Tests for WorkflowChain class."""
    
    def test_init(self):
        from jarvis.classes.workflow import WorkflowChain
        chain = WorkflowChain("test_chain")
        assert chain.name == "test_chain"
        assert chain.nodes == []
        assert chain.escalation_callback is None
        assert chain.current_node_index == 0
        assert chain.paused is False
    
    def test_add_node(self):
        from jarvis.classes.workflow import WorkflowChain, ChainNode
        chain = WorkflowChain("test")
        node = ChainNode("step1", lambda x: x)
        
        result = chain.add_node(node)
        
        assert len(chain.nodes) == 1
        assert result is chain
    
    def test_add_node_exceeds_max_length(self):
        from jarvis.classes.workflow import WorkflowChain, ChainNode, WORKFLOW_CONFIG
        chain = WorkflowChain("test")
        
        for i in range(WORKFLOW_CONFIG["max_chain_length"]):
            chain.add_node(ChainNode(f"step{i}", lambda x: x))
        
        with pytest.raises(ValueError, match="Max chain length"):
            chain.add_node(ChainNode("overflow", lambda x: x))
    
    def test_set_escalation_callback(self):
        from jarvis.classes.workflow import WorkflowChain
        chain = WorkflowChain("test")
        callback = MagicMock()
        
        result = chain.set_escalation_callback(callback)
        
        assert chain.escalation_callback is callback
        assert result is chain
    
    def test_reset(self):
        from jarvis.classes.workflow import WorkflowChain, ChainNode, NodeStatus
        chain = WorkflowChain("test")
        node = ChainNode("step1", lambda x: x)
        node.status = NodeStatus.SUCCESS
        chain.nodes.append(node)
        chain.current_node_index = 5
        chain.paused = True
        chain.history = [{"test": "data"}]
        
        chain.reset()
        
        assert chain.current_node_index == 0
        assert chain.paused is False
        assert chain.history == []
        assert node.status == NodeStatus.PENDING
    
    @pytest.mark.asyncio
    async def test_execute_success(self):
        from jarvis.classes.workflow import WorkflowChain, ChainNode
        chain = WorkflowChain("test")
        chain.add_node(ChainNode("step1", lambda x: x + 1))
        chain.add_node(ChainNode("step2", lambda x: x * 2))
        
        result = await chain.execute(5)
        
        assert result["success"] is True
        assert result["output"] == 12
        assert result["completed_nodes"] == 2
    
    @pytest.mark.asyncio
    async def test_execute_failure_without_escalation(self):
        from jarvis.classes.workflow import WorkflowChain, ChainNode
        chain = WorkflowChain("test")
        chain.add_node(ChainNode("step1", lambda x: x + 1))
        chain.add_node(ChainNode("step2", lambda x: 1/0))
        
        result = await chain.execute(5)
        
        assert result["success"] is False
        assert "error" in result
        assert result["completed_nodes"] == 1
    
    @pytest.mark.asyncio
    async def test_execute_with_escalation_approved(self):
        from jarvis.classes.workflow import WorkflowChain, ChainNode
        
        def failing_func(x):
            raise ValueError("need approval")
        
        chain = WorkflowChain("test")
        chain.add_node(ChainNode("step1", failing_func, escalate_on_fail=True))
        chain.add_node(ChainNode("step2", lambda x: x * 2))
        
        escalation_called = False
        async def approve_callback(**kwargs):
            nonlocal escalation_called
            escalation_called = True
            assert "node" in kwargs
            assert "error" in kwargs
            assert kwargs["node"] == "step1"
            return {"approved": True, "input": 10}
        
        chain.set_escalation_callback(approve_callback)
        result = await chain.execute(5)
        
        assert escalation_called is True
        assert result["success"] is True
        assert result["output"] == 20
        assert len(chain.history) == 2
    
    @pytest.mark.asyncio
    async def test_execute_with_escalation_denied(self):
        from jarvis.classes.workflow import WorkflowChain, ChainNode
        
        def failing_func(x):
            raise ValueError("need approval")
        
        chain = WorkflowChain("test")
        chain.add_node(ChainNode("step1", failing_func, escalate_on_fail=True))
        
        async def deny_callback(**kwargs):
            return {"approved": False, "reason": "User denied"}
        
        chain.set_escalation_callback(deny_callback)
        result = await chain.execute(5)
        
        assert result["success"] is False
        assert result["aborted"] is True
    
    @pytest.mark.asyncio
    async def test_execute_escalation_no_callback(self):
        from jarvis.classes.workflow import WorkflowChain, ChainNode
        
        def failing_func(x):
            raise ValueError("need approval")
        
        chain = WorkflowChain("test")
        chain.add_node(ChainNode("step1", failing_func, escalate_on_fail=True))
        
        result = await chain.execute(5)
        
        assert result["success"] is False
        assert result["escalation_pending"] is True


class TestWorkflowConfig:
    """Tests for WORKFLOW_CONFIG constants."""
    
    def test_enable_chaining_default(self):
        from jarvis.classes.workflow import WORKFLOW_CONFIG
        assert WORKFLOW_CONFIG["enable_chaining"] is True
    
    def test_max_chain_length_default(self):
        from jarvis.classes.workflow import WORKFLOW_CONFIG
        assert WORKFLOW_CONFIG["max_chain_length"] == 10
    
    def test_escalation_timeout_default(self):
        from jarvis.classes.workflow import WORKFLOW_CONFIG
        assert WORKFLOW_CONFIG["escalation_timeout"] == 300
    
    def test_retry_backoff_factor_default(self):
        from jarvis.classes.workflow import WORKFLOW_CONFIG
        assert WORKFLOW_CONFIG["retry_backoff_factor"] == 2.0


class TestWorkflowEngine:
    """Tests for WorkflowEngine class."""
    
    def test_init(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        assert engine.workflows == {}
        assert engine.execution_log == []
        assert "log" in engine.actions
    
    def test_create_workflow(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        steps = [
            {"node_id": "step1", "type": "action", "action": "log", "data": {"message": "test"}}
        ]
        
        result = engine.create_workflow("test_flow", steps)
        
        assert result == "test_flow"
        assert "test_flow" in engine.workflows
    
    def test_create_workflow_auto_node_id(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        steps = [{"type": "action", "action": "log"}]
        engine.create_workflow("test", steps)
        
        assert engine.workflows["test"][0].node_id == "node_0"
    
    @pytest.mark.asyncio
    async def test_execute_node_success(self):
        from jarvis.classes.workflow import WorkflowEngine, WorkflowNode, NodeType
        engine = WorkflowEngine()
        
        node = WorkflowNode("test", NodeType.ACTION, "log", data={"message": "hello"})
        result = await engine.execute_node(node, {})
        
        assert "node_id" in result
        assert "result" in result
    
    @pytest.mark.asyncio
    async def test_execute_node_unknown_action(self):
        from jarvis.classes.workflow import WorkflowEngine, WorkflowNode, NodeType
        engine = WorkflowEngine()
        
        node = WorkflowNode("test", NodeType.ACTION, "unknown_action")
        result = await engine.execute_node(node, {})
        
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_execute_node_condition_false(self):
        from jarvis.classes.workflow import WorkflowEngine, WorkflowNode, NodeType
        engine = WorkflowEngine()
        
        node = WorkflowNode("test", NodeType.CONDITION, "log", condition="nonexistent_key")
        result = await engine.execute_node(node, {})
        
        assert result["skipped"] is True
    
    @pytest.mark.asyncio
    async def test_workflow_chain_success(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        steps = [
            {"node_id": "step1", "type": "action", "action": "log", "data": {"message": "test"}}
        ]
        engine.create_workflow("test_flow", steps)
        
        results = await engine.workflow_chain("test_flow")
        
        assert len(results) == 1
        assert "error" not in results[0]
    
    @pytest.mark.asyncio
    async def test_workflow_chain_not_found(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        results = await engine.workflow_chain("nonexistent")
        
        assert results[0]["error"] == "Workflow 'nonexistent' not found"
    
    def test_run_workflow_sync(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        steps = [
            {"node_id": "step1", "type": "action", "action": "log", "data": {"message": "sync test"}}
        ]
        engine.create_workflow("sync_flow", steps)
        
        results = engine.run_workflow("sync_flow")
        
        assert len(results) == 1
    
    def test_get_tactical_trigger(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        result = engine.get_tactical_trigger("low_confidence")
        assert result == "recon"
    
    def test_get_tactical_trigger_unknown(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        result = engine.get_tactical_trigger("unknown")
        assert result is None
    
    def test_get_execution_log(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        engine.execution_log = [{"test": i} for i in range(25)]
        
        result = engine.get_execution_log()
        
        assert len(result) == 20


class TestWorkflowEngineSafeEval:
    """Tests for _safe_eval_condition() method."""
    
    def test_empty_condition_returns_true(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        assert engine._safe_eval_condition("", {}) is True
    
    def test_equality_condition(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        assert engine._safe_eval_condition('status == "active"', {"status": "active"}) is True
        assert engine._safe_eval_condition('status == "active"', {"status": "inactive"}) is False
    
    def test_in_data_condition(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        assert engine._safe_eval_condition("key in data", {"key": "value"}) is True
        assert engine._safe_eval_condition("missing in data", {"key": "value"}) is False
    
    def test_data_get_condition(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        assert engine._safe_eval_condition("data.get('flag')", {"flag": True}) is True
        assert engine._safe_eval_condition("data.get('flag')", {"flag": False}) is False
    
    def test_simple_key_condition(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        assert engine._safe_eval_condition("enabled", {"enabled": True}) is True
        assert engine._safe_eval_condition("enabled", {"enabled": False}) is False


class TestWorkflowEngineActions:
    """Tests for registered actions."""
    
    def test_log_action(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.actions["log"]({"message": "test message"})
        assert "test message" in result
    
    def test_notify_action(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.actions["notify"]({"target": "admin"})
        assert "admin" in result
    
    def test_transform_action(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.actions["transform"]({"key": "value"})
        assert result["transformed"] is True
        assert result["key"] == "value"
    
    def test_filter_action_pass(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.actions["filter"]({"pass": True, "data": "test"})
        assert result is not None
    
    def test_filter_action_fail(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.actions["filter"]({"pass": False})
        assert result is None
    
    def test_aggregate_action(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.actions["aggregate"]({"items": [1, 2, 3, 4, 5]})
        assert result["count"] == 5
    
    def test_tactical_advice_action(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.actions["tactical_advice"]({"trigger": "low_confidence"})
        assert "recon" in result


class TestWorkflowEngineGuardrails:
    """Tests for guardrails actions."""
    
    def test_guardrails_check_no_manager(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        with patch('jarvis.classes.workflow._get_guardrails', return_value=None):
            result = engine._guardrails_check({"text": "test"})
            assert result["passed"] is True
            assert "error" in result
    
    def test_guardrails_filter_blocked(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        with patch.object(engine, '_guardrails_check', return_value={"blocked": True}):
            result = engine._guardrails_filter({"text": "blocked content"})
            assert result is None
    
    def test_guardrails_filter_passed(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        with patch.object(engine, '_guardrails_check', return_value={
            "blocked": False, "passed": True, "modified_text": "test", "flagged": []
        }):
            result = engine._guardrails_filter({"text": "test"})
            assert result is not None
            assert result["guardrails_passed"] is True


class TestOrchestrationEngine:
    """Tests for OrchestrationEngine class."""
    
    def test_init(self):
        from jarvis.classes.workflow import OrchestrationEngine
        with patch('jarvis.classes.workflow._get_guardrails', return_value=None):
            engine = OrchestrationEngine()
            assert engine.chains == {}
            assert engine.escalation_queue == []
    
    def test_create_research_chain(self):
        from jarvis.classes.workflow import OrchestrationEngine
        with patch('jarvis.classes.workflow._get_guardrails', return_value=None):
            engine = OrchestrationEngine()
            chain = engine.create_research_chain()
            assert chain.name == "research"
            assert len(chain.nodes) > 0


class TestIDEChainIntegration:
    """Tests for IDE chain functionality."""
    
    def test_create_ide_chain(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.create_ide_chain()
        assert result == "ide_chain"
        assert "ide_chain" in engine.workflows
    
    def test_register_ide_actions_no_ide(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        with patch('jarvis.ide.IDEChain', side_effect=ImportError):
            engine.register_ide_actions()
        
        result = engine.actions["ide_generate"]({"prompt": "test"})
        assert "error" in result
    
    @pytest.mark.asyncio
    async def test_run_ide_chain(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        engine.register_ide_actions()
        
        results = await engine.run_ide_chain("create a hello world function")
        assert len(results) > 0


class TestOODAExecution:
    """Tests for OODA loop execution."""
    
    def test_ooda_execute(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        
        mock_result = MagicMock()
        mock_result.decision = "test decision"
        mock_result.orientation = {"risk_level": "low", "hypotheses": []}
        mock_result.success = True
        
        with patch('jarvis.classes.workflow.OODA_loop', return_value=mock_result):
            result = engine.ooda_execute("test query")
            assert result["decision"] == "test decision"
            assert result["success"] is True
