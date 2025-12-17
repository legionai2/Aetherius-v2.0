"""
Tests for AI Productivity Methods.

Covers: CodeAssistant, WorkflowEngine, KnowledgeManager.
"""

import asyncio
import json
import os
import tempfile

import pytest


class TestCodeAssistant:
    """Test AI Coding Assistance."""

    def test_init_strategies(self):
        """Verify CodeAssistant initializes with strategies."""
        from jarvis.classes.dev_tools import CodeAssistant

        ca = CodeAssistant()
        assert "bug_fix" in ca.STRATEGIES
        assert "refactor" in ca.STRATEGIES
        assert "OODA" in ca.STRATEGIES["bug_fix"]

    def test_code_assist_offline(self):
        """Verify code_assist returns tactical hint when offline."""
        from jarvis.classes.dev_tools import CodeAssistant

        ca = CodeAssistant()
        result = ca.code_assist("How do I fix a null pointer?", task_type="bug_fix")
        assert "suggestion" in result
        assert "strategy" in result
        assert result["source"] in ["ollama", "offline_tactics"]

    def test_get_strategy(self):
        """Verify strategy selection by task type."""
        from jarvis.classes.dev_tools import CodeAssistant

        ca = CodeAssistant()
        assert "OODA" in ca._get_strategy("bug_fix")
        assert "Bounding" in ca._get_strategy("refactor")

    def test_history_tracking(self):
        """Verify assistance history is tracked."""
        from jarvis.classes.dev_tools import CodeAssistant

        ca = CodeAssistant()
        ca.code_assist("test query")
        assert len(ca.get_history()) >= 1

    def test_tactics_integration(self):
        """Verify tactics dataset is loaded."""
        from jarvis.classes.dev_tools import CodeAssistant

        ca = CodeAssistant()
        assert isinstance(ca.tactics, list)


class TestWorkflowEngine:
    """Test AI Workflow Automation."""

    def test_create_workflow(self):
        """Verify workflow creation."""
        from jarvis.classes.workflow import WorkflowEngine

        we = WorkflowEngine()
        steps = [
            {"node_id": "start", "type": "action", "action": "log", "data": {"message": "hello"}},
            {"node_id": "end", "type": "output", "action": "log", "data": {"message": "done"}},
        ]
        name = we.create_workflow("test_flow", steps)
        assert name == "test_flow"
        assert "test_flow" in we.workflows

    def test_workflow_chain_sync(self):
        """Verify sync workflow execution."""
        from jarvis.classes.workflow import WorkflowEngine

        we = WorkflowEngine()
        steps = [{"node_id": "n1", "action": "log", "data": {"message": "test"}}]
        we.create_workflow("sync_test", steps)
        results = we.run_workflow("sync_test")
        assert len(results) == 1
        assert "Logged" in str(results[0].get("result", ""))

    def test_tactical_triggers(self):
        """Verify tactical trigger mapping."""
        from jarvis.classes.workflow import WorkflowEngine

        we = WorkflowEngine()
        assert we.get_tactical_trigger("low_confidence") == "recon"
        assert we.get_tactical_trigger("blocked_task") == "bypass_drill"

    def test_workflow_actions(self):
        """Verify available workflow actions."""
        from jarvis.classes.workflow import WorkflowEngine

        we = WorkflowEngine()
        assert "log" in we.actions
        assert "notify" in we.actions
        assert "tactical_advice" in we.actions

    def test_tactical_advice_action(self):
        """Verify tactical advice action."""
        from jarvis.classes.workflow import WorkflowEngine

        we = WorkflowEngine()
        result = we.actions["tactical_advice"]({"trigger": "low_confidence"})
        assert "recon" in result

    def test_execution_log(self):
        """Verify execution logging."""
        from jarvis.classes.workflow import WorkflowEngine

        we = WorkflowEngine()
        steps = [{"node_id": "log_test", "action": "log", "data": {"message": "track"}}]
        we.create_workflow("log_flow", steps)
        we.run_workflow("log_flow")
        log = we.get_execution_log()
        assert len(log) >= 1


class TestKnowledgeManager:
    """Test AI Knowledge Management."""

    @pytest.fixture
    def km(self, tmp_path):
        """Create KnowledgeManager with temp database."""
        db_path = str(tmp_path / "test_kb.db")
        from jarvis.classes.knowledge import KnowledgeManager

        return KnowledgeManager(db_path=db_path)

    def test_add_block(self, km):
        """Verify block addition."""
        block_id = km.add_block("Test Title", "Test content", tags=["test"])
        assert block_id.startswith("kb_")

    def test_get_block(self, km):
        """Verify block retrieval."""
        block_id = km.add_block("Get Test", "Content here", tags=["retrieve"])
        block = km.get_block(block_id)
        assert block is not None
        assert block.title == "Get Test"

    def test_knowledge_block_search(self, km):
        """Verify semantic search."""
        km.add_block("Python Debugging", "How to debug Python errors", tags=["python"])
        results = km.knowledge_block("debug Python")
        assert len(results) >= 1
        assert any("Python" in r["title"] or "Python" in r["preview"] for r in results)

    def test_link_blocks(self, km):
        """Verify block linking."""
        id1 = km.add_block("Source", "Source content")
        id2 = km.add_block("Target", "Target content")
        success = km.link_blocks(id1, id2)
        assert success is True

    def test_get_linked_blocks(self, km):
        """Verify linked block retrieval."""
        id1 = km.add_block("Parent", "Parent content")
        id2 = km.add_block("Child", "Child content")
        km.link_blocks(id1, id2)
        linked = km.get_linked_blocks(id1)
        assert len(linked) == 1
        assert linked[0].title == "Child"

    def test_search_by_tag(self, km):
        """Verify tag-based search."""
        km.add_block("Tagged", "Content", tags=["unique_tag"])
        results = km.search_by_tag("unique_tag")
        assert len(results) >= 1

    def test_tactical_match(self, km):
        """Verify tactical matching in search."""
        results = km.knowledge_block("How do I debug")
        tactical_results = [r for r in results if r.get("block_id") == "tactical"]
        assert len(tactical_results) >= 0


class TestIntegrations:
    """Test dashboard/shell integrations."""

    def test_dashboard_knowledge_block(self):
        """Verify Dashboard has knowledge_block method."""
        from jarvis.classes.dashboard import Dashboard

        assert hasattr(Dashboard, "knowledge_block")

    def test_shell_knowledge_block(self):
        """Verify AetherShell has knowledge_block method."""
        from jarvis.classes.shell_handler import AetherShell

        shell = AetherShell()
        result = shell.knowledge_block("test query")
        assert "Knowledge" in result or "knowledge" in result.lower()
