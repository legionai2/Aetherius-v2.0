"""Comprehensive tests for reasoning_manager.py - Target 90%+ coverage."""
import pytest
from unittest.mock import MagicMock


class TestRiskLevel:
    """Test RiskLevel enum."""
    
    def test_risk_levels(self):
        from jarvis.classes.reasoning_manager import RiskLevel
        assert RiskLevel.LOW.value == "low"
        assert RiskLevel.MEDIUM.value == "medium"
        assert RiskLevel.HIGH.value == "high"
        assert RiskLevel.CRITICAL.value == "critical"


class TestReasoningContext:
    """Test ReasoningContext dataclass."""
    
    def test_context_minimal(self):
        from jarvis.classes.reasoning_manager import ReasoningContext
        ctx = ReasoningContext(query="test query")
        assert ctx.query == "test query"
        assert ctx.tools == []
        assert ctx.constraints == []
        assert ctx.history == []
        assert ctx.hypotheses == []
    
    def test_context_with_fields(self):
        from jarvis.classes.reasoning_manager import ReasoningContext, RiskLevel
        ctx = ReasoningContext(
            query="complex query",
            tools=["search", "analyze"],
            constraints=["no delete", "be careful"],
            history=[{"cmd": "test"}],
            hypotheses=["hypothesis1"],
            risk_level=RiskLevel.HIGH
        )
        assert len(ctx.tools) == 2
        assert len(ctx.constraints) == 2
        assert ctx.risk_level == RiskLevel.HIGH


class TestOODAResult:
    """Test OODAResult dataclass."""
    
    def test_result_minimal(self):
        from jarvis.classes.reasoning_manager import OODAResult
        result = OODAResult(
            observation="test obs",
            orientation={"key": "value"},
            decision="proceed"
        )
        assert result.observation == "test obs"
        assert result.decision == "proceed"
        assert result.action is None
        assert result.success == True
        assert result.retries == 0
    
    def test_result_with_all_fields(self):
        from jarvis.classes.reasoning_manager import OODAResult
        result = OODAResult(
            observation="obs",
            orientation={"risk": "high"},
            decision="defer",
            action="completed action",
            success=False,
            retries=2
        )
        assert result.action == "completed action"
        assert result.success == False
        assert result.retries == 2


class TestAssessRisk:
    """Test risk assessment function."""
    
    def test_critical_risk_drop_database(self):
        from jarvis.classes.reasoning_manager import assess_risk, ReasoningContext, RiskLevel
        ctx = ReasoningContext(query="test")
        risk = assess_risk("drop database users", ctx)
        assert risk == RiskLevel.CRITICAL
    
    def test_critical_risk_rm_rf(self):
        from jarvis.classes.reasoning_manager import assess_risk, ReasoningContext, RiskLevel
        ctx = ReasoningContext(query="test")
        risk = assess_risk("rm -rf /home", ctx)
        assert risk == RiskLevel.CRITICAL
    
    def test_critical_risk_format_disk(self):
        from jarvis.classes.reasoning_manager import assess_risk, ReasoningContext, RiskLevel
        ctx = ReasoningContext(query="test")
        risk = assess_risk("format disk c:", ctx)
        assert risk == RiskLevel.CRITICAL
    
    def test_high_risk_delete(self):
        from jarvis.classes.reasoning_manager import assess_risk, ReasoningContext, RiskLevel
        ctx = ReasoningContext(query="test")
        risk = assess_risk("delete all files", ctx)
        assert risk == RiskLevel.HIGH
    
    def test_high_risk_wipe(self):
        from jarvis.classes.reasoning_manager import assess_risk, ReasoningContext, RiskLevel
        ctx = ReasoningContext(query="test")
        risk = assess_risk("wipe the data", ctx)
        assert risk == RiskLevel.HIGH
    
    def test_medium_risk_modify(self):
        from jarvis.classes.reasoning_manager import assess_risk, ReasoningContext, RiskLevel
        ctx = ReasoningContext(query="test")
        risk = assess_risk("modify the settings", ctx)
        assert risk == RiskLevel.MEDIUM
    
    def test_medium_risk_update(self):
        from jarvis.classes.reasoning_manager import assess_risk, ReasoningContext, RiskLevel
        ctx = ReasoningContext(query="test")
        risk = assess_risk("update configuration", ctx)
        assert risk == RiskLevel.MEDIUM
    
    def test_low_risk_query(self):
        from jarvis.classes.reasoning_manager import assess_risk, ReasoningContext, RiskLevel
        ctx = ReasoningContext(query="test")
        risk = assess_risk("search for files", ctx)
        assert risk == RiskLevel.LOW


