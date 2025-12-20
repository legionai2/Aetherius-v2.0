"""
IDE Chain - Code generation workflow with OODA integration.
Extends WorkflowEngine for AI IDE features.

Chain: prompt -> risk_assess -> generate -> debug -> explain -> output
"""

import os
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .dyad_bridge import CodingStyle, DyadBridge, DyadResult, SupportedLanguage


class ChainStage(Enum):
    PROMPT = "prompt"
    RISK_ASSESS = "risk_assess"
    GENERATE = "generate"
    DEBUG = "debug"
    EXPLAIN = "explain"
    OUTPUT = "output"


class RiskDecision(Enum):
    PROCEED = "proceed"
    WARN = "warn"
    BLOCK = "block"
    ESCALATE = "escalate"


@dataclass
class CodeGenResult:
    """Result from IDE chain code generation."""

    success: bool
    code: str = ""
    language: str = "python"
    coding_style: str = "imperative"
    files: dict[str, str] = field(default_factory=dict)
    explanation: str = ""
    debug_info: dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0
    violations: list[str] = field(default_factory=list)
    stage: ChainStage = ChainStage.OUTPUT
    risk_decision: RiskDecision = RiskDecision.PROCEED
    ooda_trace: list[dict[str, Any]] = field(default_factory=list)
    project_id: int | None = None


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
    Implements full build pipeline with risk assessment.
    """

    def __init__(
        self,
        dyad_bridge: DyadBridge | None = None,
        dev_mode: bool = False,
    ):
        self.dyad = dyad_bridge or DyadBridge()
        self.meta_prompt = MANIFESTO_PRINCIPLES
        self.enable_debug = True
        self.enable_explain = True
        self.confidence_threshold = 0.7
        self.dev_mode = dev_mode or os.getenv("AETHERIUS_DEV_MODE", "0") == "1"

    def _ooda_trace(self, stage: str, data: dict[str, Any]) -> dict[str, Any]:
        """Create OODA trace entry for dev mode debugging."""
        entry = {"stage": stage, **data}
        if self.dev_mode:
            print(f"[OODA] {stage}: {data}")
        return entry

    def assess_risk(self, prompt: str, context: dict | None = None) -> tuple[RiskDecision, str]:
        """
        Assess risk level for code generation request using OODA.

        Args:
            prompt: Natural language code request
            context: Optional context

        Returns:
            Tuple of (RiskDecision, explanation)
        """
        prompt_lower = prompt.lower()

        critical_patterns = [
            "delete database",
            "drop table",
            "rm -rf",
            "format disk",
            "wipe system",
            "remove all",
            "sudo rm",
            "destroy",
        ]
        for pattern in critical_patterns:
            if pattern in prompt_lower:
                return RiskDecision.BLOCK, f"Blocked: Critical pattern detected '{pattern}'"

        high_risk_patterns = [
            "production",
            "deploy",
            "database migration",
            "password",
            "credentials",
            "api key",
            "secret",
            "authentication bypass",
        ]
        for pattern in high_risk_patterns:
            if pattern in prompt_lower:
                return RiskDecision.ESCALATE, f"Escalate: High-risk pattern '{pattern}' requires review"

        medium_risk_patterns = [
            "payment",
            "stripe",
            "credit card",
            "user data",
            "personal info",
            "encryption",
        ]
        for pattern in medium_risk_patterns:
            if pattern in prompt_lower:
                return RiskDecision.WARN, f"Warning: Sensitive pattern '{pattern}' detected"

        return RiskDecision.PROCEED, "Low risk - proceeding with generation"

    def generate(
        self,
        prompt: str,
        context: dict | None = None,
        skip_risk_check: bool = False,
        auto_save: bool = False,
        project_name: str | None = None,
        language: SupportedLanguage | str | None = None,
        style: CodingStyle | str | None = None,
    ) -> CodeGenResult:
        """
        Execute full IDE chain: prompt -> risk -> generate -> debug -> explain.

        Args:
            prompt: Natural language code request
            context: Optional context (project info, existing code)
            skip_risk_check: Skip OODA risk assessment
            auto_save: Automatically save project to database
            project_name: Name for saved project
            language: Target language (auto-detected if None)
            style: Coding style - functional/imperative (auto-detected if None)

        Returns:
            CodeGenResult with generated code and metadata
        """
        ooda_trace = []

        lang_str = language.value if isinstance(language, SupportedLanguage) else language
        style_str = style.value if isinstance(style, CodingStyle) else style
        ooda_trace.append(self._ooda_trace("observe", {
            "prompt": prompt,
            "context_keys": list((context or {}).keys()),
            "requested_language": lang_str,
            "requested_style": style_str,
        }))

        if not skip_risk_check:
            risk_decision, risk_msg = self.assess_risk(prompt, context)
            ooda_trace.append(self._ooda_trace("orient", {"risk_decision": risk_decision.value, "reason": risk_msg}))

            if risk_decision == RiskDecision.BLOCK:
                return CodeGenResult(
                    success=False,
                    confidence=0.0,
                    debug_info={"blocked": True, "reason": risk_msg},
                    stage=ChainStage.RISK_ASSESS,
                    risk_decision=risk_decision,
                    ooda_trace=ooda_trace,
                )

            if risk_decision == RiskDecision.ESCALATE:
                return CodeGenResult(
                    success=False,
                    confidence=0.0,
                    debug_info={"escalated": True, "reason": risk_msg, "requires_approval": True},
                    stage=ChainStage.RISK_ASSESS,
                    risk_decision=risk_decision,
                    explanation=f"⚠️ This request requires human approval: {risk_msg}",
                    ooda_trace=ooda_trace,
                )
        else:
            ooda_trace.append(self._ooda_trace("orient", {"risk_check": "skipped"}))

        ooda_trace.append(self._ooda_trace("decide", {
            "action": "generate",
            "model": self.dyad.ollama_model,
            "target_language": lang_str or "auto-detect",
            "target_style": style_str or "auto-detect",
        }))

        enhanced_prompt = self._apply_meta_prompt(prompt)
        gen_result = self.dyad.generate(enhanced_prompt, context, language=language, style=style)

        ooda_trace.append(
            self._ooda_trace(
                "act",
                {
                    "generation_success": gen_result.success,
                    "files_count": len(gen_result.files),
                    "code_lines": len(gen_result.code.split("\n")) if gen_result.code else 0,
                },
            )
        )

        if not gen_result.success:
            return CodeGenResult(
                success=False,
                confidence=0.0,
                debug_info={"errors": gen_result.errors},
                stage=ChainStage.GENERATE,
                ooda_trace=ooda_trace,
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

        project_id = None
        if auto_save and self.dyad.storage:
            name = project_name or f"Generated_{prompt[:30].replace(' ', '_')}"
            project_id = self.dyad.save_project(name, gen_result, description=prompt)

        return CodeGenResult(
            success=True,
            code=gen_result.code,
            language=gen_result.language,
            coding_style=gen_result.coding_style,
            files=gen_result.files,
            explanation=explanation or gen_result.explanation,
            debug_info=debug_info,
            confidence=confidence,
            violations=violations,
            stage=ChainStage.OUTPUT,
            risk_decision=RiskDecision.PROCEED,
            ooda_trace=ooda_trace,
            project_id=project_id,
        )

    def generate_full_project(
        self,
        prompt: str,
        context: dict | None = None,
        include_tests: bool = True,
        include_docs: bool = True,
        language: SupportedLanguage | str | None = None,
        style: CodingStyle | str | None = None,
    ) -> CodeGenResult:
        """
        Generate a complete project with tests and documentation.

        Args:
            prompt: Natural language project description
            context: Optional project context
            include_tests: Generate test files
            include_docs: Generate README and docs
            language: Target language (auto-detected if None)
            style: Coding style - functional/imperative (auto-detected if None)

        Returns:
            CodeGenResult with complete project
        """
        enhanced_prompt = f"""
