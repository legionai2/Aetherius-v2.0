"""
Dyad Bridge - Subprocess interface to Dyad AI IDE.
Provides Python compatibility layer for Dyad's natural language app building.

Note: Dyad is optional. If not installed, uses local stubs/mocks.
See: https://github.com/dyad-sh/dyad
"""

import os
import json
import subprocess
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class DyadResult:
    """Result from Dyad code generation."""
    success: bool
    code: str = ""
    language: str = "python"
    files: Dict[str, str] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    debug_info: Dict[str, Any] = field(default_factory=dict)
    explanation: str = ""


class DyadBridge:
    """
    Bridge to Dyad AI IDE for natural language code generation.
    Uses subprocess for Python compatibility.
    Falls back to local stubs if Dyad not installed.
    """
    
    DYAD_PATH = os.getenv("DYAD_PATH", "jarvis/ide/dyad")
    
    def __init__(self, dyad_path: Optional[str] = None):
        self.dyad_path = Path(dyad_path or self.DYAD_PATH)
        self.available = self._check_dyad_available()
        self.ollama_model = os.getenv("AETHERIUS_OLLAMA_MODEL", "codellama")
    
    def _check_dyad_available(self) -> bool:
        """Check if Dyad is installed and accessible."""
        if not self.dyad_path.exists():
            return False
        try:
            result = subprocess.run(
                ["node", "--version"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False
    
    def generate(self, prompt: str, context: Optional[Dict] = None) -> DyadResult:
        """
        Generate code from natural language prompt.
        
        Args:
            prompt: Natural language description (e.g., "build login form")
            context: Optional context dict with project info
            
        Returns:
            DyadResult with generated code/files
        """
        if not self.available:
            return self._local_generate(prompt, context)
        
        try:
            cmd_input = json.dumps({
                "prompt": prompt,
                "context": context or {},
                "model": self.ollama_model
            })
            
            result = subprocess.run(
                ["node", str(self.dyad_path / "generate.js")],
                input=cmd_input,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode != 0:
                return DyadResult(
                    success=False,
                    errors=[result.stderr or "Dyad generation failed"]
                )
            
            output = json.loads(result.stdout)
            return DyadResult(
                success=True,
                code=output.get("code", ""),
                language=output.get("language", "python"),
                files=output.get("files", {}),
                explanation=output.get("explanation", "")
            )
            
        except subprocess.TimeoutExpired:
            return DyadResult(success=False, errors=["Dyad generation timed out"])
        except Exception as e:
            return DyadResult(success=False, errors=[str(e)])
    
    def _local_generate(self, prompt: str, context: Optional[Dict] = None) -> DyadResult:
        """
        Local stub for code generation when Dyad is not available.
        Uses simple template-based generation.
        """
        prompt_lower = prompt.lower()
        
        if "login" in prompt_lower or "auth" in prompt_lower:
            code = self._generate_login_stub()
        elif "api" in prompt_lower or "endpoint" in prompt_lower:
            code = self._generate_api_stub()
        elif "database" in prompt_lower or "model" in prompt_lower:
            code = self._generate_model_stub()
        elif "test" in prompt_lower:
            code = self._generate_test_stub()
        else:
            code = self._generate_generic_stub(prompt)
        
        return DyadResult(
            success=True,
            code=code,
            language="python",
            explanation=f"Generated stub for: {prompt}",
            debug_info={"mode": "local_stub", "dyad_available": False}
        )
    
    def _generate_login_stub(self) -> str:
        return '''"""Login form implementation."""
from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    
    if not username or not password:
        return jsonify({"error": "Missing credentials"}), 400
    
    # TODO: Implement actual authentication
    return jsonify({"success": True, "token": "stub_token"})
'''
    
    def _generate_api_stub(self) -> str:
        return '''"""API endpoint implementation."""
from flask import Blueprint, request, jsonify

api_bp = Blueprint("api", __name__)

@api_bp.route("/", methods=["GET"])
def index():
    return jsonify({"status": "ok", "version": "1.0"})

@api_bp.route("/resource", methods=["GET", "POST"])
def resource():
    if request.method == "GET":
        return jsonify({"items": []})
    data = request.get_json()
    return jsonify({"created": data}), 201
'''
    
    def _generate_model_stub(self) -> str:
        return '''"""Database model implementation."""
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime

@dataclass
class BaseModel:
    id: Optional[int] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    def save(self):
        # TODO: Implement database save
        pass
    
    @classmethod
    def find(cls, id: int):
        # TODO: Implement database query
        return None
'''
    
    def _generate_test_stub(self) -> str:
        return '''"""Test suite stub."""
import pytest

class TestFeature:
    def setup_method(self):
        self.data = {}
    
    def test_basic_functionality(self):
        assert True
    
    def test_edge_cases(self):
        # TODO: Add edge case tests
        pass
    
    def test_error_handling(self):
        # TODO: Add error handling tests
        pass
'''
    
    def _generate_generic_stub(self, prompt: str) -> str:
        return f'''"""Generated stub for: {prompt}"""

def main():
    # TODO: Implement functionality
    pass

if __name__ == "__main__":
    main()
'''
    
    def debug(self, code: str, error: Optional[str] = None) -> DyadResult:
        """
        Debug generated code and suggest fixes.
        
        Args:
            code: Code to debug
            error: Optional error message
            
        Returns:
            DyadResult with debug info and suggestions
        """
        issues = []
        suggestions = []
        
        lines = code.split("\n")
        for i, line in enumerate(lines, 1):
            if "TODO" in line:
                issues.append(f"Line {i}: Contains TODO placeholder")
            if "pass" in line and not line.strip().startswith("#"):
                issues.append(f"Line {i}: Empty implementation (pass)")
            if "stub" in line.lower():
                issues.append(f"Line {i}: Contains stub reference")
        
        if not any(line.strip().startswith('"""') or line.strip().startswith("'''") for line in lines[:5]):
            suggestions.append("Add module docstring at top of file")
        
        if "def " in code and "def test_" not in code:
            suggestions.append("Consider adding unit tests")
        
        return DyadResult(
            success=True,
            code=code,
            debug_info={
                "issues": issues,
                "suggestions": suggestions,
                "error": error
            },
            explanation=f"Found {len(issues)} issues and {len(suggestions)} suggestions"
        )
    
    def explain(self, code: str) -> str:
        """
        Generate explanation of code.
        
        Args:
            code: Code to explain
            
        Returns:
            Human-readable explanation
        """
        lines = code.split("\n")
        non_empty = [l for l in lines if l.strip() and not l.strip().startswith("#")]
        
        imports = [l for l in lines if l.strip().startswith(("import ", "from "))]
        functions = [l for l in lines if l.strip().startswith("def ")]
        classes = [l for l in lines if l.strip().startswith("class ")]
        
        explanation = f"""Code Analysis:
- Total lines: {len(lines)}
- Non-empty lines: {len(non_empty)}
- Imports: {len(imports)}
- Functions: {len(functions)}
- Classes: {len(classes)}

Structure:
"""
        
        for cls in classes:
            name = cls.split("class ")[1].split("(")[0].split(":")[0]
            explanation += f"- Class: {name}\n"
        
        for func in functions:
            name = func.split("def ")[1].split("(")[0]
            explanation += f"- Function: {name}\n"
        
        return explanation
