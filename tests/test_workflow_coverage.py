"""Comprehensive tests for workflow.py - Target 85%+ coverage."""
import pytest
import asyncio
from unittest.mock import patch, MagicMock


class TestWorkflowNode:
    """Test WorkflowNode dataclass."""
    
    def test_workflow_node_creation(self):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(
            node_id="node_1",
            node_type=NodeType.ACTION,
            action="log"
        )
        assert node.node_id == "node_1"
        assert node.node_type == NodeType.ACTION
        assert node.action == "log"
        assert node.next_nodes == []
    
    def test_workflow_node_with_all_fields(self):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(
            node_id="node_2",
            node_type=NodeType.CONDITION,
            action="filter",
            next_nodes=["node_3", "node_4"],
            condition="data.get('value') > 10",
            data={"key": "value"}
        )
        assert node.condition == "data.get('value') > 10"
        assert len(node.next_nodes) == 2
        assert node.data == {"key": "value"}


class TestNodeType:
    """Test NodeType enum."""
    
    def test_node_types(self):
        from jarvis.classes.workflow import NodeType
        assert NodeType.ACTION.value == "action"
        assert NodeType.CONDITION.value == "condition"
        assert NodeType.TRIGGER.value == "trigger"
        assert NodeType.OUTPUT.value == "output"


class TestWorkflowEngine:
    """Test WorkflowEngine class."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    def test_engine_init(self, engine):
        assert engine.workflows == {}
        assert engine.execution_log == []
        assert len(engine.actions) >= 5
    
    def test_registered_actions(self, engine):
        assert "log" in engine.actions
        assert "notify" in engine.actions
        assert "transform" in engine.actions
        assert "filter" in engine.actions
        assert "aggregate" in engine.actions
        assert "tactical_advice" in engine.actions
    
    def test_log_action(self, engine):
        result = engine.actions["log"]({"message": "test"})
        assert "Logged: test" in result
    
    def test_notify_action(self, engine):
        result = engine.actions["notify"]({"target": "admin"})
        assert "Notify: admin" in result
    
    def test_transform_action(self, engine):
        result = engine.actions["transform"]({"key": "value"})
        assert result["transformed"] == True
        assert result["key"] == "value"
    
    def test_filter_action_pass(self, engine):
        result = engine.actions["filter"]({"pass": True, "data": "test"})
        assert result is not None
        assert result["data"] == "test"
    
    def test_filter_action_fail(self, engine):
        result = engine.actions["filter"]({"pass": False})
        assert result is None
    
    def test_aggregate_action(self, engine):
        result = engine.actions["aggregate"]({"items": [1, 2, 3]})
        assert result["count"] == 3
    
    def test_aggregate_empty(self, engine):
        result = engine.actions["aggregate"]({})
        assert result["count"] == 0


class TestTacticalTriggers:
    """Test tactical trigger system."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    def test_tactical_triggers_defined(self, engine):
        assert "low_confidence" in engine.TACTICAL_TRIGGERS
        assert "high_error_rate" in engine.TACTICAL_TRIGGERS
        assert "blocked_task" in engine.TACTICAL_TRIGGERS
        assert "slow_response" in engine.TACTICAL_TRIGGERS
    
    def test_get_tactical_trigger_exists(self, engine):
        result = engine.get_tactical_trigger("low_confidence")
        assert result == "recon"
    
    def test_get_tactical_trigger_not_exists(self, engine):
        result = engine.get_tactical_trigger("unknown_trigger")
        assert result is None
    
    def test_tactical_advice_action(self, engine):
        result = engine.actions["tactical_advice"]({"trigger": "low_confidence"})
        assert "recon" in result
    
    def test_tactical_advice_unknown(self, engine):
        result = engine.actions["tactical_advice"]({"trigger": "unknown"})
        assert "ooda_loop" in result


