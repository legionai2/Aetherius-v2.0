"""
Comprehensive tests for jarvis/classes/reasoning_manager.py
Covers OODA loop, risk assessment, hypotheses generation, and meta-prompting.
Target: 30+ tests for 75% coverage.
"""
import os
import sys
import time
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jarvis.classes.reasoning_manager import (
    RiskLevel,
    ReasoningContext,
    OODAResult,
    assess_risk,
    generate_hypotheses,
    check_dependencies,
    OODA_loop,
    meta_prompt_refine,
    validate_completeness,
)


class TestRiskLevel:
    """Tests for RiskLevel enum."""
    
    def test_low_risk_value(self):
        assert RiskLevel.LOW.value == "low"
    
    def test_medium_risk_value(self):
        assert RiskLevel.MEDIUM.value == "medium"
    
    def test_high_risk_value(self):
        assert RiskLevel.HIGH.value == "high"
    
    def test_critical_risk_value(self):
        assert RiskLevel.CRITICAL.value == "critical"
    
    def test_enum_members(self):
        members = list(RiskLevel)
        assert len(members) == 4


class TestReasoningContext:
    """Tests for ReasoningContext dataclass."""
    
    def test_default_values(self):
        ctx = ReasoningContext(query="test")
        assert ctx.query == "test"
        assert ctx.tools == []
        assert ctx.constraints == []
        assert ctx.history == []
        assert ctx.hypotheses == []
        assert ctx.risk_level == RiskLevel.LOW
    
    def test_custom_values(self):
        ctx = ReasoningContext(
            query="test query",
            tools=["tool1", "tool2"],
            constraints=["no delete"],
            risk_level=RiskLevel.HIGH
        )
        assert len(ctx.tools) == 2
        assert "no delete" in ctx.constraints
        assert ctx.risk_level == RiskLevel.HIGH
    
    def test_history_list(self):
        ctx = ReasoningContext(
            query="test",
            history=[{"action": "search"}, {"action": "read"}]
        )
        assert len(ctx.history) == 2


class TestOODAResult:
    """Tests for OODAResult dataclass."""
    
    def test_default_success(self):
        result = OODAResult(
            observation="Test obs",
            orientation={"key": "value"},
            decision="PROCEED"
        )
        assert result.success is True
        assert result.retries == 0
        assert result.action is None
    
    def test_timestamp_auto_set(self):
        before = time.time()
        result = OODAResult(
            observation="Test",
            orientation={},
            decision="PROCEED"
        )
        after = time.time()
        assert before <= result.timestamp <= after
    
    def test_with_action(self):
        result = OODAResult(
            observation="Test",
            orientation={},
            decision="PROCEED",
            action="Executed task"
        )
        assert result.action == "Executed task"


