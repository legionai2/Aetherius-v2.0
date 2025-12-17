"""
Aetherius IDE Integration Module
AI-powered code generation and development assistance.
Feature flag: AETHERIUS_DYAD_ENABLED
"""

import os

DYAD_ENABLED = os.getenv("AETHERIUS_DYAD_ENABLED", "false").lower() == "true"
EXPERIMENTAL = os.getenv("AETHERIUS_EXPERIMENTAL", "false").lower() == "true"

from .dyad_bridge import DyadBridge
from .ide_chain import CodeGenResult, IDEChain

__all__ = ["IDEChain", "DyadBridge", "CodeGenResult", "DYAD_ENABLED", "EXPERIMENTAL"]