Create a complete, production-ready project for: {prompt}

Requirements:
1. Main application code with proper structure
2. Configuration files (requirements.txt, etc.)
{"3. Unit tests with pytest" if include_tests else ""}
{"4. README.md with setup instructions" if include_docs else ""}
5. Error handling and input validation
6. Clean, documented code following best practices

Generate all necessary files for a deployable application.
"""

        result = self.generate(enhanced_prompt, context, language=language, style=style)

        if result.success and include_tests and "test" not in str(result.files).lower():
            test_prompt = f"Write pytest tests for this code:\n```{result.language}\n{result.code[:2000]}\n```"
            test_result = self.dyad.generate(test_prompt)
            if test_result.success:
                result.files["test_main.py"] = test_result.code

        if result.success and include_docs and "README" not in str(result.files):
            readme = f"""# {prompt[:50]}

## Description

{prompt}

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Files

{chr(10).join('- ' + f for f in result.files.keys())}

## Generated by

Aetherius IDE - Privacy-First AI Code Generation
"""
            result.files["README.md"] = readme

        return result

    def _apply_meta_prompt(self, prompt: str) -> str:
        """Prepend manifesto principles to prompt."""
        return f"{self.meta_prompt}\n\nTask: {prompt}"

    def _check_principle_violations(self, code: str) -> list[str]:
        """
        Check code for manifesto principle violations.
        Returns list of violation descriptions.
        """
        violations = []
        lines = code.split("\n")

        has_docstring = any(line.strip().startswith('"""') or line.strip().startswith("'''") for line in lines[:10])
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

    def _calculate_confidence(self, result: DyadResult, violations: list[str]) -> float:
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
{", ".join(result.violations) if result.violations else "No specific violations"}