class TestAssessRisk:
    """Tests for assess_risk function."""
    
    def test_low_risk_action(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("read file", ctx) == RiskLevel.LOW
    
    def test_medium_risk_modify(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("modify settings", ctx) == RiskLevel.MEDIUM
    
    def test_medium_risk_update(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("update configuration", ctx) == RiskLevel.MEDIUM
    
    def test_high_risk_delete(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("delete file", ctx) == RiskLevel.HIGH
    
    def test_high_risk_remove(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("remove user", ctx) == RiskLevel.HIGH
    
    def test_critical_drop_database(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("drop database users", ctx) == RiskLevel.CRITICAL
    
    def test_critical_rm_rf(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("run rm -rf /", ctx) == RiskLevel.CRITICAL
    
    def test_critical_format_disk(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("format disk C:", ctx) == RiskLevel.CRITICAL
    
    def test_case_insensitive(self):
        ctx = ReasoningContext(query="test")
        assert assess_risk("DELETE FILE", ctx) == RiskLevel.HIGH
        assert assess_risk("DROP DATABASE", ctx) == RiskLevel.CRITICAL


class TestGenerateHypotheses:
    """Tests for generate_hypotheses function."""
    
    def test_error_generates_hypotheses(self):
        ctx = ReasoningContext(query="test")
        hypotheses = generate_hypotheses("Error: connection failed", ctx)
        assert len(hypotheses) >= 3
        assert any("Configuration" in h for h in hypotheses)
    
    def test_not_found_generates_hypotheses(self):
        ctx = ReasoningContext(query="test")
        hypotheses = generate_hypotheses("File not found", ctx)
        assert any("exist" in h.lower() for h in hypotheses)
        assert any("typo" in h.lower() for h in hypotheses)
    
    def test_normal_operation(self):
        ctx = ReasoningContext(query="test")
        hypotheses = generate_hypotheses("Query processed successfully", ctx)
        assert len(hypotheses) >= 1
        assert any("proceed" in h.lower() for h in hypotheses)
    
    def test_combined_error_not_found(self):
        ctx = ReasoningContext(query="test")
        hypotheses = generate_hypotheses("Error: file not found", ctx)
        assert len(hypotheses) >= 4


class TestCheckDependencies:
    """Tests for check_dependencies function."""
    
    def test_no_constraints_passes(self):
        ctx = ReasoningContext(query="test", constraints=[])
        ok, msg = check_dependencies("read file", ctx)
        assert ok is True
        assert "satisfied" in msg.lower()
    
    def test_constraint_blocks_action(self):
        ctx = ReasoningContext(query="test", constraints=["delete"])
        ok, msg = check_dependencies("delete user data", ctx)
        assert ok is False
        assert "Blocked" in msg
    
    def test_non_matching_constraint_passes(self):
        ctx = ReasoningContext(query="test", constraints=["delete"])
        ok, msg = check_dependencies("read user data", ctx)
        assert ok is True
    
    def test_multiple_constraints(self):
        ctx = ReasoningContext(query="test", constraints=["delete", "drop", "remove"])
        ok, _ = check_dependencies("update settings", ctx)
        assert ok is True
        
        ok, msg = check_dependencies("remove item", ctx)
        assert ok is False


class TestOODALoop:
    """Tests for OODA_loop function."""
    
    def test_basic_execution(self):
        result = OODA_loop("What is the weather?")
        assert isinstance(result, OODAResult)
        assert result.observation != ""
        assert result.decision != ""
    
    def test_with_tools(self):
        result = OODA_loop("Search for data", tools=["search", "read", "write"])
        assert "search" in result.orientation["tools_available"]
    
    def test_with_context(self):
        ctx = ReasoningContext(
            query="test",
            history=[{"action": "previous"}]
        )
        result = OODA_loop("Current task", context=ctx)
        assert "History" in result.observation
    
    def test_constraint_blocks(self):
        ctx = ReasoningContext(
            query="test",
            constraints=["delete"]
        )
        result = OODA_loop("delete all files", context=ctx)
        assert result.decision == "BLOCKED"
        assert result.success is False
    
    def test_critical_risk_defers(self):
        result = OODA_loop("drop database users")
        assert "DEFER" in result.decision
        assert "Critical" in result.decision
    
    def test_high_risk_caution(self):
        result = OODA_loop("delete temporary files")
        assert "CAUTION" in result.decision
    
    def test_low_risk_proceeds(self):
        result = OODA_loop("read configuration file")
        assert "PROCEED" in result.decision
    
    def test_with_action_fn_success(self):
        def mock_action(query, ctx):
            return "Action executed"
        
        result = OODA_loop("read file", action_fn=mock_action)
        assert result.action == "Action executed"
        assert result.success is True
    
    def test_with_action_fn_failure(self):
        def failing_action(query, ctx):
            raise Exception("Failed")
        
        result = OODA_loop("read file", action_fn=failing_action, max_retries=1)
        assert "Error" in str(result.action)
        assert result.retries == 1
    
    def test_retry_on_transient_error(self):
        call_count = [0]
        
        def flaky_action(query, ctx):
            call_count[0] += 1
            if call_count[0] < 2:
                raise Exception("Please try again later")
            return "Success"
        
        result = OODA_loop("read file", action_fn=flaky_action, max_retries=3)
        assert result.action == "Success"
        assert result.retries == 1
    
    def test_action_fn_not_called_for_critical(self):
        def should_not_call(query, ctx):
            raise AssertionError("Should not be called")
        
        result = OODA_loop("drop database test", action_fn=should_not_call)
        assert "DEFER" in result.decision


class TestMetaPromptRefine:
    """Tests for meta_prompt_refine function."""
    
    def test_short_prompt_refined(self):
        result = meta_prompt_refine("Help")
        assert "[Meta-refinements:" in result
        assert "specific" in result.lower()
    
    def test_missing_action_verb(self):
        result = meta_prompt_refine("The data from yesterday")
        assert "action" in result.lower()
    
    def test_good_prompt_unchanged(self):
        prompt = "Analyze the sales data from Q4 and create a summary report"
        result = meta_prompt_refine(prompt)
        assert result == prompt
    
    def test_with_context_constraints(self):
        result = meta_prompt_refine(
            "Process data",
            context={"constraints": ["no PII"]}
        )
        assert "constraints" in result.lower()
    
    def test_with_context_preferences(self):
        result = meta_prompt_refine(
            "Generate report",
            context={"preferences": "JSON format"}
        )
        assert "preferences" in result.lower()
    
    def test_combined_refinements(self):
        result = meta_prompt_refine(
            "Data",
            context={"constraints": ["secure"], "preferences": "brief"}
        )
        assert "specific" in result.lower()
        assert "action" in result.lower()


class TestValidateCompleteness:
    """Tests for validate_completeness function."""
    
    def test_all_requirements_met(self):
        result = OODAResult(
            observation="Test",
            orientation={},
            decision="PROCEED with analysis",
            action="Completed analysis and summary"
        )
        is_complete, missing = validate_completeness(result, ["analysis", "summary"])
        assert is_complete is True
        assert missing == []
    
    def test_missing_requirements(self):
        result = OODAResult(
            observation="Test",
            orientation={},
            decision="PROCEED",
            action="Did partial work"
        )
        is_complete, missing = validate_completeness(result, ["analysis", "report"])
        assert is_complete is False
        assert "analysis" in missing or "report" in missing
    
    def test_requirements_in_decision(self):
        result = OODAResult(
            observation="Test",
            orientation={},
            decision="PROCEED - perform analysis",
            action=None
        )
        is_complete, missing = validate_completeness(result, ["analysis"])
        assert is_complete is True
    
    def test_empty_requirements(self):
        result = OODAResult(
            observation="Test",
            orientation={},
            decision="PROCEED",
            action=None
        )
        is_complete, missing = validate_completeness(result, [])
        assert is_complete is True
        assert missing == []
    
    def test_case_insensitive_matching(self):
        result = OODAResult(
            observation="Test",
            orientation={},
            decision="PROCEED",
            action="Completed ANALYSIS and REPORT"
        )
        is_complete, _ = validate_completeness(result, ["analysis", "report"])
        assert is_complete is True


class TestMultiStepReasoning:
    """Tests for multi-step reasoning chains."""
    
    def test_chained_ooda_loops(self):
        results = []
        for i, query in enumerate(["Gather data", "Analyze data", "Report results"]):
            result = OODA_loop(query)
            results.append(result)
        
        assert len(results) == 3
        assert all(r.success for r in results)
    
    def test_context_accumulation(self):
        ctx = ReasoningContext(query="initial", history=[])
        
        result1 = OODA_loop("Step 1", context=ctx)
        ctx.history.append({"step": 1, "result": result1.decision})
        
        result2 = OODA_loop("Step 2", context=ctx)
        assert "History: 1 items" in result2.observation
        
        ctx.history.append({"step": 2, "result": result2.decision})
        result3 = OODA_loop("Step 3", context=ctx)
        assert "History: 2 items" in result3.observation


class TestEdgeCases:
    """Edge case tests for reasoning manager."""
    
    def test_empty_query(self):
        result = OODA_loop("")
        assert result.observation != ""
    
    def test_very_long_query(self):
        long_query = "test " * 1000
        result = OODA_loop(long_query)
        assert isinstance(result, OODAResult)
    
    def test_unicode_query(self):
        result = OODA_loop("分析数据 日本語テスト 🤖")
        assert result.success is True
    
    def test_special_characters_in_action(self):
        ctx = ReasoningContext(query="test")
        risk = assess_risk("delete file with <script>alert('xss')</script>", ctx)
        assert risk == RiskLevel.HIGH
    
    def test_null_action_result(self):
        def returns_none(query, ctx):
            return None
        
        result = OODA_loop("test", action_fn=returns_none)
        assert result.action is None
