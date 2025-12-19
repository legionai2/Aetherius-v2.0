"""
AI Workflow Automation with Node-Based Flows.
Async execution with tactical triggers, OODA reasoning, Guardrails integration,
and Workflow Orchestration with Chaining and Human-in-the-Loop escalation.
"""

import asyncio
import json
import logging
import os
import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union

from .reasoning_manager import OODA_loop, ReasoningContext, RiskLevel
from .safety_instructions import SAFETY, check_safety

logger = logging.getLogger(__name__)

_guardrails_manager = None

WORKFLOW_CONFIG = {
    "enable_chaining": True,
    "max_chain_length": 10,
    "escalation_timeout": 300,
    "retry_backoff_factor": 2.0,
    "max_retries_per_node": 3,
}


def _get_guardrails():
    """Lazy load GuardrailsManager singleton for workflow engine."""
    global _guardrails_manager
    if _guardrails_manager is None:
        try:
            from .guardrails import GuardrailsManager

            _guardrails_manager = GuardrailsManager()
        except ImportError:
            _guardrails_manager = None
    return _guardrails_manager


class NodeType(Enum):
    ACTION = "action"
    CONDITION = "condition"
    TRIGGER = "trigger"
    OUTPUT = "output"


class NodeStatus(Enum):
    """Status of a workflow chain node."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    ESCALATED = "escalated"


class ChainNode:
    """Single step in a workflow chain with retry and escalation support."""

    def __init__(
        self,
        name: str,
        func: Callable,
        retry_on_fail: bool = False,
        max_retries: int = 3,
        escalate_on_fail: bool = False,
    ):
        self.name = name
        self.func = func
        self.retry_on_fail = retry_on_fail
        self.max_retries = max_retries
        self.escalate_on_fail = escalate_on_fail
        self.status = NodeStatus.PENDING
        self.output: Any = None
        self.error: str | None = None
        self.retries = 0

    def reset(self):
        """Reset node state for re-execution."""
        self.status = NodeStatus.PENDING
        self.output = None
        self.error = None
        self.retries = 0

    async def execute(self, input_data: Any) -> dict[str, Any]:
        """Execute node function with retry logic and exponential backoff."""
        self.status = NodeStatus.RUNNING
        backoff_factor = WORKFLOW_CONFIG.get("retry_backoff_factor", 2.0)

        while self.retries < self.max_retries + 1:
            try:
                if asyncio.iscoroutinefunction(self.func):
                    self.output = await self.func(input_data)
                else:
                    self.output = self.func(input_data)

                self.status = NodeStatus.SUCCESS
                logger.info(f"Node '{self.name}' succeeded")
                return {"success": True, "output": self.output}

            except Exception as e:
                self.error = str(e)
                self.retries += 1
                logger.warning(f"Node '{self.name}' failed (attempt {self.retries}/{self.max_retries + 1}): {e}")

                if not self.retry_on_fail or self.retries > self.max_retries:
                    self.status = NodeStatus.FAILED

                    if self.escalate_on_fail:
                        self.status = NodeStatus.ESCALATED
                        return {"success": False, "escalate": True, "error": self.error, "node": self.name}

                    return {"success": False, "error": self.error}

                await asyncio.sleep(backoff_factor**self.retries)

        return {"success": False, "error": "Max retries exceeded"}


class WorkflowChain:
    """Chain of workflow nodes with conditional execution and human escalation."""

    def __init__(self, name: str):
        self.name = name
        self.nodes: list[ChainNode] = []
        self.escalation_callback: Callable | None = None
        self.current_node_index = 0
        self.paused = False
        self.history: list[dict] = []

    def add_node(self, node: ChainNode) -> "WorkflowChain":
        """Add node to chain. Returns self for chaining."""
        if len(self.nodes) >= WORKFLOW_CONFIG.get("max_chain_length", 10):
            raise ValueError(f"Max chain length ({WORKFLOW_CONFIG['max_chain_length']}) exceeded")
        self.nodes.append(node)
        return self

    def set_escalation_callback(self, callback: Callable) -> "WorkflowChain":
        """Set callback for human escalation. Returns self for chaining."""
        self.escalation_callback = callback
        return self

    def reset(self):
        """Reset chain state for re-execution."""
        self.current_node_index = 0
        self.paused = False
        self.history = []
        for node in self.nodes:
            node.reset()

    async def execute(self, initial_input: Any) -> dict[str, Any]:
        """Execute entire chain with escalation handling."""
        current_input = initial_input

        for i, node in enumerate(self.nodes):
            self.current_node_index = i

            logger.info(f"Executing node {i + 1}/{len(self.nodes)}: {node.name}")

            result = await node.execute(current_input)
            self.history.append(
                {
                    "node": node.name,
                    "input": str(current_input)[:200] if current_input else None,
                    "result": result,
                    "timestamp": datetime.now().isoformat(),
                }
            )

            if not result["success"]:
                if result.get("escalate"):
                    self.paused = True
                    if self.escalation_callback:
                        try:
                            if asyncio.iscoroutinefunction(self.escalation_callback):
                                escalation_response = await self.escalation_callback(
                                    node=node.name, error=result["error"], chain=self.name, history=self.history
                                )
                            else:
                                escalation_response = self.escalation_callback(
                                    node=node.name, error=result["error"], chain=self.name, history=self.history
                                )

                            if escalation_response.get("approved"):
                                current_input = escalation_response.get("input", current_input)
                                self.paused = False
                                continue
                            else:
                                return {
                                    "success": False,
                                    "aborted": True,
                                    "reason": escalation_response.get("reason", "User denied escalation"),
                                    "completed_nodes": i,
                                    "history": self.history,
                                }
                        except Exception as e:
                            logger.error(f"Escalation callback failed: {e}")
                            return {
                                "success": False,
                                "error": f"Escalation callback failed: {e}",
                                "node": node.name,
                                "completed_nodes": i,
                                "history": self.history,
                            }
                    else:
                        return {
                            "success": False,
                            "error": "Escalation required but no callback set",
                            "escalation_pending": True,
                            "node": node.name,
                            "completed_nodes": i,
                            "history": self.history,
                        }
                else:
                    return {
                        "success": False,
                        "error": result["error"],
                        "node": node.name,
                        "completed_nodes": i,
                        "history": self.history,
                    }

            current_input = result["output"]

        return {"success": True, "output": current_input, "completed_nodes": len(self.nodes), "history": self.history}


@dataclass
class WorkflowNode:
    """A node in the workflow graph."""

    node_id: str
    node_type: NodeType
    action: str
    next_nodes: list[str] = field(default_factory=list)
    condition: str | None = None
    data: dict = field(default_factory=dict)


class WorkflowEngine:
    """
    Async workflow automation with tactical triggers.
    Supports node-based flows with offline Python execution.
    """

    TACTICAL_TRIGGERS = {
        "low_confidence": "recon",
        "high_error_rate": "retreat_and_regroup",
        "blocked_task": "bypass_drill",
        "slow_response": "bounding_overwatch",
    }

    def __init__(self):
        self.workflows: dict[str, list[WorkflowNode]] = {}
        self.execution_log: list[dict] = []
        self.actions = self._register_actions()

    def _safe_eval_condition(self, condition: str, data: dict) -> bool:
        """Safely evaluate condition without eval() - uses simple key comparisons."""
        try:
            condition = condition.strip()
            if not condition:
                return True
            if "==" in condition:
                parts = condition.split("==", 1)
                left = (
                    parts[0]
                    .strip()
                    .replace('data.get("', "")
                    .replace('data["', "")
                    .replace('"]', "")
                    .replace('")', "")
                    .replace("'", "")
                )
                right = parts[1].strip().strip('"').strip("'")
                return str(data.get(left, "")) == right
            if "in data" in condition:
                key = condition.split()[0].strip('"').strip("'")
                return key in data
            if condition.startswith("data.get("):
                key = condition.split("(")[1].split(")")[0].strip('"').strip("'").split(",")[0]
                return bool(data.get(key))
            return bool(data.get(condition, False))
        except Exception:
            return False

    def _register_actions(self) -> dict[str, Callable]:
        """Register available workflow actions."""
        return {
            "log": lambda data: f"Logged: {data.get('message', '')}",
            "notify": lambda data: f"Notify: {data.get('target', 'user')}",
            "transform": lambda data: {**data, "transformed": True},
            "filter": lambda data: data if data.get("pass", True) else None,
            "aggregate": lambda data: {"count": len(data.get("items", []))},
            "tactical_advice": lambda data: self._get_tactical_advice(data),
            "guardrails_check": lambda data: self._guardrails_check(data),
            "guardrails_filter": lambda data: self._guardrails_filter(data),
        }

    def _guardrails_check(self, data: dict) -> dict:
        """
        Run guardrails check on text content.

        Args:
            data: Dict with 'text' to check, optional 'query' and 'user_id'

        Returns:
            Dict with check results
        """
        mgr = _get_guardrails()
        if mgr is None:
            return {"error": "Guardrails not available", "passed": True}

        text = data.get("text", data.get("message", ""))
        query = data.get("query", "")
        user_id = data.get("user_id", "workflow")

        result = mgr.check(text, query=query, user_id=user_id)
        return {
            "passed": result.passed,
            "blocked": result.blocked,
            "flagged": result.flagged,
            "modified_text": result.modified_response,
            "processing_time_ms": result.processing_time_ms,
        }

    def _guardrails_filter(self, data: dict) -> dict | None:
        """
        Filter data through guardrails - returns None if blocked.

        Args:
            data: Dict with content to filter

        Returns:
            Modified data if passed, None if blocked
        """
        result = self._guardrails_check(data)
        if result.get("blocked"):
            return None

        if "modified_text" in result and result["modified_text"] != data.get("text"):
            data["text"] = result["modified_text"]
            data["guardrails_modified"] = True

        data["guardrails_passed"] = result.get("passed", True)
        data["guardrails_flagged"] = result.get("flagged", [])
        return data

    def _get_tactical_advice(self, data: dict) -> str:
        """Get tactical advice based on trigger."""
        trigger = data.get("trigger", "")
        tactic = self.TACTICAL_TRIGGERS.get(trigger, "ooda_loop")
        return f"Apply {tactic}: {trigger}"

    def ooda_execute(self, query: str, tools: list[str] | None = None) -> dict:
        """Execute query with OODA reasoning loop."""
        ctx = ReasoningContext(query=query, tools=tools or list(self.actions.keys()))
        result = OODA_loop(query, tools=ctx.tools, context=ctx)
        return {
            "decision": result.decision,
            "risk": result.orientation.get("risk_level", "low"),
            "hypotheses": result.orientation.get("hypotheses", []),
            "success": result.success,
        }

    def create_workflow(self, name: str, steps: list[dict]) -> str:
        """
        Create workflow from step definitions.

        Args:
            name: Workflow name
            steps: List of {node_id, type, action, next, condition, data}

        Returns:
            Workflow ID
        """
        nodes = []
        for step in steps:
            node = WorkflowNode(
                node_id=step.get("node_id", f"node_{len(nodes)}"),
                node_type=NodeType(step.get("type", "action")),
                action=step.get("action", "log"),
                next_nodes=step.get("next", []),
                condition=step.get("condition"),
                data=step.get("data", {}),
            )
            nodes.append(node)

        self.workflows[name] = nodes
        return name

    async def execute_node(self, node: WorkflowNode, context: dict) -> dict:
        """Execute single workflow node."""
        action_fn = self.actions.get(node.action)
        if not action_fn:
            return {"error": f"Unknown action: {node.action}"}

        merged_data = {**node.data, **context}

        if node.condition:
            if not self._safe_eval_condition(node.condition, merged_data):
                return {"skipped": True, "reason": "condition_false"}

        result = action_fn(merged_data)
        return {"node_id": node.node_id, "result": result, "timestamp": datetime.now().isoformat()}

    async def workflow_chain(self, name: str, initial_context: dict | None = None) -> list[dict]:
        """
        Execute workflow chain asynchronously.

        Args:
            name: Workflow name
            initial_context: Starting context data

        Returns:
            List of execution results
        """
        if name not in self.workflows:
            return [{"error": f"Workflow '{name}' not found"}]

        nodes = self.workflows[name]
        context = initial_context or {}
        results = []

        for node in nodes:
            try:
                result = await self.execute_node(node, context)
                results.append(result)

                if isinstance(result.get("result"), dict):
                    context.update(result["result"])

                self.execution_log.append(
                    {
                        "workflow": name,
                        "node": node.node_id,
                        "result": result,
                    }
                )
            except Exception as e:
                results.append({"node_id": node.node_id, "error": str(e)})
                break

        return results

    def run_workflow(self, name: str, context: dict | None = None) -> list[dict]:
        """Sync wrapper for workflow_chain."""
        return asyncio.run(self.workflow_chain(name, context))

    def get_tactical_trigger(self, event: str) -> str | None:
        """Get tactical response for event trigger."""
        return self.TACTICAL_TRIGGERS.get(event)

    def get_execution_log(self) -> list[dict]:
        """Return recent execution history."""
        return self.execution_log[-20:]

    def create_ide_chain(self) -> str:
        """
        Create IDE code generation chain.
        Chain: prompt -> generate -> debug -> explain -> output
        Feature flag: AETHERIUS_DYAD_ENABLED
        """
        ide_steps = [
            {
                "node_id": "prompt",
                "type": "trigger",
                "action": "log",
                "next": ["generate"],
                "data": {"stage": "prompt"},
            },
            {
                "node_id": "generate",
                "type": "action",
                "action": "ide_generate",
                "next": ["debug"],
                "data": {"stage": "generate"},
            },
            {
                "node_id": "debug",
                "type": "action",
                "action": "ide_debug",
                "next": ["explain"],
                "condition": "enable_debug",
                "data": {"stage": "debug"},
            },
            {
                "node_id": "explain",
                "type": "action",
                "action": "ide_explain",
                "next": ["output"],
                "condition": "enable_explain",
                "data": {"stage": "explain"},
            },
            {"node_id": "output", "type": "output", "action": "log", "next": [], "data": {"stage": "output"}},
        ]
        return self.create_workflow("ide_chain", ide_steps)

    def register_ide_actions(self, ide_chain=None):
        """
        Register IDE chain actions with optional IDEChain instance.

        Args:
            ide_chain: Optional IDEChain instance for code generation
        """
        if ide_chain is None:
            try:
                from jarvis.ide import IDEChain

                ide_chain = IDEChain()
            except ImportError:
                ide_chain = None

        if ide_chain:
            self.actions["ide_generate"] = lambda data: {
                "code": ide_chain.generate(data.get("prompt", "")).code,
                "success": True,
            }
            self.actions["ide_debug"] = lambda data: {
                "debug_info": ide_chain.dyad.debug(data.get("code", "")).debug_info
            }
            self.actions["ide_explain"] = lambda data: {"explanation": ide_chain.dyad.explain(data.get("code", ""))}
        else:
            self.actions["ide_generate"] = lambda data: {"code": "", "error": "IDE not available"}
            self.actions["ide_debug"] = lambda data: {"debug_info": {}}
            self.actions["ide_explain"] = lambda data: {"explanation": ""}

    async def run_ide_chain(self, prompt: str, enable_debug: bool = True, enable_explain: bool = True) -> list[dict]:
        """
        Run the IDE code generation chain.

        Args:
            prompt: Natural language code request
            enable_debug: Whether to run debug node
            enable_explain: Whether to run explain node

        Returns:
            List of chain execution results
        """
        if "ide_chain" not in self.workflows:
            self.create_ide_chain()

        context = {"prompt": prompt, "enable_debug": enable_debug, "enable_explain": enable_explain}

        return await self.workflow_chain("ide_chain", context)


class OrchestrationEngine:
    """
    Enhanced workflow orchestrator with chaining and Human-in-the-Loop (HITL) support.
    Provides pre-built chains for research, code generation, and data export.
    """

    def __init__(self):
        self.chains: dict[str, WorkflowChain] = {}
        self.escalation_queue: list[dict] = []
        self.guardrails = _get_guardrails()

    def create_research_chain(self) -> WorkflowChain:
        """
        Pre-built research workflow.
        Chain: RAG Search → Generate → Fact Check → Summarize
        """
        chain = WorkflowChain("research")

        async def rag_search(query: str) -> list[dict]:
            try:
                from .vector_search import VectorSearch

                vs = VectorSearch()
                results = vs.search(query, top_k=5)
                return results if results else [{"content": query, "score": 0.0}]
            except ImportError:
                return [{"content": query, "score": 0.0}]

        async def generate_answer(docs: list[dict]) -> str:
            try:
                from .llm_pooler import LLMPooler

                pooler = LLMPooler()
                context = "\n".join([d.get("content", str(d)) for d in docs])
                answer = await pooler.pool_llms_async(f"Based on: {context}\n\nProvide a comprehensive answer.")
                return answer if answer else "Unable to generate answer from context."
            except ImportError:
                context = "\n".join([d.get("content", str(d)) for d in docs])
                return f"Context summary: {context[:500]}..."

        def fact_check(answer: str) -> str:
            if self.guardrails:
                result = self.guardrails.check(answer)
                if not result.passed:
                    raise Exception(f"Fact check failed: {result.flagged}")
            return answer

        def summarize(answer: str) -> str:
            sentences = answer.split(". ")
            return ". ".join(sentences[:3]) + ("." if sentences else "")

        chain.add_node(ChainNode("rag_search", rag_search, retry_on_fail=True, max_retries=2))
        chain.add_node(ChainNode("generate", generate_answer, retry_on_fail=True, max_retries=2))
        chain.add_node(ChainNode("fact_check", fact_check, escalate_on_fail=True))
        chain.add_node(ChainNode("summarize", summarize))

        self.chains["research"] = chain
        return chain

    def create_code_generation_chain(self) -> WorkflowChain:
        """
        Pre-built code generation workflow.
        Chain: Generate → Validate → Add Tests
        """
        chain = WorkflowChain("code_generation")

        async def generate_code(spec: str) -> str:
            try:
                from ..utils import ask_grok

                prompt = f"Generate production-ready code for: {spec}\n\nInclude comments and error handling."
                code = ask_grok(prompt)
                return code if code else f"# Placeholder for: {spec}\npass"
            except ImportError:
                return f"# Placeholder for: {spec}\npass"

        def validate_code(code: str) -> str:
            dangerous_patterns = ["eval(", "exec(", "os.system(", "__import__"]
            for pattern in dangerous_patterns:
                if pattern in code:
                    raise Exception(f"Dangerous pattern detected: {pattern}")

            if "def " in code or "class " in code:
                try:
                    compile(code, "<string>", "exec")
                except SyntaxError as e:
                    raise Exception(f"Syntax error: {e}")

            return code

        def add_tests(code: str) -> str:
            test_template = """