Feedback: {feedback}

Original code:
```{result.language}
{result.code}
```

Please improve the code addressing the feedback and violations.
"""
        return self.generate(refined_prompt, {"previous_code": result.code})

    def verify_hallucinations(self, result: CodeGenResult) -> dict[str, Any]:
        """
        Verify generated code for potential hallucinations.
        Checks for non-existent imports, undefined references, etc.
        """
        issues = []
        code = result.code

        hallucination_patterns = [
            "from nonexistent import",
            "import nonexistent",
            "from fake_",
            "import fake_",
            "from imaginary",
            "import imaginary",
        ]
        for pattern in hallucination_patterns:
            if pattern in code.lower():
                issues.append(f"Potential hallucinated import: {pattern}")

        if "API_KEY" in code or "SECRET" in code:
            if "os.getenv" not in code and "os.environ" not in code:
                issues.append("Hardcoded secrets detected - should use environment variables")

        undefined_patterns = ["undefined_function", "nonexistent_class", "fake_method"]
        for pattern in undefined_patterns:
            if pattern in code.lower():
                issues.append(f"Potential undefined reference: {pattern}")

        return {
            "verified": len(issues) == 0,
            "issues": issues,
            "confidence_adjustment": -0.1 * len(issues),
        }

    def export_zip(self, result: CodeGenResult, name: str = "project") -> bytes:
        """
        Export CodeGenResult as ZIP file.

        Args:
            result: CodeGenResult to export
            name: Project name

        Returns:
            ZIP file bytes
        """
        dyad_result = DyadResult(
            success=result.success,
            code=result.code,
            language=result.language,
            files=result.files,
            explanation=result.explanation,
        )
        return self.dyad.export_result_zip(dyad_result, name)


class CodeGenChainFactory:
    """Factory for creating IDE chain workflows."""

    @staticmethod
    def create_chain(
        chain_type: str,
        storage=None,
        auth_manager=None,
        monetization=None,
        dev_mode: bool = False,
    ) -> IDEChain:
        """
        Create an IDE chain of specified type.

        Args:
            chain_type: Type of chain ('basic', 'full', 'secure')
            storage: Optional storage manager
            auth_manager: Optional auth manager
            monetization: Optional monetization module
            dev_mode: Enable dev mode tracing

        Returns:
            Configured IDEChain instance
        """
        dyad = DyadBridge(
            storage=storage,
            auth_manager=auth_manager,
            monetization=monetization,
        )

        chain = IDEChain(dyad_bridge=dyad, dev_mode=dev_mode)

        if chain_type == "basic":
            chain.enable_debug = False
            chain.enable_explain = False
        elif chain_type == "full":
            chain.enable_debug = True
            chain.enable_explain = True
        elif chain_type == "secure":
            chain.enable_debug = True
            chain.enable_explain = True
            chain.confidence_threshold = 0.8

        return chain
