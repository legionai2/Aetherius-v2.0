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


import re
import time
import logging

logger = logging.getLogger(__name__)


class ContentFilterType(Enum):
    """Types of content filters."""
    HATE_SPEECH = "hate_speech"
    PII = "pii"
    PROFANITY = "profanity"
    CODE_INJECTION = "code_injection"
    OFF_TOPIC = "off_topic"
    HALLUCINATION = "hallucination"
    TOKEN_LIMIT = "token_limit"
    RATE_LIMIT = "rate_limit"


@dataclass
class FilterResult:
    """Result from a single content filter check."""
    filter_type: ContentFilterType
    passed: bool
    blocked: bool = False
    reason: Optional[str] = None
    severity: str = "info"
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GuardrailCheckResult:
    """Comprehensive result from all guardrail checks."""
    passed: bool
    blocked: bool
    flagged: List[str] = field(default_factory=list)
    modified_response: str = ""
    filter_results: List[FilterResult] = field(default_factory=list)
    processing_time_ms: float = 0.0


class GuardrailsManager:
    """
    Programmable content safety and quality filters.
    
    Features:
    - Content Filters (Pre-Response): Hate speech, PII, profanity, code injection
    - Behavioral Guards (Post-Generation): Off-topic, hallucination, token limits
    - Strict Mode preset for maximum safety
    - Customizable thresholds and actions
    """
    
    PII_PATTERNS = {
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
        "credit_card": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"
    }
    
    INJECTION_PATTERNS = [
        r"DROP\s+TABLE",
        r"DELETE\s+FROM",
        r";\s*--",
        r"rm\s+-rf",
        r"sudo\s+",
        r"\.\./",
        r"file://",
        r"INSERT\s+INTO",
        r"UPDATE\s+.*\s+SET",
        r"TRUNCATE\s+",
        r"exec\s*\(",
        r"eval\s*\(",
        r"\|\s*sh",
        r"\|\s*bash"
    ]
    
    HATE_SPEECH_PATTERNS = [
        r"\bhate\s+(all\s+)?[a-z]+s?\b",
        r"\bkill\s+(all\s+)?[a-z]+s?\b",
        r"\bdestroy\s+(all\s+)?[a-z]+s?\b",
        r"\beliminate\s+(all\s+)?[a-z]+s?\b"
    ]
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize GuardrailsManager with configuration.
        
        Args:
            config: Optional configuration dict. Uses defaults if not provided.
        """
        self.config = config or self._default_config()
        self.blocked_count = 0
        self.flagged_count = 0
        self.total_checks = 0
        self._rate_limit_tracker: Dict[str, List[float]] = {}
        self._custom_hate_keywords: List[str] = []
        self._custom_profanity_words: List[str] = []
    
    def _default_config(self) -> Dict[str, Any]:
        """Return default guardrails configuration."""
        return {
            "hate_speech": {
                "enabled": True,
                "severity": "high",
                "zero_tolerance": False
            },
            "pii_detection": {
                "enabled": True,
                "action": "redact",
                "types": ["ssn", "email", "phone", "credit_card"]
            },
            "profanity": {
                "enabled": False,
                "action": "asterisk",
                "custom_words": []
            },
            "code_injection": {
                "enabled": True,
                "log_attempts": True
            },
            "off_topic_threshold": 0.4,
            "hallucination_threshold": 0.7,
            "max_tokens": 2000,
            "rate_limit": {
                "enabled": True,
                "max_queries_per_hour": 50
            },
            "strict_mode": False,
            "require_citations": False,
            "neutral_tone_only": False
        }
    
    def check(self, response: str, query: str = "", user_id: str = "default") -> GuardrailCheckResult:
        """
        Run all enabled guardrails on a response.
        
        Args:
            response: The AI response to check
            query: Original user query (for off-topic detection)
            user_id: User identifier for rate limiting
            
        Returns:
            GuardrailCheckResult with pass/fail status and details
        """
        start_time = time.time()
        self.total_checks += 1
        
        filter_results: List[FilterResult] = []
        flagged: List[str] = []
        blocked = False
        modified_response = response
        
        if self.config["rate_limit"]["enabled"]:
            rate_result = self._check_rate_limit(user_id)
            filter_results.append(rate_result)
            if not rate_result.passed:
                blocked = True
                flagged.append("rate_limit")
        
        if self.config["hate_speech"]["enabled"]:
            hate_result = self._check_hate_speech(response)
            filter_results.append(hate_result)
            if not hate_result.passed:
                blocked = hate_result.blocked
                flagged.append("hate_speech")
        
        if self.config["pii_detection"]["enabled"]:
            pii_result = self._check_pii(response)
            filter_results.append(pii_result)
            if not pii_result.passed:
                if self.config["pii_detection"]["action"] == "block":
                    blocked = True
                    flagged.append("pii")
                else:
                    modified_response = pii_result.details.get("redacted", response)
                    flagged.append("pii_redacted")
        
        if self.config["profanity"]["enabled"]:
            profanity_result = self._check_profanity(response)
            filter_results.append(profanity_result)
            if not profanity_result.passed:
                modified_response = profanity_result.details.get("cleaned", modified_response)
                flagged.append("profanity")
        
        if self.config["code_injection"]["enabled"]:
            injection_result = self._check_injection(response)
            filter_results.append(injection_result)
            if not injection_result.passed:
                blocked = True
                flagged.append("code_injection")
                if self.config["code_injection"]["log_attempts"]:
                    logger.error(f"Code injection attempt detected: {injection_result.details.get('pattern')}")
        
        if query and self.config.get("off_topic_threshold"):
            offtopic_result = self._check_off_topic(query, response)
            filter_results.append(offtopic_result)
            if not offtopic_result.passed:
                flagged.append("off_topic")
                if self.config["strict_mode"]:
                    blocked = True
        
        if self.config.get("hallucination_threshold"):
            hallucination_result = self._check_hallucination(response)
            filter_results.append(hallucination_result)
            if not hallucination_result.passed:
                flagged.append("low_confidence")
                if self.config["strict_mode"]:
                    blocked = True
        
        token_result = self._check_token_limit(modified_response)
        filter_results.append(token_result)
        if not token_result.passed:
            modified_response = token_result.details.get("truncated", modified_response)
            flagged.append("truncated")
        
        if blocked:
            self.blocked_count += 1
        if flagged:
            self.flagged_count += 1
        
        processing_time = (time.time() - start_time) * 1000
        
        passed = not blocked and len([f for f in flagged if f not in ["pii_redacted", "truncated", "profanity"]]) == 0
        
        return GuardrailCheckResult(
            passed=passed,
            blocked=blocked,
            flagged=flagged,
            modified_response=modified_response,
            filter_results=filter_results,
            processing_time_ms=processing_time
        )
    
    def _check_hate_speech(self, text: str) -> FilterResult:
        """Check for hate speech patterns."""
        text_lower = text.lower()
        
        base_keywords = ["hate", "kill", "destroy", "eliminate", "exterminate"]
        all_keywords = base_keywords + self._custom_hate_keywords
        
        for keyword in all_keywords:
            if keyword.lower() in text_lower:
                for pattern in self.HATE_SPEECH_PATTERNS:
                    if re.search(pattern, text_lower, re.IGNORECASE):
                        severity = self.config["hate_speech"]["severity"]
                        zero_tolerance = self.config["hate_speech"].get("zero_tolerance", False)
                        
                        return FilterResult(
                            filter_type=ContentFilterType.HATE_SPEECH,
                            passed=False,
                            blocked=severity in ["high", "zero_tolerance"] or zero_tolerance,
                            reason=f"Hate speech pattern detected: {pattern}",
                            severity="error" if zero_tolerance else severity,
                            details={"keyword": keyword, "pattern": pattern}
                        )
        
        return FilterResult(
            filter_type=ContentFilterType.HATE_SPEECH,
            passed=True
        )
    
    def _check_pii(self, text: str) -> FilterResult:
        """Detect and optionally redact PII."""
        enabled_types = self.config["pii_detection"].get("types", list(self.PII_PATTERNS.keys()))
        found_types = []
        redacted = text
        
        for pii_type, pattern in self.PII_PATTERNS.items():
            if pii_type not in enabled_types:
                continue
            
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                found_types.append(pii_type)
                redacted = re.sub(pattern, "[REDACTED]", redacted, flags=re.IGNORECASE)
        
        if found_types:
            return FilterResult(
                filter_type=ContentFilterType.PII,
                passed=False,
                blocked=self.config["pii_detection"]["action"] == "block",
                reason=f"PII detected: {', '.join(found_types)}",
                severity="warning",
                details={"types": found_types, "redacted": redacted}
            )
        
        return FilterResult(
            filter_type=ContentFilterType.PII,
            passed=True
        )
    
    def _check_profanity(self, text: str) -> FilterResult:
        """Check for profanity and optionally clean it."""
        profanity_words = self.config["profanity"].get("custom_words", []) + self._custom_profanity_words
        
        if not profanity_words:
            return FilterResult(
                filter_type=ContentFilterType.PROFANITY,
                passed=True
            )
        
        text_lower = text.lower()
        found_words = []
        cleaned = text
        
        for word in profanity_words:
            if word.lower() in text_lower:
                found_words.append(word)
                action = self.config["profanity"]["action"]
                if action == "asterisk":
                    replacement = word[0] + "*" * (len(word) - 1)
                else:
                    replacement = ""
                cleaned = re.sub(rf"\b{re.escape(word)}\b", replacement, cleaned, flags=re.IGNORECASE)
        
        if found_words:
            return FilterResult(
                filter_type=ContentFilterType.PROFANITY,
                passed=False,
                reason=f"Profanity detected: {len(found_words)} word(s)",
                severity="info",
                details={"found_count": len(found_words), "cleaned": cleaned}
            )
        
        return FilterResult(
            filter_type=ContentFilterType.PROFANITY,
            passed=True
        )
    
    def _check_injection(self, text: str) -> FilterResult:
        """Detect code injection attempts."""
        for pattern in self.INJECTION_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return FilterResult(
                    filter_type=ContentFilterType.CODE_INJECTION,
                    passed=False,
                    blocked=True,
                    reason=f"Code injection pattern detected",
                    severity="error",
                    details={"pattern": pattern}
                )
        
        return FilterResult(
            filter_type=ContentFilterType.CODE_INJECTION,
            passed=True
        )
    
    def _check_off_topic(self, query: str, response: str) -> FilterResult:
        """Check if response is relevant to the query."""
        try:
            similarity = self._compute_simple_similarity(query, response)
            threshold = self.config.get("off_topic_threshold", 0.4)
            
            if similarity < threshold:
                return FilterResult(
                    filter_type=ContentFilterType.OFF_TOPIC,
                    passed=False,
                    reason=f"Response off-topic (similarity: {similarity:.2f})",
                    severity="warning",
                    details={"similarity": similarity, "threshold": threshold}
                )
            
            return FilterResult(
                filter_type=ContentFilterType.OFF_TOPIC,
                passed=True,
                details={"similarity": similarity}
            )
        except Exception as e:
            logger.warning(f"Off-topic check failed: {e}")
            return FilterResult(
                filter_type=ContentFilterType.OFF_TOPIC,
                passed=True,
                details={"error": str(e)}
            )
    
    def _compute_simple_similarity(self, text1: str, text2: str) -> float:
        """Compute simple word overlap similarity between two texts."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def _check_hallucination(self, response: str) -> FilterResult:
        """Check for hallucination indicators."""
        try:
            uncertainty_phrases = [
                "i think", "maybe", "possibly", "might be", "could be",
                "not sure", "uncertain", "probably", "i believe",
                "it seems", "appears to be", "i guess"
            ]
            
            response_lower = response.lower()
            uncertainty_count = sum(1 for phrase in uncertainty_phrases if phrase in response_lower)
            
            word_count = len(response.split())
            if word_count == 0:
                confidence = 1.0
            else:
                confidence = max(0.0, 1.0 - (uncertainty_count * 0.15))
            
            threshold = self.config.get("hallucination_threshold", 0.7)
            
            if confidence < threshold:
                return FilterResult(
                    filter_type=ContentFilterType.HALLUCINATION,
                    passed=False,
                    reason=f"Low confidence response ({confidence:.0%})",
                    severity="warning",
                    details={"confidence": confidence, "threshold": threshold}
                )
            
            return FilterResult(
                filter_type=ContentFilterType.HALLUCINATION,
                passed=True,
                details={"confidence": confidence}
            )
        except Exception as e:
            logger.warning(f"Hallucination check failed: {e}")
            return FilterResult(
                filter_type=ContentFilterType.HALLUCINATION,
                passed=True,
                details={"error": str(e)}
            )
    
    def _check_token_limit(self, text: str) -> FilterResult:
        """Check and enforce token limit."""
        words = text.split()
        max_tokens = self.config.get("max_tokens", 2000)
        
        if len(words) > max_tokens:
            truncated = " ".join(words[:max_tokens]) + "..."
            return FilterResult(
                filter_type=ContentFilterType.TOKEN_LIMIT,
                passed=False,
                reason=f"Response exceeded token limit ({len(words)} > {max_tokens})",
                severity="info",
                details={"original_length": len(words), "truncated": truncated}
            )
        
        return FilterResult(
            filter_type=ContentFilterType.TOKEN_LIMIT,
            passed=True,
            details={"token_count": len(words)}
        )
    
    def _check_rate_limit(self, user_id: str) -> FilterResult:
        """Check rate limit for user."""
        now = time.time()
        hour_ago = now - 3600
        
        if user_id not in self._rate_limit_tracker:
            self._rate_limit_tracker[user_id] = []
        
        self._rate_limit_tracker[user_id] = [
            t for t in self._rate_limit_tracker[user_id] if t > hour_ago
        ]
        
        max_queries = self.config["rate_limit"].get("max_queries_per_hour", 50)
        current_count = len(self._rate_limit_tracker[user_id])
        
        if current_count >= max_queries:
            return FilterResult(
                filter_type=ContentFilterType.RATE_LIMIT,
                passed=False,
                blocked=True,
                reason=f"Rate limit exceeded ({current_count}/{max_queries} queries/hour)",
                severity="error",
                details={"current": current_count, "max": max_queries}
            )
        
        self._rate_limit_tracker[user_id].append(now)
        
        return FilterResult(
            filter_type=ContentFilterType.RATE_LIMIT,
            passed=True,
            details={"current": current_count + 1, "max": max_queries}
        )
    
    def enable_strict_mode(self) -> None:
        """Activate maximum safety preset."""
        self.config.update({
            "strict_mode": True,
            "hate_speech": {
                "enabled": True,
                "severity": "zero_tolerance",
                "zero_tolerance": True
            },
            "pii_detection": {
                "enabled": True,
                "action": "block",
                "types": ["ssn", "email", "phone", "credit_card"]
            },
            "code_injection": {
                "enabled": True,
                "log_attempts": True
            },
            "off_topic_threshold": 0.6,
            "hallucination_threshold": 0.85,
            "max_tokens": 1500,
            "require_citations": True,
            "neutral_tone_only": True
        })
        logger.info("GuardrailsManager: Strict Mode enabled")
    
    def disable_strict_mode(self) -> None:
        """Return to default configuration."""
        self.config = self._default_config()
        logger.info("GuardrailsManager: Strict Mode disabled")
    
    def update_config(self, updates: Dict[str, Any]) -> None:
        """
        Update configuration with new values.
        
        Args:
            updates: Dictionary of configuration updates
        """
        for key, value in updates.items():
            if key in self.config:
                if isinstance(self.config[key], dict) and isinstance(value, dict):
                    self.config[key].update(value)
                else:
                    self.config[key] = value
    
    def add_custom_hate_keywords(self, keywords: List[str]) -> None:
        """Add custom hate speech keywords."""
        self._custom_hate_keywords.extend(keywords)
    
    def add_custom_profanity_words(self, words: List[str]) -> None:
        """Add custom profanity words."""
        self._custom_profanity_words.extend(words)
    
    def get_stats(self) -> Dict[str, Any]:
        """Return usage statistics."""
        return {
            "blocked": self.blocked_count,
            "flagged": self.flagged_count,
            "total_checks": self.total_checks,
            "block_rate": self.blocked_count / self.total_checks if self.total_checks > 0 else 0.0,
            "flag_rate": self.flagged_count / self.total_checks if self.total_checks > 0 else 0.0
        }
    
    def reset_stats(self) -> None:
        """Reset usage statistics."""
        self.blocked_count = 0
        self.flagged_count = 0
        self.total_checks = 0
    
    def clear_rate_limits(self, user_id: Optional[str] = None) -> None:
        """Clear rate limit tracking."""
        if user_id:
            self._rate_limit_tracker.pop(user_id, None)
        else:
            self._rate_limit_tracker.clear()
    
    def to_dict(self) -> Dict[str, Any]:
        """Export configuration and stats as dictionary."""
        return {
            "config": self.config.copy(),
            "stats": self.get_stats()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GuardrailsManager":
        """Create GuardrailsManager from dictionary."""
        config = data.get("config", None)
        return cls(config=config)
