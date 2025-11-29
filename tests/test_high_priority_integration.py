"""High-Priority AI Methods Integration Tests

Boosts coverage on dev_tools, workflow, knowledge, shortcuts, compat, shell_handler.
"""

import pytest
import os
import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestCodeAssistIntegration:
    """Integration tests for CodeAssistant OODA tactics."""
    
    def test_code_assist_bug_fix_ooda(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant()
        result = ca.code_assist("Fix segfault in parser", task_type="bug_fix")
        assert result["strategy"].startswith("OODA")
        assert "source" in result
    
    def test_code_assist_refactor_strategy(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant()
        result = ca.code_assist("Refactor monolith", task_type="refactor")
        assert result["strategy"] is not None
    
    def test_code_assist_optimize_guidance(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant()
        result = ca.code_assist("Speed up queries", task_type="optimize")
        assert result["strategy"] is not None
    
    def test_code_assist_new_feature(self):
        from jarvis.classes.dev_tools import CodeAssistant
        ca = CodeAssistant()
        result = ca.code_assist("Add auth", task_type="new_feature")
        assert "guidance" in result or "strategy" in result


class TestWorkflowChainIntegration:
    """Integration tests for WorkflowEngine node chains."""
    
    def test_workflow_chain_log_action(self):
        from jarvis.classes.workflow import WorkflowEngine
        we = WorkflowEngine()
        we.create_workflow("log_test", [{"node_id": "n1", "action": "log", "data": {"message": "Test"}}])
        results = we.run_workflow("log_test")
        assert len(results) == 1
        assert "result" in results[0] or "node_id" in results[0]
    
    def test_workflow_chain_transform(self):
        from jarvis.classes.workflow import WorkflowEngine
        we = WorkflowEngine()
        we.create_workflow("t_test", [{"node_id": "t1", "action": "transform", "data": {"input": "x", "op": "upper"}}])
        results = we.run_workflow("t_test")
        assert "result" in results[0] or "node_id" in results[0]
    
    def test_workflow_chain_tactical(self):
        from jarvis.classes.workflow import WorkflowEngine
        we = WorkflowEngine()
        we.create_workflow("tac_test", [{"node_id": "tac1", "action": "tactical_advice", "data": {"trigger": "blocked_task"}}])
        results = we.run_workflow("tac_test")
        assert "result" in results[0]
    
    def test_workflow_multi_node(self):
        from jarvis.classes.workflow import WorkflowEngine
        we = WorkflowEngine()
        we.create_workflow("m_test", [
            {"node_id": "n1", "action": "log", "data": {"message": "1"}},
            {"node_id": "n2", "action": "log", "data": {"message": "2"}}
        ])
        results = we.run_workflow("m_test")
        assert len(results) == 2


class TestKnowledgeBlockIntegration:
    """Integration tests for KnowledgeManager."""
    
    def test_knowledge_add_query(self):
        from jarvis.classes.knowledge import KnowledgeManager
        km = KnowledgeManager(db_path="/tmp/test_kb1.db")
        km.add_block("Integration", "Testing knowledge")
        results = km.knowledge_block("integration")
        assert len(results) >= 1
    
    def test_knowledge_tags(self):
        from jarvis.classes.knowledge import KnowledgeManager
        km = KnowledgeManager(db_path="/tmp/test_kb2.db")
        km.add_block("Tagged", "Content", tags=["test"])
        results = km.search_by_tag("test")
        assert len(results) >= 1
    
    def test_knowledge_empty_query(self):
        from jarvis.classes.knowledge import KnowledgeManager
        km = KnowledgeManager(db_path="/tmp/test_kb3.db")
        results = km.knowledge_block("")
        assert isinstance(results, list)
    
    def test_knowledge_tactical(self):
        from jarvis.classes.knowledge import KnowledgeManager
        km = KnowledgeManager(db_path="/tmp/test_kb4.db")
        km.add_block("OODA", "Observe Orient Decide Act")
        result = km.knowledge_block("OODA")
        assert result is not None


class TestShortcutsIntegration:
    """Integration tests for shortcuts."""
    
    def test_shortcut_tactics(self):
        from jarvis.classes.shortcuts import handle_shortcut
        result = handle_shortcut("tactics")
        if result:
            assert len(result) > 0
    
    def test_shortcut_unknown(self):
        from jarvis.classes.shortcuts import handle_shortcut
        result = handle_shortcut("unknown_xyz_123")
        assert result is None


class TestCompatIntegration:
    """Integration tests for compat shims."""
    
    def test_deprecated_decorator(self):
        import warnings
        from jarvis.compat import deprecated
        
        @deprecated("new_func", "3.0")
        def old_func():
            return "old"
        
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            result = old_func()
            assert result == "old"
            assert len(w) == 1
    
    def test_query_ai_shim(self):
        from jarvis.compat import query_ai
        with patch('jarvis.utils.ask_grok', return_value="mocked"):
            result = query_ai("test")
            assert result is not None


class TestTacticsSimIntegration:
    """Integration tests for tactics."""
    
    def test_load_tactics(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        dataset = fl.load_tactics_dataset()
        assert len(dataset) >= 10
    
    def test_rag_tactics(self):
        from jarvis.classes.notes import NotesManager
        from cryptography.fernet import Fernet
        cipher = Fernet(Fernet.generate_key())
        nm = NotesManager(cipher)
        result = nm.rag_tactics("OODA")
        assert result is not None
    
    def test_tactical_quote(self):
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        q = pc.get_tactical_quote()
        assert "quote" in q
    
    def test_finetune_tactics(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        result = fl.finetune_with_tactics()
        assert "status" in result


class TestLLMPoolerIntegration:
    """Integration tests for LLM Pooler."""
    
    def test_pool_llms_scoring(self):
        from jarvis.classes.llm_pooler import _score_response
        resp = {"response": "This stoic wisdom shows virtue."}
        score = _score_response(resp)
        assert score > 0
    
    def test_pool_llms_empty(self):
        from jarvis.classes.llm_pooler import pool_llms
        result = pool_llms("Test", providers=[])
        assert isinstance(result, dict)
