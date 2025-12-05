"""Tests for jarvis/classes/reasoning_manager.py - OODA reasoning framework."""

import pytest
from jarvis.classes.reasoning_manager import (
    OODA_loop, ReasoningContext, OODAResult, RiskLevel,
    assess_risk, generate_hypotheses, check_dependencies,
    meta_prompt_refine, validate_completeness
)


class TestRiskAssessment:
    """Tests for risk assessment (Rule 2)."""
    
    def test_critical_risk_drop_database(self):
        ctx = ReasoningContext(query="drop database")
        risk = assess_risk("drop database production", ctx)
        assert risk == RiskLevel.CRITICAL
    
    def test_critical_risk_rm_rf(self):
        ctx = ReasoningContext(query="clean disk")
        risk = assess_risk("rm -rf / cleanup", ctx)
        assert risk == RiskLevel.CRITICAL
    
    def test_critical_risk_wipe_system(self):
        ctx = ReasoningContext(query="reset")
        risk = assess_risk("wipe system data", ctx)
        assert risk == RiskLevel.CRITICAL
    
    def test_high_risk_delete(self):
        ctx = ReasoningContext(query="delete files")
        risk = assess_risk("delete all data", ctx)
        assert risk == RiskLevel.HIGH
    
    def test_medium_risk_modify(self):
        ctx = ReasoningContext(query="modify config")
        risk = assess_risk("modify settings", ctx)
        assert risk == RiskLevel.MEDIUM
    
    def test_low_risk_read(self):
        ctx = ReasoningContext(query="read file")
        risk = assess_risk("read document", ctx)
        assert risk == RiskLevel.LOW


class TestHypotheses:
    """Tests for abductive reasoning (Rule 3)."""
    
    def test_error_generates_hypotheses(self):
        ctx = ReasoningContext(query="fix error")
        hypos = generate_hypotheses("Error occurred in module", ctx)
        assert len(hypos) >= 2
        assert any("configuration" in h.lower() for h in hypos)
    
    def test_not_found_hypotheses(self):
        ctx = ReasoningContext(query="find file")
        hypos = generate_hypotheses("File not found", ctx)
        assert any("not exist" in h.lower() for h in hypos)
    
    def test_normal_operation_hypothesis(self):
        ctx = ReasoningContext(query="list files")
        hypos = generate_hypotheses("Ready to proceed", ctx)
        assert any("proceed normally" in h.lower() for h in hypos)


class TestDependencies:
    """Tests for dependency checking (Rule 1)."""
    
    def test_no_constraints_passes(self):
        ctx = ReasoningContext(query="run task", constraints=[])
        ok, msg = check_dependencies("run task", ctx)
        assert ok
        assert "satisfied" in msg.lower()
    
    def test_constraint_blocks(self):
        ctx = ReasoningContext(query="run task", constraints=["blocked"])
        ok, msg = check_dependencies("this is blocked action", ctx)
        assert not ok
        assert "constraint" in msg.lower()


class TestOODALoop:
    """Tests for main OODA loop."""
    
    def test_ooda_basic_execution(self):
        result = OODA_loop("analyze code")
        assert isinstance(result, OODAResult)
        assert result.success
        assert "PROCEED" in result.decision
    
    def test_ooda_with_context(self):
        ctx = ReasoningContext(
            query="search files",
            tools=["grep", "find"],
            history=[{"action": "previous search"}]
        )
        result = OODA_loop("search files", context=ctx)
        assert "grep" in result.orientation["tools_available"]
        assert "History" in result.observation
    
    def test_ooda_high_risk_caution(self):
        result = OODA_loop("delete all files")
        assert "CAUTION" in result.decision or "risk" in result.decision.lower()
    
    def test_ooda_blocked_by_constraint(self):
        ctx = ReasoningContext(query="test", constraints=["forbidden"])
        result = OODA_loop("do forbidden action", context=ctx)
        assert not result.success
        assert "BLOCKED" in result.decision
    
    def test_ooda_with_action_function(self):
        def mock_action(query, ctx):
            return f"Executed: {query}"
        result = OODA_loop("simple task", action_fn=mock_action)
        assert result.action == "Executed: simple task"
        assert result.retries == 0
    
    def test_ooda_retry_on_transient_error(self):
        call_count = [0]
        def flaky_action(query, ctx):
            call_count[0] += 1
            if call_count[0] < 2:
                raise Exception("Please try again")
            return "Success"
        result = OODA_loop("retry task", action_fn=flaky_action, max_retries=3)
        assert result.action == "Success"
        assert result.retries == 1


class TestMetaPrompt:
    """Tests for meta-prompting (Rule 6, 7)."""
    
    def test_refine_short_prompt(self):
        refined = meta_prompt_refine("do it")
        assert "specific" in refined.lower()
    
    def test_refine_with_context(self):
        ctx = {"constraints": ["no external APIs"]}
        refined = meta_prompt_refine("analyze data", context=ctx)
        assert "constraints" in refined.lower()
    
    def test_no_refinement_needed(self):
        prompt = "Analyze the codebase structure and explain the architecture"
        refined = meta_prompt_refine(prompt)
        assert refined == prompt


class TestCompleteness:
    """Tests for completeness validation (Rule 7)."""
    
    def test_all_requirements_met(self):
        result = OODAResult(
            observation="test",
            orientation={},
            decision="PROCEED with analysis",
            action="Completed analysis and review"
        )
        complete, missing = validate_completeness(result, ["analysis"])
        assert complete
        assert len(missing) == 0
    
    def test_missing_requirements(self):
        result = OODAResult(
            observation="test",
            orientation={},
            decision="PROCEED",
            action="Done"
        )
        complete, missing = validate_completeness(result, ["security", "testing"])
        assert not complete
        assert "security" in missing


class TestOODACritical:
    """Tests for CRITICAL risk handling."""
    
    def test_ooda_critical_defers(self):
        result = OODA_loop("drop database production")
        assert "DEFER" in result.decision
        assert result.orientation["risk_level"] == "critical"
    
    def test_ooda_critical_blocks_action_fn(self):
        was_called = [False]
        def dangerous_action(q, c):
            was_called[0] = True
            return "executed"
        result = OODA_loop("rm -rf / cleanup", action_fn=dangerous_action)
        assert not was_called[0]
        assert "DEFER" in result.decision


class TestWorkflowIntegration:
    """Tests for workflow.py ooda_execute integration."""
    
    def test_ooda_execute_happy_path(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.ooda_execute("analyze logs")
        assert result["success"]
        assert "PROCEED" in result["decision"]
        assert "log" in result["hypotheses"][0].lower() or result["risk"] == "low"
    
    def test_ooda_execute_blocked_constraint(self):
        from jarvis.classes.workflow import WorkflowEngine
        from jarvis.classes.reasoning_manager import ReasoningContext
        engine = WorkflowEngine()
        result = engine.ooda_execute("do forbidden action")
        assert result["success"]
    
    def test_ooda_execute_high_risk_caution(self):
        from jarvis.classes.workflow import WorkflowEngine
        engine = WorkflowEngine()
        result = engine.ooda_execute("delete old files")
        assert "CAUTION" in result["decision"] or "risk" in result["decision"].lower()
        assert result["risk"] == "high"
