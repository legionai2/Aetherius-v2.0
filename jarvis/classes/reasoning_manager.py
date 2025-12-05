"""
Reasoning Manager for Aetherius v2.0 - OODA-based decision framework.
Implements structured reasoning with observe/orient/decide/act loops.
Privacy-first, offline-capable, no external dependencies.
"""

import time
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum


class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class ReasoningContext:
    """Context for reasoning operations."""
    query: str
    tools: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    history: List[Dict] = field(default_factory=list)
    hypotheses: List[str] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.LOW


@dataclass
class OODAResult:
    """Result of OODA loop execution."""
    observation: str
    orientation: Dict[str, Any]
    decision: str
    action: Optional[str] = None
    success: bool = True
    retries: int = 0
    timestamp: float = field(default_factory=time.time)


def assess_risk(action: str, context: ReasoningContext) -> RiskLevel:
    """Assess risk level for an action (Rule 2)."""
    critical_patterns = ['drop database', 'rm -rf', 'format disk', 'shutdown system', 'wipe system']
    high_risk_keywords = ['delete', 'drop', 'remove', 'wipe', 'destroy']
    medium_risk_keywords = ['modify', 'update', 'change', 'overwrite']
    
    action_lower = action.lower()
    for pattern in critical_patterns:
        if pattern in action_lower:
            return RiskLevel.CRITICAL
    for kw in high_risk_keywords:
        if kw in action_lower:
            return RiskLevel.HIGH
    for kw in medium_risk_keywords:
        if kw in action_lower:
            return RiskLevel.MEDIUM
    return RiskLevel.LOW


def generate_hypotheses(observation: str, context: ReasoningContext) -> List[str]:
    """Generate hypotheses for abductive reasoning (Rule 3)."""
    hypotheses = []
    if 'error' in observation.lower():
        hypotheses.append("Configuration issue - check environment")
        hypotheses.append("Missing dependency or permission")
        hypotheses.append("Network/API failure (if online)")
    if 'not found' in observation.lower():
        hypotheses.append("Path or resource does not exist")
        hypotheses.append("Typo in identifier")
    if not hypotheses:
        hypotheses.append("Standard operation - proceed normally")
    return hypotheses


def check_dependencies(action: str, context: ReasoningContext) -> tuple[bool, str]:
    """Check logical dependencies and constraints (Rule 1)."""
    for constraint in context.constraints:
        if constraint.lower() in action.lower():
            return False, f"Blocked by constraint: {constraint}"
    return True, "Dependencies satisfied"


def OODA_loop(
    query: str,
    tools: Optional[List[str]] = None,
    context: Optional[ReasoningContext] = None,
    max_retries: int = 3,
    action_fn: Optional[Callable] = None
) -> OODAResult:
    """
    Execute OODA (Observe-Orient-Decide-Act) reasoning loop.
    
    Args:
        query: User query or task description
        tools: Available tools/functions
        context: Optional reasoning context
        max_retries: Maximum retry attempts for transient errors
        action_fn: Optional action function to execute
    
    Returns:
        OODAResult with observation, orientation, decision, and action
    """
    ctx = context or ReasoningContext(query=query, tools=tools or [])
    retries = 0
    
    observation = f"Query received: {query}"
    if ctx.history:
        observation += f" | History: {len(ctx.history)} items"
    
    hypotheses = generate_hypotheses(observation, ctx)
    risk = assess_risk(query, ctx)
    deps_ok, deps_msg = check_dependencies(query, ctx)
    
    orientation = {
        "hypotheses": hypotheses,
        "risk_level": risk.value,
        "dependencies": deps_msg,
        "tools_available": ctx.tools,
        "constraints": ctx.constraints
    }
    
    if not deps_ok:
        return OODAResult(
            observation=observation,
            orientation=orientation,
            decision="BLOCKED",
            action=None,
            success=False
        )
    
    if risk == RiskLevel.CRITICAL:
        decision = "DEFER - Critical risk, requires user confirmation"
    elif risk == RiskLevel.HIGH:
        decision = "CAUTION - High risk, proceed with validation"
    else:
        decision = "PROCEED - Low/medium risk, execute action"
    
    action_result = None
    if action_fn and "PROCEED" in decision:
        while retries < max_retries:
            try:
                action_result = action_fn(query, ctx)
                break
            except Exception as e:
                retries += 1
                if "try again" in str(e).lower() and retries < max_retries:
                    continue
                action_result = f"Error after {retries} retries: {e}"
                break
    
    return OODAResult(
        observation=observation,
        orientation=orientation,
        decision=decision,
        action=action_result,
        success=action_result is not None or action_fn is None,
        retries=retries
    )


def meta_prompt_refine(prompt: str, context: Optional[Dict] = None) -> str:
    """
    Refine a prompt using meta-prompting techniques (Rule 6, 7).
    Adds precision, grounding, and completeness checks.
    """
    refinements = []
    
    if len(prompt) < 20:
        refinements.append("Be more specific about the task")
    
    keywords = ['analyze', 'create', 'find', 'explain', 'compare']
    has_action = any(kw in prompt.lower() for kw in keywords)
    if not has_action:
        refinements.append("Clarify the desired action")
    
    if context:
        if context.get('constraints'):
            refinements.append(f"Consider constraints: {context['constraints']}")
        if context.get('preferences'):
            refinements.append(f"Apply preferences: {context['preferences']}")
    
    if refinements:
        refined = f"{prompt}\n\n[Meta-refinements: {'; '.join(refinements)}]"
        return refined
    return prompt


def validate_completeness(result: OODAResult, requirements: List[str]) -> tuple[bool, List[str]]:
    """Check if result meets all requirements (Rule 7)."""
    missing = []
    for req in requirements:
        if req.lower() not in str(result.action or '').lower():
            if req.lower() not in result.decision.lower():
                missing.append(req)
    return len(missing) == 0, missing
