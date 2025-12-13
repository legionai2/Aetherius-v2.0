"""
Guardrails - Code quality and manifesto principle enforcement.
Flags violations for low confidence scoring.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class ViolationType(Enum):
    DOCUMENTATION = "documentation"
    SIMPLICITY = "simplicity"
    TESTING = "testing"
    SECURITY = "security"
    ARCHITECTURE = "architecture"
    STYLE = "style"


@dataclass
class Violation:
    """A detected code principle violation."""
    type: ViolationType
    message: str
    line: Optional[int] = None
    principle: Optional[int] = None
    severity: str = "warning"


@dataclass
class GuardrailResult:
    """Result from guardrail checks."""
    passed: bool
    confidence: float
    violations: List[Violation] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)


class Guardrails:
    """
    Enforce manifesto coding principles in generated/reviewed code.
    
    Principles checked:
    - Documentation: Docstrings, comments
    - Simplicity: Cyclomatic complexity, line length
    - Testing: Test coverage indicators
    - Security: No hardcoded secrets
    - Architecture: Module structure
    - Style: Naming conventions
    """
    
    MAX_LINE_LENGTH = 120
    MAX_FUNCTION_LINES = 50
    MAX_CYCLOMATIC_COMPLEXITY = 10
    MIN_DOCSTRING_LENGTH = 10
    
    def __init__(self, strict_mode: bool = False):
        self.strict_mode = strict_mode
        self.base_confidence = 1.0
    
    def check(self, code: str, language: str = "python") -> GuardrailResult:
        """
        Run all guardrail checks on code.
        
        Args:
            code: Source code to check
            language: Programming language
            
        Returns:
            GuardrailResult with pass/fail, confidence, and violations
        """
        violations = []
        suggestions = []
        
        violations.extend(self._check_documentation(code))
        violations.extend(self._check_simplicity(code))
        violations.extend(self._check_testing(code))
        violations.extend(self._check_security(code))
        violations.extend(self._check_style(code))
        
        suggestions = self._generate_suggestions(violations)
        
        confidence = self._calculate_confidence(violations)
        
        passed = confidence >= 0.5 if not self.strict_mode else confidence >= 0.8
        
        return GuardrailResult(
            passed=passed,
            confidence=confidence,
            violations=violations,
            suggestions=suggestions
        )
    
    def _check_documentation(self, code: str) -> List[Violation]:
        """Check for documentation principle violations (Principle 4)."""
        violations = []
        lines = code.split("\n")
        
        has_module_docstring = any(
            line.strip().startswith('"""') or line.strip().startswith("'''")
            for line in lines[:10]
        )
        if not has_module_docstring and len(lines) > 10:
            violations.append(Violation(
                type=ViolationType.DOCUMENTATION,
                message="Missing module docstring",
                principle=4,
                severity="warning"
            ))
        
        in_function = False
        function_start = 0
        for i, line in enumerate(lines):
            if line.strip().startswith("def "):
                in_function = True
                function_start = i
            elif in_function and i == function_start + 1:
                if not (line.strip().startswith('"""') or line.strip().startswith("'''")):
                    func_name = lines[function_start].split("def ")[1].split("(")[0]
                    if not func_name.startswith("_"):
                        violations.append(Violation(
                            type=ViolationType.DOCUMENTATION,
                            message=f"Function '{func_name}' missing docstring",
                            line=function_start + 1,
                            principle=4,
                            severity="info"
                        ))
                in_function = False
        
        return violations
    
    def _check_simplicity(self, code: str) -> List[Violation]:
        """Check for simplicity principle violations (Principle 7)."""
        violations = []
        lines = code.split("\n")
        
        for i, line in enumerate(lines, 1):
            if len(line) > self.MAX_LINE_LENGTH:
                violations.append(Violation(
                    type=ViolationType.SIMPLICITY,
                    message=f"Line exceeds {self.MAX_LINE_LENGTH} characters ({len(line)})",
                    line=i,
                    principle=7,
                    severity="warning"
                ))
        
        complexity_indicators = ["if ", "elif ", "for ", "while ", "except ", "and ", "or "]
        complexity = sum(code.count(indicator) for indicator in complexity_indicators)
        if complexity > self.MAX_CYCLOMATIC_COMPLEXITY:
            violations.append(Violation(
                type=ViolationType.SIMPLICITY,
                message=f"High cyclomatic complexity ({complexity})",
                principle=7,
                severity="warning"
            ))
        
        in_function = False
        function_start = 0
        indent_level = 0
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("def "):
                if in_function:
                    func_length = i - function_start
                    if func_length > self.MAX_FUNCTION_LINES:
                        violations.append(Violation(
                            type=ViolationType.SIMPLICITY,
                            message=f"Function too long ({func_length} lines)",
                            line=function_start + 1,
                            principle=7,
                            severity="warning"
                        ))
                in_function = True
                function_start = i
                indent_level = len(line) - len(line.lstrip())
        
        return violations
    
    def _check_testing(self, code: str) -> List[Violation]:
        """Check for testing principle violations (Principle 5)."""
        violations = []
        
        func_count = code.count("def ")
        test_count = code.count("def test_")
        
        if func_count > 5 and test_count == 0 and "test" not in code.lower()[:100]:
            violations.append(Violation(
                type=ViolationType.TESTING,
                message="No tests detected in production code",
                principle=5,
                severity="info"
            ))
        
        if "assert " not in code and test_count > 0:
            violations.append(Violation(
                type=ViolationType.TESTING,
                message="Test functions without assertions",
                principle=5,
                severity="warning"
            ))
        
        return violations
    
    def _check_security(self, code: str) -> List[Violation]:
        """Check for security violations."""
        violations = []
        
        secret_patterns = [
            ("API_KEY", "api_key"),
            ("SECRET", "secret"),
            ("PASSWORD", "password"),
            ("TOKEN", "token"),
            ("PRIVATE_KEY", "private_key")
        ]
        
        for pattern, desc in secret_patterns:
            if pattern in code or pattern.lower() in code:
                if "os.getenv" not in code and "os.environ" not in code:
                    if f'= "' in code or f"= '" in code:
                        violations.append(Violation(
                            type=ViolationType.SECURITY,
                            message=f"Potential hardcoded {desc} detected",
                            severity="error"
                        ))
        
        dangerous_patterns = [
            ("eval(", "Use of eval() is dangerous"),
            ("exec(", "Use of exec() is dangerous"),
            ("pickle.load", "Pickle deserialization can be unsafe"),
            ("subprocess.call", "Consider using subprocess.run with check=True"),
        ]
        
        for pattern, message in dangerous_patterns:
            if pattern in code:
                violations.append(Violation(
                    type=ViolationType.SECURITY,
                    message=message,
                    severity="warning"
                ))
        
        return violations
    
    def _check_style(self, code: str) -> List[Violation]:
        """Check for style violations (Principle 5: Craft)."""
        violations = []
        lines = code.split("\n")
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith("def "):
                func_name = stripped.split("def ")[1].split("(")[0]
                if not func_name.islower() and "_" not in func_name and not func_name.startswith("_"):
                    if func_name[0].isupper():
                        pass
                    elif any(c.isupper() for c in func_name):
                        violations.append(Violation(
                            type=ViolationType.STYLE,
                            message=f"Function '{func_name}' should use snake_case",
                            line=i,
                            principle=5,
                            severity="info"
                        ))
        
        empty_line_count = 0
        for i, line in enumerate(lines):
            if line.strip() == "":
                empty_line_count += 1
                if empty_line_count > 2:
                    violations.append(Violation(
                        type=ViolationType.STYLE,
                        message="Excessive blank lines",
                        line=i + 1,
                        principle=7,
                        severity="info"
                    ))
            else:
                empty_line_count = 0
        
        return violations
    
    def _generate_suggestions(self, violations: List[Violation]) -> List[str]:
        """Generate improvement suggestions based on violations."""
        suggestions = []
        
        doc_violations = [v for v in violations if v.type == ViolationType.DOCUMENTATION]
        if doc_violations:
            suggestions.append("Add docstrings to document your code's purpose and usage")
        
        simplicity_violations = [v for v in violations if v.type == ViolationType.SIMPLICITY]
        if simplicity_violations:
            suggestions.append("Consider breaking complex functions into smaller, focused units")
        
        security_violations = [v for v in violations if v.type == ViolationType.SECURITY]
        if security_violations:
            suggestions.append("Use environment variables for secrets: os.getenv('KEY')")
        
        testing_violations = [v for v in violations if v.type == ViolationType.TESTING]
        if testing_violations:
            suggestions.append("Add unit tests to validate your code's behavior")
        
        return suggestions
    
    def _calculate_confidence(self, violations: List[Violation]) -> float:
        """Calculate confidence score based on violations."""
        confidence = self.base_confidence
        
        severity_weights = {
            "error": 0.2,
            "warning": 0.1,
            "info": 0.05
        }
        
        for violation in violations:
            confidence -= severity_weights.get(violation.severity, 0.05)
        
        return max(0.0, min(1.0, confidence))
    
    def flag_low_confidence(self, result: GuardrailResult, threshold: float = 0.5) -> Dict[str, Any]:
        """
        Flag results with low confidence for review.
        
        Args:
            result: GuardrailResult to check
            threshold: Confidence threshold
            
        Returns:
            Dict with flag status and tactical advice
        """
        if result.confidence < threshold:
            return {
                "flagged": True,
                "confidence": result.confidence,
                "reason": "low_confidence",
                "tactical_advice": "recon",
                "violations_count": len(result.violations),
                "top_issues": [v.message for v in result.violations[:3]]
            }
        
        return {
            "flagged": False,
            "confidence": result.confidence,
            "reason": None,
            "tactical_advice": None
        }
