#!/usr/bin/env python3
"""
Aetherius v1.3 — Personal AI Assistant with Encrypted Memory

A lightweight, privacy-focused AI assistant powered by Grok API (x.ai).
Features encrypted conversation storage using Fernet cryptography and
personalized context management.

Author: Aetherius Team
License: MIT
"""

import json
import os

# Import logging system
from jarvis.logger import get_logger

# Initialize logger
logger = get_logger(__name__)

# Import Aetherius modules
from jarvis.classes.accounting import AccountingModule
from jarvis.classes.analytics import AnalyticsModule
from jarvis.classes.aura import AURA
from jarvis.classes.backup import BackupSync
from jarvis.classes.briefing import DailyBriefing
from jarvis.classes.clipboard import ClipboardManager
from jarvis.classes.config import ConfigManager
from jarvis.classes.curiosity import CuriosityEngine
from jarvis.classes.dashboard import Dashboard
from jarvis.classes.emaildigest import EmailDigest
from jarvis.classes.feedback import FeedbackLoop
from jarvis.classes.filesearch import FileSearcher
from jarvis.classes.github import GitHubManager
from jarvis.classes.habits import HabitTracker
from jarvis.classes.iot import IoTControl
from jarvis.classes.memorysearch import MemorySearch
from jarvis.classes.monetize import MonetizationModule
from jarvis.classes.monitoring import SystemMonitor
from jarvis.classes.multitask_ui import MultiTaskUIController
from jarvis.classes.music import MusicModule
from jarvis.classes.notes import NotesManager
from jarvis.classes.passwords import PasswordManager
from jarvis.classes.philosophy import PHILOSOPHY_DB_FILE, PhilosophyCorner, philosophy_db
from jarvis.classes.prioritize import PrioritizationFramework
from jarvis.classes.privacy import PrivacyControls
from jarvis.classes.proactive import ProactiveRoutine
from jarvis.classes.profile import ProfileSync
from jarvis.classes.quiz import CodingQuiz
from jarvis.classes.samples import SamplesManager
from jarvis.classes.save_manager import get_save_manager
from jarvis.classes.security import SecureChannel
from jarvis.classes.share import QuickShareModule
from jarvis.classes.summarizer import DocumentSummarizer
from jarvis.classes.tasks import TaskManager
from jarvis.classes.timer import TimerModule
from jarvis.classes.unified_feed import UnifiedFeedAggregator
from jarvis.classes.vision import VisionSystem
from jarvis.classes.voice import VoiceHandler
from jarvis.classes.vpn import VPNModule
from jarvis.classes.weather import WeatherModule
from jarvis.classes.websearch import WebSearcher
from jarvis.handlers import handle_command
from jarvis.utils import ask_grok, get_key

# === OFFLINE MODE TOGGLE ===
OFFLINE_MODE = True  # Toggle this; disables Grok API, email, and X hooks

if OFFLINE_MODE:
    logger.info("Running in Offline Mode: No email/X hooks.")


# Initialize philosophy database file if it doesn't exist
if not os.path.exists(PHILOSOPHY_DB_FILE):
    with open(PHILOSOPHY_DB_FILE, "w") as f:
        json.dump(philosophy_db, f, indent=2)


# === GLOBAL INSTANCES ===
# Get encryption cipher for encrypted modules
from cryptography.fernet import Fernet

cipher = Fernet(get_key())

# Original modules
aura = AURA()
pc = PhilosophyCorner()
sc = SecureChannel(offline_mode=OFFLINE_MODE) if not OFFLINE_MODE else None
quiz = CodingQuiz()
voice = VoiceHandler()
accounting = AccountingModule(offline_mode=OFFLINE_MODE)

# NEW: Productivity modules
tasks = TaskManager(cipher)
notes = NotesManager(cipher)
passwords = PasswordManager(cipher)
clipboard = ClipboardManager(cipher)
timer = TimerModule()

# NEW: Information modules
weather = WeatherModule(offline_mode=OFFLINE_MODE)
habits = HabitTracker(cipher)

# NEW: Search & discovery
filesearch = FileSearcher()
websearch = WebSearcher(offline_mode=OFFLINE_MODE)

# NEW: AI-powered features
from jarvis.utils import load_memory

summarizer = DocumentSummarizer(ask_grok, offline_mode=OFFLINE_MODE)
memory_search = MemorySearch(load_memory)

# NEW: Integrations
email = EmailDigest(ask_grok, offline_mode=OFFLINE_MODE)
github = GitHubManager(offline_mode=OFFLINE_MODE)

# NEW: Daily briefing (requires other modules)
briefing = DailyBriefing(weather, tasks, habits, timer, memory_search, pc)

# NEW: Advanced AI features
proactive = ProactiveRoutine(briefing, tasks, habits)
dashboard = Dashboard(tasks, habits, timer, weather)
iot = IoTControl(offline_mode=OFFLINE_MODE)
vision = VisionSystem(ask_grok, offline_mode=OFFLINE_MODE)
monitor = SystemMonitor()
multitask_ui = MultiTaskUIController(tasks, habits, weather, monitor)

