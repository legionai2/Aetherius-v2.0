"""
JARVIS class modules: core functionality classes.
"""

from .aura import AURA
from .philosophy import PhilosophyCorner
from .security import SecureChannel
from .quiz import CodingQuiz
from .voice import VoiceHandler
from .accounting import AccountingModule
from .tasks import TaskManager
from .notes import NotesManager
from .passwords import PasswordManager
from .clipboard import ClipboardManager
from .timer import TimerModule
from .weather import WeatherModule
from .habits import HabitTracker
from .filesearch import FileSearcher
from .websearch import WebSearcher
from .summarizer import DocumentSummarizer
from .memorysearch import MemorySearch
from .briefing import DailyBriefing
from .emaildigest import EmailDigest
from .github import GitHubManager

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
]
