"""
AI Workflow Automation with Node-Based Flows.
Async execution with tactical triggers, OODA reasoning, and Guardrails integration.
"""

import os
import json
import asyncio
from typing import Dict, Any, List, Callable, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from .reasoning_manager import OODA_loop, ReasoningContext, RiskLevel

_guardrails_manager = None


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


@dataclass
class WorkflowNode:
    """A node in the workflow graph."""
    node_id: str
    node_type: NodeType
    action: str
    next_nodes: List[str] = field(default_factory=list)
    condition: Optional[str] = None
    data: Dict = field(default_factory=dict)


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
        self.workflows: Dict[str, List[WorkflowNode]] = {}
        self.execution_log: List[Dict] = []
        self.actions = self._register_actions()

    def _safe_eval_condition(self, condition: str, data: Dict) -> bool:
        """Safely evaluate condition without eval() - uses simple key comparisons."""
        try:
            condition = condition.strip()
            if not condition:
                return True
            if '==' in condition:
                parts = condition.split('==', 1)
                left = parts[0].strip().replace('data.get("', '').replace('data["', '').replace('"]', '').replace('")', '').replace("'", '')
                right = parts[1].strip().strip('"').strip("'")
                return str(data.get(left, '')) == right
            if 'in data' in condition:
                key = condition.split()[0].strip('"').strip("'")
                return key in data
            if condition.startswith('data.get('):
                key = condition.split('(')[1].split(')')[0].strip('"').strip("'").split(',')[0]
                return bool(data.get(key))
            return bool(data.get(condition, False))
        except Exception:
            return False

    def _register_actions(self) -> Dict[str, Callable]:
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
    
    def _guardrails_check(self, data: Dict) -> Dict:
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
            "processing_time_ms": result.processing_time_ms
        }
    
    def _guardrails_filter(self, data: Dict) -> Optional[Dict]:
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

    def _get_tactical_advice(self, data: Dict) -> str:
        """Get tactical advice based on trigger."""
        trigger = data.get("trigger", "")
        tactic = self.TACTICAL_TRIGGERS.get(trigger, "ooda_loop")
        return f"Apply {tactic}: {trigger}"

    def ooda_execute(self, query: str, tools: List[str] = None) -> Dict:
        """Execute query with OODA reasoning loop."""
        ctx = ReasoningContext(query=query, tools=tools or list(self.actions.keys()))
        result = OODA_loop(query, tools=ctx.tools, context=ctx)
        return {
            "decision": result.decision,
            "risk": result.orientation.get("risk_level", "low"),
            "hypotheses": result.orientation.get("hypotheses", []),
            "success": result.success
        }

    def create_workflow(self, name: str, steps: List[Dict]) -> str:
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

    async def execute_node(self, node: WorkflowNode, context: Dict) -> Dict:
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

    async def workflow_chain(self, name: str, initial_context: Dict = None) -> List[Dict]:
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

                self.execution_log.append({
                    "workflow": name,
                    "node": node.node_id,
                    "result": result,
                })
            except Exception as e:
                results.append({"node_id": node.node_id, "error": str(e)})
                break

        return results

    def run_workflow(self, name: str, context: Dict = None) -> List[Dict]:
        """Sync wrapper for workflow_chain."""
        return asyncio.run(self.workflow_chain(name, context))

    def get_tactical_trigger(self, event: str) -> Optional[str]:
        """Get tactical response for event trigger."""
        return self.TACTICAL_TRIGGERS.get(event)

    def get_execution_log(self) -> List[Dict]:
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
                "data": {"stage": "prompt"}
            },
            {
                "node_id": "generate",
                "type": "action",
                "action": "ide_generate",
                "next": ["debug"],
                "data": {"stage": "generate"}
            },
            {
                "node_id": "debug",
                "type": "action",
                "action": "ide_debug",
                "next": ["explain"],
                "condition": "enable_debug",
                "data": {"stage": "debug"}
            },
            {
                "node_id": "explain",
                "type": "action",
                "action": "ide_explain",
                "next": ["output"],
                "condition": "enable_explain",
                "data": {"stage": "explain"}
            },
            {
                "node_id": "output",
                "type": "output",
                "action": "log",
                "next": [],
                "data": {"stage": "output"}
            }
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
                "success": True
            }
            self.actions["ide_debug"] = lambda data: {
                "debug_info": ide_chain.dyad.debug(data.get("code", "")).debug_info
            }
            self.actions["ide_explain"] = lambda data: {
                "explanation": ide_chain.dyad.explain(data.get("code", ""))
            }
        else:
            self.actions["ide_generate"] = lambda data: {"code": "", "error": "IDE not available"}
            self.actions["ide_debug"] = lambda data: {"debug_info": {}}
            self.actions["ide_explain"] = lambda data: {"explanation": ""}

    async def run_ide_chain(self, prompt: str, enable_debug: bool = True, enable_explain: bool = True) -> List[Dict]:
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
        
        context = {
            "prompt": prompt,
            "enable_debug": enable_debug,
            "enable_explain": enable_explain
        }
        
        return await self.workflow_chain("ide_chain", context)