class TestGenerateHypotheses:
    """Test hypothesis generation."""
    
    def test_hypotheses_for_error(self):
        from jarvis.classes.reasoning_manager import generate_hypotheses, ReasoningContext
        ctx = ReasoningContext(query="test")
        hyps = generate_hypotheses("error occurred in module", ctx)
        assert len(hyps) >= 2
        assert any("configuration" in h.lower() for h in hyps)
    
    def test_hypotheses_for_not_found(self):
        from jarvis.classes.reasoning_manager import generate_hypotheses, ReasoningContext
        ctx = ReasoningContext(query="test")
        hyps = generate_hypotheses("file not found", ctx)
        assert len(hyps) >= 1
        assert any("path" in h.lower() or "exist" in h.lower() for h in hyps)
    
    def test_hypotheses_normal_operation(self):
        from jarvis.classes.reasoning_manager import generate_hypotheses, ReasoningContext
        ctx = ReasoningContext(query="test")
        hyps = generate_hypotheses("query successful", ctx)
        assert len(hyps) >= 1
        assert any("standard" in h.lower() or "normal" in h.lower() for h in hyps)


class TestCheckDependencies:
    """Test dependency checking."""
    
    def test_dependencies_satisfied(self):
        from jarvis.classes.reasoning_manager import check_dependencies, ReasoningContext
        ctx = ReasoningContext(query="test", constraints=[])
        ok, msg = check_dependencies("safe action", ctx)
        assert ok == True
        assert "satisfied" in msg.lower()
    
    def test_dependencies_blocked(self):
        from jarvis.classes.reasoning_manager import check_dependencies, ReasoningContext
        ctx = ReasoningContext(query="test", constraints=["delete"])
        ok, msg = check_dependencies("delete files", ctx)
        assert ok == False
        assert "blocked" in msg.lower()
    
    def test_dependencies_case_insensitive(self):
        from jarvis.classes.reasoning_manager import check_dependencies, ReasoningContext
        ctx = ReasoningContext(query="test", constraints=["DROP"])
        ok, msg = check_dependencies("drop table", ctx)
        assert ok == False