class TestCreateWorkflow:
    """Test workflow creation."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    def test_create_simple_workflow(self, engine):
        steps = [
            {"node_id": "start", "type": "action", "action": "log", "data": {"message": "Starting"}},
            {"node_id": "end", "type": "output", "action": "notify"}
        ]
        name = engine.create_workflow("test_flow", steps)
        assert name == "test_flow"
        assert "test_flow" in engine.workflows
        assert len(engine.workflows["test_flow"]) == 2
    
    def test_create_workflow_with_conditions(self, engine):
        steps = [
            {"node_id": "check", "type": "condition", "action": "filter", 
             "condition": "data.get('enabled', False)", "next": ["yes", "no"]}
        ]
        engine.create_workflow("conditional", steps)
        assert engine.workflows["conditional"][0].condition == "data.get('enabled', False)"
    
    def test_create_workflow_auto_ids(self, engine):
        steps = [
            {"type": "action", "action": "log"},
            {"type": "action", "action": "notify"}
        ]
        engine.create_workflow("auto_ids", steps)
        assert engine.workflows["auto_ids"][0].node_id == "node_0"
        assert engine.workflows["auto_ids"][1].node_id == "node_1"


class TestExecuteNode:
    """Test node execution."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    @pytest.mark.asyncio
    async def test_execute_log_node(self, engine):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(node_id="log1", node_type=NodeType.ACTION, action="log", data={"message": "test"})
        result = await engine.execute_node(node, {})
        assert result["node_id"] == "log1"
        assert "Logged" in result["result"]
    
    @pytest.mark.asyncio
    async def test_execute_unknown_action(self, engine):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(node_id="bad", node_type=NodeType.ACTION, action="nonexistent")
        result = await engine.execute_node(node, {})
        assert "error" in result
        assert "Unknown action" in result["error"]
    
    @pytest.mark.asyncio
    async def test_execute_with_condition_true(self, engine):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(
            node_id="cond1", node_type=NodeType.CONDITION, action="log",
            condition="data.get('value') > 5", data={"message": "passed"}
        )
        result = await engine.execute_node(node, {"value": 10})
        assert result["node_id"] == "cond1"
        assert "result" in result
    
    @pytest.mark.asyncio
    async def test_execute_with_condition_false(self, engine):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(
            node_id="cond2", node_type=NodeType.CONDITION, action="log",
            condition="data.get('value') > 5", data={"message": "skipped"}
        )
        result = await engine.execute_node(node, {"value": 2})
        assert result["skipped"] == True
        assert result["reason"] == "condition_false"


class TestWorkflowChain:
    """Test workflow chain execution."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    @pytest.mark.asyncio
    async def test_chain_nonexistent_workflow(self, engine):
        results = await engine.workflow_chain("missing")
        assert len(results) == 1
        assert "error" in results[0]
        assert "not found" in results[0]["error"]
    
    @pytest.mark.asyncio
    async def test_chain_simple_workflow(self, engine):
        steps = [
            {"node_id": "step1", "action": "log", "data": {"message": "first"}},
            {"node_id": "step2", "action": "log", "data": {"message": "second"}}
        ]
        engine.create_workflow("simple", steps)
        results = await engine.workflow_chain("simple")
        assert len(results) == 2
        assert results[0]["node_id"] == "step1"
        assert results[1]["node_id"] == "step2"
    
    @pytest.mark.asyncio
    async def test_chain_with_context(self, engine):
        steps = [{"node_id": "ctx", "action": "transform", "data": {"extra": "field"}}]
        engine.create_workflow("with_ctx", steps)
        results = await engine.workflow_chain("with_ctx", {"initial": "data"})
        assert len(results) == 1
    
    @pytest.mark.asyncio
    async def test_chain_logs_execution(self, engine):
        steps = [{"node_id": "logged", "action": "log", "data": {"message": "test"}}]
        engine.create_workflow("logged", steps)
        await engine.workflow_chain("logged")
        log = engine.get_execution_log()
        assert len(log) >= 1
        assert log[-1]["workflow"] == "logged"


class TestRunWorkflow:
    """Test synchronous workflow execution."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    def test_run_workflow_sync(self, engine):
        steps = [
            {"node_id": "sync1", "action": "log", "data": {"message": "sync test"}}
        ]
        engine.create_workflow("sync_flow", steps)
        results = engine.run_workflow("sync_flow")
        assert len(results) == 1
        assert results[0]["node_id"] == "sync1"
    
    def test_run_workflow_with_context(self, engine):
        steps = [{"node_id": "ctx", "action": "aggregate", "data": {"items": [1, 2]}}]
        engine.create_workflow("agg_flow", steps)
        results = engine.run_workflow("agg_flow", {"extra": "data"})
        assert results[0]["result"]["count"] == 2