# NEW v2.0: Additional features
vpn = VPNModule(accounting_module=accounting)
feed = UnifiedFeedAggregator()
profile = ProfileSync()
music = MusicModule(aura=aura)
feedback_module = FeedbackLoop()
analytics = AnalyticsModule()
analytics.set_ai_function(ask_grok)  # Enable AI insights
monetize = MonetizationModule()
share = QuickShareModule()
backup = BackupSync()
prioritize = PrioritizationFramework()
curiosity = CuriosityEngine(philosophy_corner=pc, habit_tracker=habits)
samples = SamplesManager()
config_mgr = ConfigManager()
privacy_controls = PrivacyControls()


# === MAIN LOOP ===
if __name__ == "__main__":
    """
    Main interactive loop with voice and text input.
    
    Supports both typed commands and voice commands (wake word: "JARVIS").
    Processes local commands first (philosophy, quiz, help), then sends
    unrecognized messages to Grok API. Saves all data on exit.
    """
    from jarvis.utils import load_memory

    def confirm_recovery(data):
        """Prompt user to confirm crash recovery."""
        print(f"Aetherius: Previous session may have crashed. Found {len(data)} saved items.")
        response = input("Recover previous session? (y/n): ").strip().lower()
        return response == "y"

    save_mgr = get_save_manager()
    recovered = save_mgr.start_with_recovery(confirm_callback=confirm_recovery)
    if recovered:
        logger.info("Session recovered from auto-save")

    user_profile = load_memory()["profile"]
    print(f"AETHERIUS ONLINE for {user_profile['name']}", flush=True)
    if voice.enabled:
        print("🎤 Voice mode available! Say 'JARVIS' to activate.", flush=True)
    print("Type 'voice' to enable voice-only mode, or type commands normally.\n", flush=True)

    voice_mode = False  # Toggle for continuous voice listening

    while True:
        # Voice-only mode (continuous listening)
        if voice_mode:
            command = voice.listen_for_command()
            if command is None:
                continue  # No wake word detected, keep listening
            print(f"You (voice): {command}", flush=True)
        else:
            # Text input mode (with optional voice trigger)
            try:
                command = input("You: ")
            except KeyboardInterrupt:
                print("\nAetherius: Shutting down...", flush=True)
                save_mgr.stop()
                break

        # Check for mode toggles
        if command.lower() == "voice":
            if voice.enabled:
                voice_mode = True
                print("Aetherius: Voice mode activated. Say 'JARVIS' followed by your command.", flush=True)
                print("Aetherius: Say 'JARVIS text mode' to switch back.\n", flush=True)
                continue
            else:
                print("Aetherius: Microphone not available. Voice mode disabled.\n", flush=True)
                continue

        if command.lower() == "text mode":
            voice_mode = False
            print("Aetherius: Text mode activated.\n", flush=True)
            continue

        # Check for exit commands
        if command.lower() in ["exit", "quit", "goodbye"]:
            print("Aetherius: Shutting down...", flush=True)
            # Stop auto-save thread (performs final save + releases lock)
            save_mgr.stop()
            # Persist quiz data
            quiz.save_to_json()
            # Persist philosophy database
            with open(PHILOSOPHY_DB_FILE, "w") as f:
                json.dump(pc.db, f, indent=2)
            # Auto-backup on shutdown
            backup_result = backup.auto_backup_on_shutdown()
            print(f"Aetherius: {backup_result}", flush=True)
            print("Aetherius: Data saved. Goodbye!", flush=True)
            break

        # Process non-empty messages
        if command.strip():
            # Try to handle as local command first (saves API costs)
            response = handle_command(
                command,
                aura,
                pc,
                sc,
                quiz,
                accounting,
                offline_mode=OFFLINE_MODE,
                privacy=privacy_controls,
                tasks=tasks,
                notes=notes,
                passwords=passwords,
                clipboard=clipboard,
                timer=timer,
                weather=weather,
                habits=habits,
                filesearch=filesearch,
                websearch=websearch,
                summarizer=summarizer,
                memory_search=memory_search,
                briefing=briefing,
                email=email,
                github=github,
                proactive=proactive,
                dashboard=dashboard,
                iot=iot,
                vision=vision,
                monitor=monitor,
                multitask_ui=multitask_ui,
                vpn=vpn,
                feed=feed,
                profile=profile,
                music=music,
                feedback=feedback_module,
                analytics=analytics,
                monetize=monetize,
                share=share,
                backup=backup,
                prioritize=prioritize,
                curiosity=curiosity,
                samples=samples,
                config=config_mgr,
            )
            if response:
                # Local command handled (philosophy, quiz, help, etc.)
                print(f"Aetherius: {response}\n", flush=True)
            else:
                # No local command matched - ask Grok AI
                print(f"Aetherius: {ask_grok(command, offline_mode=OFFLINE_MODE)}\n", flush=True)
