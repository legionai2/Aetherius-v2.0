"""
IDE Chain - Code generation workflow with OODA integration.
Extends WorkflowEngine for AI IDE features.

Chain: prompt -> generate -> debug -> explain -> output
"""

import os
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum

from .dyad_bridge import DyadBridge, DyadResult


class ChainStage(Enum):
    PROMPT = "prompt"
    GENERATE = "generate"
    DEBUG = "debug"
    EXPLAIN = "explain"
    OUTPUT = "output"


@dataclass
class CodeGenResult:
    """Result from IDE chain code generation."""
    success: bool
    code: str = ""
    language: str = "python"
    files: Dict[str, str] = field(default_factory=dict)
    explanation: str = ""
    debug_info: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0
    violations: List[str] = field(default_factory=list)
    stage: ChainStage = ChainStage.OUTPUT


MANIFESTO_PRINCIPLES = """
Coding Principles (prepended to all code generation prompts):
1. Think - We're here to make a dent in the universe.
2. Question Assumptions - Why does it have to work that way?
3. Observe the Soul - Understand the patterns and philosophy.
4. Plan Like Da Vinci - Sketch architecture before implementation.
5. Craft, Don't Code - Every function name should sing.
6. Iterate Relentlessly - The first version is never good enough.
7. Simplify Ruthlessly - Nothing left to take away.
8. Your Tools Are Your Instruments - Use them like a virtuoso.
9. Reality Distortion Field - Think harder when it seems impossible.
10. What We Are Building Today - Show why this is the only solution.

Apply these principles. Write clean, documented, tested code.
"""


class IDEChain:
    """
    Code generation chain with OODA reasoning integration.
    Uses Dyad bridge for AI-powered code generation.
    """
    
    def __init__(self, dyad_bridge: Optional[DyadBridge] = None):
        self.dyad = dyad_bridge or DyadBridge()
        self.meta_prompt = MANIFESTO_PRINCIPLES
        self.enable_debug = True
        self.enable_explain = True
        self.confidence_threshold = 0.7
    
    def generate(self, prompt: str, context: Optional[Dict] = None) -> CodeGenResult:
        """
        Execute full IDE chain: prompt -> generate -> debug -> explain.
        
        Args:
            prompt: Natural language code request
            context: Optional context (project info, existing code)
            
        Returns:
            CodeGenResult with generated code and metadata
        """
        enhanced_prompt = self._apply_meta_prompt(prompt)
        
        gen_result = self.dyad.generate(enhanced_prompt, context)
        
        if not gen_result.success:
            return CodeGenResult(
                success=False,
                confidence=0.0,
                debug_info={"errors": gen_result.errors},
                stage=ChainStage.GENERATE
            )
        
        violations = self._check_principle_violations(gen_result.code)
        confidence = self._calculate_confidence(gen_result, violations)
        
        debug_info = {}
        if self.enable_debug:
            debug_result = self.dyad.debug(gen_result.code)
            debug_info = debug_result.debug_info
        
        explanation = ""
        if self.enable_explain:
            explanation = self.dyad.explain(gen_result.code)
        
        return CodeGenResult(
            success=True,
            code=gen_result.code,
            language=gen_result.language,
            files=gen_result.files,
            explanation=explanation or gen_result.explanation,
            debug_info=debug_info,
            confidence=confidence,
            violations=violations,
            stage=ChainStage.OUTPUT
        )
    
    def _apply_meta_prompt(self, prompt: str) -> str:
        """Prepend manifesto principles to prompt."""
        return f"{self.meta_prompt}\n\nTask: {prompt}"
    
    def _check_principle_violations(self, code: str) -> List[str]:
        """
        Check code for manifesto principle violations.
        Returns list of violation descriptions.
        """
        violations = []
        lines = code.split("\n")
        
        has_docstring = any(
            line.strip().startswith('"""') or line.strip().startswith("'''")
            for line in lines[:10]
        )
        if not has_docstring and len(lines) > 10:
            violations.append("Missing module docstring (Principle 4: Plan Like Da Vinci)")
        
        comment_lines = sum(1 for line in lines if line.strip().startswith("#"))
        code_lines = sum(1 for line in lines if line.strip() and not line.strip().startswith("#"))
        if code_lines > 20 and comment_lines == 0:
            violations.append("No inline comments for complex code (Principle 8: Documentation)")
        
        if code.count("if ") > 10 or code.count("for ") > 10:
            violations.append("High cyclomatic complexity (Principle 7: Simplify Ruthlessly)")
        
        long_lines = sum(1 for line in lines if len(line) > 120)
        if long_lines > 5:
            violations.append("Multiple lines exceed 120 chars (Principle 7: Simplify)")
        
        todo_count = code.lower().count("todo")
        if todo_count > 3:
            violations.append(f"{todo_count} TODO placeholders (Principle 6: Iterate Relentlessly)")
        
        func_count = code.count("def ")
        test_count = code.count("def test_")
        if func_count > 5 and test_count == 0:
            violations.append("No test functions detected (Principle 5: Craft, Don't Code - TDD)")
        
        return violations
    
    def _calculate_confidence(self, result: DyadResult, violations: List[str]) -> float:
        """Calculate confidence score based on result quality."""
        confidence = 1.0
        
        if result.debug_info.get("mode") == "local_stub":
            confidence -= 0.2
        
        confidence -= len(violations) * 0.1
        
        if "TODO" in result.code:
            confidence -= 0.1
        
        if "pass" in result.code and result.code.count("pass") > 2:
            confidence -= 0.15
        
        return max(0.0, min(1.0, confidence))
    
    def refine(self, result: CodeGenResult, feedback: str) -> CodeGenResult:
        """
        Refine generated code based on feedback.
        Implements Principle 6: Iterate Relentlessly.
        """
        refined_prompt = f"""
Previous code had issues:
{', '.join(result.violations) if result.violations else 'No specific violations'}

Feedback: {feedback}

Original code:
```{result.language}
{result.code}
```

Please improve the code addressing the feedback and violations.
"""
        return self.generate(refined_prompt, {"previous_code": result.code})
    
    def verify_hallucinations(self, result: CodeGenResult) -> Dict[str, Any]:
        """
        Verify generated code for potential hallucinations.
        Checks for non-existent imports, undefined references, etc.
        """
        issues = []
        code = result.code
        
        import_pattern = [
            "from nonexistent import",
            "import nonexistent",
            "from fake_",
            "import fake_"
        ]
        for pattern in import_pattern:
            if pattern in code.lower():
                issues.append(f"Potential hallucinated import: {pattern}")
        
        if "API_KEY" in code or "SECRET" in code:
            if "os.getenv" not in code and "os.environ" not in code:
                issues.append("Hardcoded secrets detected - should use environment variables")
        
        return {
            "verified": len(issues) == 0,
            "issues": issues,
            "confidence_adjustment": -0.1 * len(issues)
        }