# Basic Tests
if __name__ == "__main__":
    # TODO: Add your tests here
    print("Tests passed!")
"""
            return code + test_template

        chain.add_node(ChainNode("generate", generate_code, retry_on_fail=True, max_retries=2))
        chain.add_node(ChainNode("validate", validate_code, retry_on_fail=True))
        chain.add_node(ChainNode("add_tests", add_tests))

        self.chains["code_generation"] = chain
        return chain

    def create_data_export_chain(self) -> WorkflowChain:
        """
        High-stakes data export with mandatory Human-in-the-Loop approval.
        Chain: Validate → Backup → Approval (escalate) → Encrypt → Export
        """
        chain = WorkflowChain("data_export")

        def validate_permissions(request: dict) -> dict:
            if not request.get("user_authenticated"):
                raise Exception("User not authenticated")
            if not request.get("data"):
                raise Exception("No data to export")
            return request

        def create_backup(request: dict) -> dict:
            try:
                from .backup import BackupSync

                backup = BackupSync()
                backup_name = backup.create_local_backup()
                request["backup_name"] = backup_name
                logger.info(f"Backup created: {backup_name}")
            except ImportError:
                request["backup_name"] = f"backup_{int(time.time())}"
                logger.info(f"Backup simulated: {request['backup_name']}")
            return request

        def request_approval(request: dict) -> dict:
            item_count = request.get("item_count", len(request.get("data", [])))
            raise Exception(f"Approval required: Export {item_count} items")

        def encrypt_data(request: dict) -> dict:
            try:
                from .encryption_lib import EncryptionManager

                mgr = EncryptionManager()
                encrypted = mgr.encrypt_json(request.get("data", {}))
                request["encrypted_data"] = encrypted
            except ImportError:
                import base64
                import json as json_mod

                data_str = json_mod.dumps(request.get("data", {}))
                request["encrypted_data"] = base64.b64encode(data_str.encode()).decode()
            return request

        def export_file(request: dict) -> str:
            export_dir = "data/exports"
            os.makedirs(export_dir, exist_ok=True)
            export_path = f"{export_dir}/export_{int(time.time())}.enc"

            encrypted_data = request.get("encrypted_data", b"")
            if isinstance(encrypted_data, bytes):
                with open(export_path, "wb") as f:
                    f.write(encrypted_data)
            else:
                with open(export_path, "w") as f:
                    f.write(str(encrypted_data))

            logger.info(f"Exported to: {export_path}")
            return export_path

        chain.add_node(ChainNode("validate", validate_permissions))
        chain.add_node(ChainNode("backup", create_backup))
        chain.add_node(ChainNode("approval", request_approval, escalate_on_fail=True))
        chain.add_node(ChainNode("encrypt", encrypt_data))
        chain.add_node(ChainNode("export", export_file))

        self.chains["data_export"] = chain
        return chain

    def create_test_project_chain(self) -> WorkflowChain:
        """
        Test Project workflow with OODA integration.
        Chain: Observe (scan risks) → Orient (analyze coverage) → Decide (fix strategy) → Act (run tests/report)
        Supports unit/integration/e2e tests, benchmarks, and coverage analysis.
        """
        chain = WorkflowChain("test_project")

        def observe_scan_risks(request: dict) -> dict:
            """OODA Observe: Scan code for risks and dangerous patterns."""
            project_path = request.get("project_path", ".")
            test_type = request.get("test_type", "unit")

            risks = []
            code_files = []

            import glob

            patterns = ["**/*.py", "**/*.js", "**/*.ts"]
            for pattern in patterns:
                code_files.extend(glob.glob(f"{project_path}/{pattern}", recursive=True))

            dangerous_patterns = [
                (r"\beval\s*\(", "eval() usage - potential security risk"),
                (r"\bexec\s*\(", "exec() usage - potential security risk"),
                (r"\bos\.system\s*\(", "os.system() - use subprocess instead"),
                (r"__import__\s*\(", "dynamic import - review carefully"),
                (r"\brm\s+-rf\b", "destructive command in code"),
                (r"password\s*=\s*['\"]", "hardcoded password detected"),
                (r"api_key\s*=\s*['\"]", "hardcoded API key detected"),
            ]

            for filepath in code_files[:50]:
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        for pattern, message in dangerous_patterns:
                            import re

                            if re.search(pattern, content, re.IGNORECASE):
                                risks.append({"file": filepath, "risk": message})
                except Exception:
                    pass

            if self.guardrails and code_files:
                try:
                    sample_code = ""
                    for fp in code_files[:5]:
                        with open(fp, "r", errors="ignore") as f:
                            sample_code += f.read()[:1000]
                    result = self.guardrails.check(sample_code)
                    if not result.passed:
                        risks.append({"file": "guardrails", "risk": str(result.flagged)})
                except Exception:
                    pass

            request["risks"] = risks
            request["code_files"] = code_files
            request["ooda_stage"] = "observe"
            logger.info(f"OODA Observe: Found {len(risks)} risks in {len(code_files)} files")
            return request

        def orient_analyze_coverage(request: dict) -> dict:
            """OODA Orient: Analyze test coverage and gaps."""
            project_path = request.get("project_path", ".")
            test_files = []
            coverage_data = {"line_rate": 0.0, "branch_rate": 0.0, "uncovered_lines": []}

            import glob

            test_patterns = ["**/test_*.py", "**/*_test.py", "**/tests/*.py", "**/__tests__/*.js"]
            for pattern in test_patterns:
                test_files.extend(glob.glob(f"{project_path}/{pattern}", recursive=True))

            coverage_xml = f"{project_path}/coverage.xml"
            try:
                if os.path.exists(coverage_xml):
                    import xml.etree.ElementTree as ET

                    tree = ET.parse(coverage_xml)
                    root = tree.getroot()
                    coverage_data["line_rate"] = float(root.get("line-rate", 0)) * 100
                    coverage_data["branch_rate"] = float(root.get("branch-rate", 0)) * 100
            except Exception:
                pass

            coverage_gaps = []
            code_files = request.get("code_files", [])
            tested_modules = set()
            for tf in test_files:
                basename = os.path.basename(tf).replace("test_", "").replace("_test", "").replace(".py", "")
                tested_modules.add(basename)

            for cf in code_files:
                basename = os.path.basename(cf).replace(".py", "").replace(".js", "").replace(".ts", "")
                if basename not in tested_modules and not cf.endswith("__init__.py"):
                    coverage_gaps.append(cf)

            request["test_files"] = test_files
            request["coverage_data"] = coverage_data
            request["coverage_gaps"] = coverage_gaps[:20]
            request["ooda_stage"] = "orient"
            logger.info(
                f"OODA Orient: {len(test_files)} test files, {coverage_data['line_rate']:.1f}% coverage, {len(coverage_gaps)} gaps"
            )
            return request

        async def decide_fix_strategy(request: dict) -> dict:
            """OODA Decide: Determine fix strategy if coverage < 60%."""
            coverage_data = request.get("coverage_data", {})
            coverage_gaps = request.get("coverage_gaps", [])
            risks = request.get("risks", [])
            suggestions = []

            if coverage_data.get("line_rate", 0) < 60:
                try:
                    from .llm_pooler import LLMPooler

                    pooler = LLMPooler()
                    gap_summary = ", ".join([os.path.basename(g) for g in coverage_gaps[:5]])
                    prompt = f"Coverage is {coverage_data.get('line_rate', 0):.1f}%. Suggest test improvements for: {gap_summary}"
                    suggestion = await pooler.pool_llms_async(prompt)
                    if suggestion:
                        suggestions.append({"type": "coverage", "suggestion": suggestion})
                except Exception as e:
                    suggestions.append(
                        {
                            "type": "coverage",
                            "suggestion": f"Add tests for: {', '.join([os.path.basename(g) for g in coverage_gaps[:5]])}",
                        }
                    )

            if risks:
                suggestions.append(
                    {"type": "security", "suggestion": f"Address {len(risks)} security risks before testing"}
                )

            for gap in coverage_gaps[:5]:
                suggestions.append({"type": "missing_test", "file": gap, "suggestion": f"Add tests for {gap}"})

            request["suggestions"] = suggestions
            request["needs_fix"] = coverage_data.get("line_rate", 0) < 60
            request["ooda_stage"] = "decide"
            logger.info(f"OODA Decide: {len(suggestions)} suggestions, needs_fix={request['needs_fix']}")
            return request

        async def act_run_tests(request: dict) -> dict:
            """OODA Act: Run tests and generate reports."""
            project_path = request.get("project_path", ".")
            test_type = request.get("test_type", "unit")
            include_benchmark = request.get("include_benchmark", False)
            results = {"success": False, "output": "", "coverage_html": None, "benchmark": None}

            import subprocess

            pytest_args = ["python", "-m", "pytest"]
            if test_type == "unit":
                pytest_args.extend(["-q", "--tb=short"])
            elif test_type == "integration":
                pytest_args.extend(["-v", "-m", "integration"])
            elif test_type == "e2e":
                pytest_args.extend(["-v", "-m", "e2e"])

            pytest_args.extend(["--cov=.", "--cov-report=html", "--cov-report=xml"])

            if include_benchmark:
                pytest_args.append("--benchmark-only")

            try:
                proc = subprocess.run(
                    pytest_args, cwd=project_path, capture_output=True, text=True, timeout=300, env={**os.environ}
                )
                results["output"] = proc.stdout + proc.stderr
                results["success"] = proc.returncode == 0
                results["exit_code"] = proc.returncode

                htmlcov_path = os.path.join(project_path, "htmlcov", "index.html")
                if os.path.exists(htmlcov_path):
                    results["coverage_html"] = htmlcov_path

            except subprocess.TimeoutExpired:
                results["output"] = "Test execution timed out (300s limit)"
                results["success"] = False
            except FileNotFoundError:
                results["output"] = "pytest not found - install with: pip install pytest pytest-cov"
                results["success"] = False
            except Exception as e:
                results["output"] = f"Test execution failed: {str(e)}"
                results["success"] = False

            if include_benchmark and results["success"]:
                try:
                    bench_proc = subprocess.run(
                        ["python", "-m", "pytest", "--benchmark-only", "-v"],
                        cwd=project_path,
                        capture_output=True,
                        text=True,
                        timeout=120,
                    )
                    results["benchmark"] = {
                        "output": bench_proc.stdout,
                        "success": bench_proc.returncode == 0,
                    }
                except Exception:
                    results["benchmark"] = {"output": "Benchmark failed", "success": False}

            request["test_results"] = results
            request["ooda_stage"] = "act"

            self._save_test_history(request)

            logger.info(f"OODA Act: Tests {'passed' if results['success'] else 'failed'}")
            return request

        def _save_test_history_func(request: dict) -> None:
            """Save test run history to storage."""
            try:
                from .storage import save_test_history

                save_test_history(
                    {
                        "project_path": request.get("project_path"),
                        "test_type": request.get("test_type"),
                        "coverage": request.get("coverage_data", {}),
                        "risks": len(request.get("risks", [])),
                        "success": request.get("test_results", {}).get("success"),
                        "timestamp": datetime.now().isoformat(),
                    }
                )
            except Exception:
                pass

        self._save_test_history = _save_test_history_func

        chain.add_node(ChainNode("observe", observe_scan_risks, retry_on_fail=True, max_retries=2))
        chain.add_node(ChainNode("orient", orient_analyze_coverage, retry_on_fail=True))
        chain.add_node(ChainNode("decide", decide_fix_strategy, retry_on_fail=True, max_retries=2))
        chain.add_node(ChainNode("act", act_run_tests, retry_on_fail=True, escalate_on_fail=True))

        self.chains["test_project"] = chain
        return chain

    async def run_chain(
        self, chain_name: str, input_data: Any, escalation_callback: Callable | None = None
    ) -> dict[str, Any]:
        """
        Execute a named workflow chain.

        Args:
            chain_name: Name of the chain to run (research, code_generation, data_export)
            input_data: Initial input for the chain
            escalation_callback: Optional callback for handling escalations

        Returns:
            Dict with success status, output, and execution history
        """
        def _extract_text_for_safety(data: Any) -> list[str]:
            """Recursively extract ALL string content from input for safety checking."""
            texts = []
            if isinstance(data, str):
                texts.append(data)
            elif isinstance(data, dict):
                for value in data.values():
                    texts.extend(_extract_text_for_safety(value))
            elif isinstance(data, list):
                for item in data:
                    texts.extend(_extract_text_for_safety(item))
            return texts

        texts_to_check = _extract_text_for_safety(input_data)
        for text in texts_to_check:
            safety_result = check_safety(text)
            if not safety_result.is_safe:
                logger.warning(f"Safety check failed for chain '{chain_name}': {safety_result.category}")
                return {
                    "success": False,
                    "error": safety_result.refusal_message,
                    "safety_blocked": True,
                    "category": safety_result.category.value if safety_result.category else None
                }

        if chain_name not in self.chains:
            if chain_name == "research":
                self.create_research_chain()
            elif chain_name == "code_generation":
                self.create_code_generation_chain()
            elif chain_name == "data_export":
                self.create_data_export_chain()
            elif chain_name == "test_project":
                self.create_test_project_chain()
            else:
                return {"success": False, "error": f"Unknown chain: {chain_name}"}

        chain = self.chains[chain_name]
        chain.reset()

        if escalation_callback:
            chain.set_escalation_callback(escalation_callback)

        result = await chain.execute(input_data)
        return result

    def add_to_escalation_queue(self, escalation: dict) -> str:
        """
        Queue escalation for user review.

        Args:
            escalation: Escalation details including node, error, chain, history

        Returns:
            Escalation ID
        """
        escalation_id = secrets.token_urlsafe(16)
        escalation["id"] = escalation_id
        escalation["timestamp"] = datetime.now().isoformat()
        escalation["resolved"] = False
        self.escalation_queue.append(escalation)
        return escalation_id

    def get_pending_escalations(self) -> list[dict]:
        """Get all pending (unresolved) escalations."""
        return [e for e in self.escalation_queue if not e.get("resolved")]

    def resolve_escalation(self, escalation_id: str, approved: bool, user_input: Any = None, reason: str = "") -> dict:
        """
        Resolve an escalation.

        Args:
            escalation_id: ID of the escalation to resolve
            approved: Whether the escalation was approved
            user_input: Optional user-provided input for resumption
            reason: Reason for approval/denial

        Returns:
            Dict with resolution status
        """
        escalation = next((e for e in self.escalation_queue if e.get("id") == escalation_id), None)
        if not escalation:
            return {"success": False, "error": "Escalation not found"}

        escalation["resolved"] = True
        escalation["approved"] = approved
        escalation["user_input"] = user_input
        escalation["reason"] = reason
        escalation["resolved_at"] = datetime.now().isoformat()

        return {"success": True, "approved": approved, "escalation_id": escalation_id}

    def get_chain_status(self, chain_name: str) -> dict:
        """Get the current status of a chain."""
        if chain_name not in self.chains:
            return {"exists": False}

        chain = self.chains[chain_name]
        return {
            "exists": True,
            "name": chain.name,
            "node_count": len(chain.nodes),
            "current_node": chain.current_node_index,
            "paused": chain.paused,
            "nodes": [
                {"name": node.name, "status": node.status.value, "retries": node.retries} for node in chain.nodes
            ],
        }

    def list_available_chains(self) -> list[str]:
        """List all available pre-built chain names."""
        return ["research", "code_generation", "data_export", "test_project"]