class TestOODAExecute:
    """Test OODA reasoning integration."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    def test_ooda_execute(self, engine):
        with patch('jarvis.classes.workflow.OODA_loop') as mock_ooda:
            mock_result = MagicMock()
            mock_result.decision = "proceed"
            mock_result.orientation = {"risk_level": "low", "hypotheses": ["h1"]}
            mock_result.success = True
            mock_ooda.return_value = mock_result
            
            result = engine.ooda_execute("test query")
            assert result["decision"] == "proceed"
            assert result["risk"] == "low"
            assert result["success"] == True
    
    def test_ooda_execute_with_tools(self, engine):
        with patch('jarvis.classes.workflow.OODA_loop') as mock_ooda:
            mock_result = MagicMock()
            mock_result.decision = "use_tool"
            mock_result.orientation = {}
            mock_result.success = True
            mock_ooda.return_value = mock_result
            
            result = engine.ooda_execute("query", tools=["log", "notify"])
            mock_ooda.assert_called()


class TestExecutionLog:
    """Test execution log functionality."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    def test_execution_log_limit(self, engine):
        for i in range(25):
            engine.execution_log.append({"id": i})
        log = engine.get_execution_log()
        assert len(log) == 20


class TestAsyncWorkflowExecution:
    """Test async workflow execution with branching."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    @pytest.mark.asyncio
    async def test_workflow_with_transform_context(self, engine):
        steps = [
            {"node_id": "transform1", "action": "transform", "data": {"value": 1}},
            {"node_id": "log1", "action": "log", "data": {"message": "after transform"}}
        ]
        engine.create_workflow("transform_flow", steps)
        results = await engine.workflow_chain("transform_flow")
        assert len(results) == 2
        assert results[0]["result"].get("transformed") == True
    
    @pytest.mark.asyncio
    async def test_workflow_exception_handling(self, engine):
        def bad_action(data):
            raise ValueError("intentional error")
        
        engine.actions["bad"] = bad_action
        steps = [{"node_id": "bad1", "action": "bad", "data": {}}]
        engine.create_workflow("error_flow", steps)
        results = await engine.workflow_chain("error_flow")
        assert any("error" in str(r).lower() for r in results)
    
    @pytest.mark.asyncio
    async def test_workflow_aggregate_items(self, engine):
        steps = [
            {"node_id": "agg1", "action": "aggregate", "data": {"items": ["a", "b", "c"]}}
        ]
        engine.create_workflow("agg_flow", steps)
        results = await engine.workflow_chain("agg_flow")
        assert results[0]["result"]["count"] == 3
    
    @pytest.mark.asyncio
    async def test_workflow_filter_pass(self, engine):
        steps = [
            {"node_id": "filter1", "action": "filter", "data": {"pass": True, "value": 42}}
        ]
        engine.create_workflow("filter_pass", steps)
        results = await engine.workflow_chain("filter_pass")
        assert results[0]["result"]["value"] == 42
    
    @pytest.mark.asyncio
    async def test_workflow_filter_fail(self, engine):
        steps = [
            {"node_id": "filter1", "action": "filter", "data": {"pass": False}}
        ]
        engine.create_workflow("filter_fail", steps)
        results = await engine.workflow_chain("filter_fail")
        assert results[0]["result"] is None


class TestWorkflowConditions:
    """Test conditional workflow execution."""
    
    @pytest.fixture
    def engine(self):
        from jarvis.classes.workflow import WorkflowEngine
        return WorkflowEngine()
    
    @pytest.mark.asyncio
    async def test_condition_true_executes(self, engine):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(
            node_id="cond",
            node_type=NodeType.CONDITION,
            action="log",
            condition="data.get('enabled') == True",
            data={"message": "enabled"}
        )
        result = await engine.execute_node(node, {"enabled": True})
        assert "result" in result
        assert result.get("skipped") != True
    
    @pytest.mark.asyncio
    async def test_condition_false_skips(self, engine):
        from jarvis.classes.workflow import WorkflowNode, NodeType
        node = WorkflowNode(
            node_id="cond",
            node_type=NodeType.CONDITION,
            action="log",
            condition="data.get('enabled') == True",
            data={"message": "disabled"}
        )
        result = await engine.execute_node(node, {"enabled": False})
        assert result.get("skipped") == True
        assert result.get("reason") == "condition_false"