class TestOODALoop:
    """Test OODA loop execution."""
    
    def test_ooda_basic_query(self):
        from jarvis.classes.reasoning_manager import OODA_loop
        result = OODA_loop("search for documents")
        assert result.observation is not None
        assert "Query received" in result.observation
        assert "PROCEED" in result.decision
        assert result.success == True
    
    def test_ooda_with_history(self):
        from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext
        ctx = ReasoningContext(
            query="test",
            history=[{"cmd": "prev"}, {"cmd": "prev2"}]
        )
        result = OODA_loop("new query", context=ctx)
        assert "History" in result.observation
    
    def test_ooda_with_tools(self):
        from jarvis.classes.reasoning_manager import OODA_loop
        result = OODA_loop("query", tools=["search", "analyze"])
        assert "search" in result.orientation["tools_available"]
    
    def test_ooda_critical_risk_defers(self):
        from jarvis.classes.reasoning_manager import OODA_loop
        result = OODA_loop("drop database production")
        assert "DEFER" in result.decision
        assert "Critical" in result.decision
    
    def test_ooda_high_risk_caution(self):
        from jarvis.classes.reasoning_manager import OODA_loop
        result = OODA_loop("delete temporary files")
        assert "CAUTION" in result.decision
    
    def test_ooda_blocked_by_constraint(self):
        from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext
        ctx = ReasoningContext(
            query="test",
            constraints=["sensitive"]
        )
        result = OODA_loop("access sensitive data", context=ctx)
        assert result.success == False
        assert "BLOCKED" in result.decision
    
    def test_ooda_with_action_fn(self):
        from jarvis.classes.reasoning_manager import OODA_loop
        action_executed = []
        
        def my_action(query, ctx):
            action_executed.append(query)
            return "action completed"
        
        result = OODA_loop("search query", action_fn=my_action)
        assert len(action_executed) == 1
        assert result.action == "action completed"
    
    def test_ooda_action_fn_retry(self):
        from jarvis.classes.reasoning_manager import OODA_loop
        attempts = []
        
        def failing_action(query, ctx):
            attempts.append(1)
            if len(attempts) < 2:
                raise Exception("try again later")
            return "success"
        
        result = OODA_loop("query", action_fn=failing_action, max_retries=3)
        assert len(attempts) == 2
        assert result.retries == 1
    
    def test_ooda_action_fn_exhausts_retries(self):
        from jarvis.classes.reasoning_manager import OODA_loop
        
        def always_fails(query, ctx):
            raise Exception("permanent failure")
        
        result = OODA_loop("query", action_fn=always_fails, max_retries=2)
        assert result.retries == 1
        assert "Error" in result.action


class TestMetaPromptRefine:
    """Test meta-prompt refinement."""
    
    def test_refine_short_prompt(self):
        from jarvis.classes.reasoning_manager import meta_prompt_refine
        refined = meta_prompt_refine("test")
        assert "specific" in refined.lower()
    
    def test_refine_no_action_verb(self):
        from jarvis.classes.reasoning_manager import meta_prompt_refine
        refined = meta_prompt_refine("the document about Python")
        assert "action" in refined.lower()
    
    def test_refine_with_action_verb(self):
        from jarvis.classes.reasoning_manager import meta_prompt_refine
        refined = meta_prompt_refine("analyze this codebase for security issues")
        assert "Meta-refinements" not in refined or "action" not in refined
    
    def test_refine_with_context_constraints(self):
        from jarvis.classes.reasoning_manager import meta_prompt_refine
        context = {"constraints": ["no network access"]}
        refined = meta_prompt_refine("analyze something here", context=context)
        assert "constraints" in refined.lower()
    
    def test_refine_with_context_preferences(self):
        from jarvis.classes.reasoning_manager import meta_prompt_refine
        context = {"preferences": ["verbose output"]}
        refined = meta_prompt_refine("analyze something here", context=context)
        assert "preferences" in refined.lower()
    
    def test_refine_good_prompt_unchanged(self):
        from jarvis.classes.reasoning_manager import meta_prompt_refine
        good_prompt = "analyze this detailed codebase structure and explain the architecture"
        refined = meta_prompt_refine(good_prompt)
        assert refined == good_prompt or "Meta-refinements" not in refined


class TestValidateCompleteness:
    """Test completeness validation."""
    
    def test_all_requirements_met(self):
        from jarvis.classes.reasoning_manager import validate_completeness, OODAResult
        result = OODAResult(
            observation="test",
            orientation={},
            decision="PROCEED with search and filter",
            action="completed search and filter task"
        )
        complete, missing = validate_completeness(result, ["search", "filter"])
        assert complete == True
        assert len(missing) == 0
    
    def test_missing_requirements(self):
        from jarvis.classes.reasoning_manager import validate_completeness, OODAResult
        result = OODAResult(
            observation="test",
            orientation={},
            decision="PROCEED",
            action="only did search"
        )
        complete, missing = validate_completeness(result, ["search", "summarize"])
        assert complete == False
        assert "summarize" in missing
    
    def test_requirements_in_decision(self):
        from jarvis.classes.reasoning_manager import validate_completeness, OODAResult
        result = OODAResult(
            observation="test",
            orientation={},
            decision="PROCEED - search completed",
            action=None
        )
        complete, missing = validate_completeness(result, ["search"])
        assert complete == True
