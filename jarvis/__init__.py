"""
JARVIS - Personal AI Assistant with Encrypted Memory

A modular AI assistant powered by Grok API with encrypted storage,
voice commands, philosophy guidance, and comprehensive features.
"""

__version__ = "2.0.0"
__author__ = "Aetherius Team"
MIN_COMPAT_VERSION = "1.5.0"  # Minimum compatible version for forks

from .classes.aura import AURA
from .classes.philosophy import PhilosophyCorner
from .classes.security import SecureChannel
from .classes.quiz import CodingQuiz
from .classes.voice import VoiceHandler
from .classes.accounting import AccountingModule
from .classes.vpn import VPNModule
from .classes.unified_feed import UnifiedFeedAggregator
from .classes.profile import ProfileSync
from .classes.music import MusicModule
from .classes.feedback import FeedbackLoop
from .classes.analytics import AnalyticsModule
from .classes.monetize import MonetizationModule
from .classes.share import QuickShareModule
from .classes.backup import BackupSync
from .classes.prioritize import PrioritizationFramework
from .classes.curiosity import CuriosityEngine
from .handlers import handle_command, handle_philosophy_command
from .utils import ask_grok, load_memory, save_memory

__all__ = [
    "AURA",
    "PhilosophyCorner",
    "SecureChannel",
    "CodingQuiz",
    "VoiceHandler",
    "AccountingModule",
    "VPNModule",
    "UnifiedFeedAggregator",
    "ProfileSync",
    "MusicModule",
    "FeedbackLoop",
    "AnalyticsModule",
    "MonetizationModule",
    "QuickShareModule",
    "BackupSync",
    "PrioritizationFramework",
    "CuriosityEngine",
    "handle_command",
    "handle_philosophy_command",
    "ask_grok",
    "load_memory",
    "save_memory",
]
