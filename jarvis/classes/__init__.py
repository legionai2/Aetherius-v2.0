"""
JARVIS class modules: core functionality classes.
"""

from .accounting import AccountingModule
from .aura import AURA
from .briefing import DailyBriefing
from .clipboard import ClipboardManager
from .dev_tools import CodeAssistant
from .emaildigest import EmailDigest
from .filesearch import FileSearcher
from .github import GitHubManager
from .habits import HabitTracker
from .knowledge import KnowledgeManager
from .memorysearch import MemorySearch
from .notes import NotesManager
from .passwords import PasswordManager
from .philosophy import PhilosophyCorner
from .quiz import CodingQuiz
from .security import SecureChannel
from .summarizer import DocumentSummarizer
from .tasks import TaskManager
from .timer import TimerModule
from .voice import VoiceHandler
from .weather import WeatherModule
from .websearch import WebSearcher
from .workflow import WorkflowEngine

__all__ = [
    "AURA",
    "PhilosophyCorner",
    "SecureChannel",
    "CodingQuiz",
    "VoiceHandler",
    "AccountingModule",
    "TaskManager",
    "NotesManager",
    "PasswordManager",
    "ClipboardManager",
    "TimerModule",
    "WeatherModule",
    "HabitTracker",
    "FileSearcher",
    "WebSearcher",
    "DocumentSummarizer",
    "MemorySearch",
    "DailyBriefing",
    "EmailDigest",
    "GitHubManager",
    "CodeAssistant",
    "WorkflowEngine",
    "KnowledgeManager",
]
