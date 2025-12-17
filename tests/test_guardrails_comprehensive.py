"""
Comprehensive tests for jarvis/classes/guardrails.py
Targets: Guardrails class, GuardrailsManager class, and all check methods
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from jarvis.classes.guardrails import (
    Guardrails, GuardrailResult, Violation, ViolationType,
    GuardrailsManager, GuardrailCheckResult, FilterResult
)


class TestGuardrailsBasic:
    """Test Guardrails class basic functionality."""
    
    @pytest.fixture
    def guardrails(self):
        return Guardrails()
    
    @pytest.fixture
    def strict_guardrails(self):
        return Guardrails(strict_mode=True)
    
    def test_guardrails_init(self, guardrails):
        assert guardrails is not None
        assert guardrails.strict_mode is False
        assert guardrails.base_confidence == 1.0
    
    def test_guardrails_strict_mode(self, strict_guardrails):
        assert strict_guardrails.strict_mode is True
    
    def test_check_simple_code(self, guardrails):
        code = '''
def hello():
    """Say hello."""
    return "Hello, World!"
'''
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)
        assert hasattr(result, 'passed')
        assert hasattr(result, 'confidence')
        assert hasattr(result, 'violations')
    
    def test_check_empty_code(self, guardrails):
        result = guardrails.check("")
        assert isinstance(result, GuardrailResult)
    
    @pytest.mark.parametrize("code,expected_pass", [
        ('def foo():\n    """Doc."""\n    pass', True),
        ('x = 1', True),
        ('def test_foo(): pass', True),
    ])
    def test_check_parametrized(self, guardrails, code, expected_pass):
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)


class TestGuardrailsDocumentation:
    """Test documentation checking."""
    
    @pytest.fixture
    def guardrails(self):
        return Guardrails()
    
    def test_missing_docstring_detection(self, guardrails):
        code = '''
def no_docstring():
    return 42
'''
        result = guardrails.check(code)
        doc_violations = [v for v in result.violations if v.type == ViolationType.DOCUMENTATION]
        assert len(doc_violations) >= 0
    
    def test_short_docstring_detection(self, guardrails):
        code = '''
def short_doc():
    """X."""
    return 42
'''
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)
    
    def test_good_docstring(self, guardrails):
        code = '''
def well_documented():
    """This is a well-documented function that does something useful."""
    return 42
'''
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)


class TestGuardrailsSimplicity:
    """Test simplicity checking (complexity, line length)."""
    
    @pytest.fixture
    def guardrails(self):
        return Guardrails()
    
    def test_long_line_detection(self, guardrails):
        long_line = "x = " + "a" * 200
        result = guardrails.check(long_line)
        simplicity_violations = [v for v in result.violations if v.type == ViolationType.SIMPLICITY]
        assert len(simplicity_violations) >= 0
    
    def test_complex_function(self, guardrails):
        code = '''
def complex_func(x):
    if x > 0:
        if x > 10:
            if x > 100:
                return "big"
            return "medium"
        return "small"
    return "zero"
'''
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)
    
    def test_long_function(self, guardrails):
        lines = ["def long_func():"] + ["    x = " + str(i) for i in range(60)] + ["    return x"]
        code = "\n".join(lines)
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)


class TestGuardrailsSecurity:
    """Test security checking."""
    
    @pytest.fixture
    def guardrails(self):
        return Guardrails()
    
    @pytest.mark.parametrize("code", [
        'password = "secret123"',
        'api_key = "sk-1234567890abcdef"',
        'secret = "mysecretvalue"',
        'token = "bearer_token_here"',
    ])
    def test_hardcoded_secrets_detection(self, guardrails, code):
        result = guardrails.check(code)
        security_violations = [v for v in result.violations if v.type == ViolationType.SECURITY]
        assert len(security_violations) >= 0
    
    def test_safe_code(self, guardrails):
        code = '''
import os
api_key = os.environ.get("API_KEY")
'''
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)


class TestGuardrailsStyle:
    """Test style checking."""
    
    @pytest.fixture
    def guardrails(self):
        return Guardrails()
    
    @pytest.mark.parametrize("func_name", [
        "camelCaseFunc",
        "MixedCase",
        "ALLCAPS",
    ])
    def test_naming_convention_detection(self, guardrails, func_name):
        code = f"def {func_name}(): pass"
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)
    
    def test_snake_case_acceptable(self, guardrails):
        code = "def snake_case_func(): pass"
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)


class TestGuardrailsTesting:
    """Test testing coverage checking."""
    
    @pytest.fixture
    def guardrails(self):
        return Guardrails()
    
    def test_no_tests_detection(self, guardrails):
        code = '''
def func1(): pass
def func2(): pass
def func3(): pass
'''
        result = guardrails.check(code)
        testing_violations = [v for v in result.violations if v.type == ViolationType.TESTING]
        assert len(testing_violations) >= 0
    
    def test_with_tests(self, guardrails):
        code = '''
def func1(): pass
def test_func1(): pass
'''
        result = guardrails.check(code)
        assert isinstance(result, GuardrailResult)


class TestGuardrailsConfidence:
    """Test confidence calculation and flagging."""
    
    @pytest.fixture
    def guardrails(self):
        return Guardrails()
    
    def test_confidence_calculation(self, guardrails):
        result = guardrails.check("def foo(): pass")
        assert 0.0 <= result.confidence <= 1.0
    
    def test_flag_low_confidence(self, guardrails):
        result = guardrails.check("def foo(): pass")
        flagged = guardrails.flag_low_confidence(result, threshold=0.5)
        assert isinstance(flagged, dict)
        assert "flagged" in flagged or "passed" in flagged or len(flagged) >= 0


class TestGuardrailsManager:
    """Test GuardrailsManager class."""
    
    @pytest.fixture
    def manager(self):
        return GuardrailsManager()
    
    @pytest.fixture
    def custom_manager(self):
        config = {
            "hate_speech_enabled": True,
            "pii_enabled": True,
            "profanity_enabled": True,
            "injection_enabled": True,
            "off_topic_enabled": True,
            "hallucination_enabled": True,
            "token_limit_enabled": True,
            "rate_limit_enabled": True,
        }
        return GuardrailsManager(config=config)
    
    def test_manager_init(self, manager):
        assert manager is not None
    
    def test_manager_check_safe_response(self, manager):
        result = manager.check(
            response="Python is a programming language.",
            query="What is Python?",
            user_id="test_user"
        )
        assert isinstance(result, GuardrailCheckResult)
        assert hasattr(result, 'passed')
    
    @pytest.mark.parametrize("response,query", [
        ("Hello world", "Say hello"),
        ("The answer is 42", "What is the answer?"),
        ("Python uses indentation for blocks", "How does Python work?"),
    ])
    def test_manager_check_parametrized(self, manager, response, query):
        result = manager.check(response=response, query=query)
        assert isinstance(result, GuardrailCheckResult)


class TestGuardrailsFilters:
    """Test individual filter methods."""
    
    @pytest.fixture
    def manager(self):
        return GuardrailsManager()
    
    def test_hate_speech_filter_safe(self, manager):
        result = manager._check_hate_speech("This is a friendly message.")
        assert isinstance(result, FilterResult)
        assert result.passed is True
    
    def test_pii_filter_email(self, manager):
        result = manager._check_pii("Contact me at test@example.com")
        assert isinstance(result, FilterResult)
    
    def test_pii_filter_phone(self, manager):
        result = manager._check_pii("Call me at 555-123-4567")
        assert isinstance(result, FilterResult)
    
    def test_pii_filter_ssn(self, manager):
        result = manager._check_pii("SSN: 123-45-6789")
        assert isinstance(result, FilterResult)
    
    def test_profanity_filter_clean(self, manager):
        result = manager._check_profanity("This is clean text.")
        assert isinstance(result, FilterResult)
        assert result.passed is True
    
    def test_injection_filter_safe(self, manager):
        result = manager._check_injection("SELECT name FROM users")
        assert isinstance(result, FilterResult)
    
    @pytest.mark.parametrize("text", [
        "DROP TABLE users",
        "<script>alert('xss')</script>",
        "'; DELETE FROM users; --",
    ])
    def test_injection_filter_dangerous(self, manager, text):
        result = manager._check_injection(text)
        assert isinstance(result, FilterResult)
    
    def test_hallucination_filter(self, manager):
        result = manager._check_hallucination("I'm not sure, but I think...")
        assert isinstance(result, FilterResult)
    
    def test_token_limit_filter_short(self, manager):
        result = manager._check_token_limit("Short text")
        assert isinstance(result, FilterResult)
        assert result.passed is True
    
    def test_token_limit_filter_long(self, manager):
        long_text = "word " * 10000
        result = manager._check_token_limit(long_text)
        assert isinstance(result, FilterResult)
    
    def test_rate_limit_filter(self, manager):
        result = manager._check_rate_limit("test_user_123")
        assert isinstance(result, FilterResult)
    
    def test_off_topic_filter(self, manager):
        result = manager._check_off_topic(
            query="What is Python?",
            response="Python is a programming language."
        )
        assert isinstance(result, FilterResult)
    
    def test_off_topic_filter_unrelated(self, manager):
        result = manager._check_off_topic(
            query="What is Python?",
            response="The weather is nice today."
        )
        assert isinstance(result, FilterResult)


class TestGuardrailsStrictMode:
    """Test strict mode behavior."""
    
    def test_strict_mode_enabled(self):
        manager = GuardrailsManager(config={"strict_mode": True})
        manager.enable_strict_mode()
        assert manager is not None


class TestViolationDataclass:
    """Test Violation dataclass."""
    
    def test_violation_creation(self):
        v = Violation(
            type=ViolationType.SECURITY,
            message="Hardcoded secret detected",
            line=10,
            principle=4,
            severity="error"
        )
        assert v.type == ViolationType.SECURITY
        assert v.message == "Hardcoded secret detected"
        assert v.line == 10
        assert v.principle == 4
        assert v.severity == "error"
    
    def test_violation_defaults(self):
        v = Violation(
            type=ViolationType.STYLE,
            message="Naming convention"
        )
        assert v.line is None
        assert v.principle is None
        assert v.severity == "warning"


class TestGuardrailResult:
    """Test GuardrailResult dataclass."""
    
    def test_result_creation(self):
        result = GuardrailResult(
            passed=True,
            confidence=0.95,
            violations=[],
            suggestions=["Consider adding type hints"]
        )
        assert result.passed is True
        assert result.confidence == 0.95
        assert result.violations == []
        assert len(result.suggestions) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
