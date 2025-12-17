"""Shortcuts module - Simplified commands, aliases, and quick-start for Aetherius v2.0."""

import json
import logging
import os
import tempfile
from datetime import datetime

logger = logging.getLogger(__name__)
_TEMP_DIR = tempfile.gettempdir()
USAGE_LOG = os.path.join(_TEMP_DIR, "aetherius_usage.json")
FIRST_RUN_FLAG = os.path.join(_TEMP_DIR, ".aetherius_welcomed")
SIMPLE_MODE = os.getenv("AETHERIUS_SIMPLE_MODE", "true").lower() == "true"

ALIASES = {
    "q": "quote",
    "qu": "quote",
    "stoic": "quote",
    "p": "prompt",
    "ritual": "prompt",
    "t": "tasks",
    "todo": "tasks",
    "n": "notes",
    "note": "notes",
    "w": "weather",
    "wx": "weather",
    "h": "help",
    "?": "help",
    "pool": "pool",
    "sim": "sim",
    "walk": "walkthrough",
    "tutorial": "walkthrough",
}

CORE_COMMANDS = ["quote", "prompt", "tasks", "notes", "weather", "help", "pool", "walkthrough"]
ADVANCED_COMMANDS = ["passwords", "habits", "filesearch", "backup", "briefing", "github", "iot", "vision"]

QUICK_HELP_SIMPLE = """Aetherius Quick Commands:
  q/quote  - Stoic wisdom
  p/prompt - Daily reflection
  t/tasks  - Task manager
  n/notes  - Notes manager
  w/weather - Weather check
  walk     - Interactive tutorial
  
Set AETHERIUS_SIMPLE_MODE=false for advanced features."""

QUICK_HELP_FULL = """Aetherius Quick Commands:
  q/quote  - Stoic wisdom
  p/prompt - Daily reflection
  t/tasks  - Task manager
  n/notes  - Notes manager
  w/weather - Weather check
  pool <x> - Multi-LLM query
  sim <x>  - Persona reflection
  walk     - Interactive tutorial
  help     - Full command list"""

WALKTHROUGH_STEPS = [
    ("Welcome", "Aetherius is your AI assistant. Let's explore core features."),
    ("Quotes", "Try 'q' or 'quote' for wisdom. Example: 'q discipline'"),
    ("Tasks", "Try 't add Buy groceries' to create a task, 't list' to view."),
    ("Notes", "Try 'n add My idea' to save, 'n list' to view all."),
    ("AI Chat", "Just type naturally—I'll respond with focused insight."),
    ("Done", "You're ready. Type 'help' anytime. Disable simple mode for more features."),
]

BEGINNER_GUIDES = {
    "tasks": "Task Guide: 't add <task>' creates, 't done <id>' completes, 't list' shows all.",
    "notes": "Notes Guide: 'n add <text>' saves, 'n search <term>' finds, 'n list' shows all.",
    "weather": "Weather Guide: 'w' shows current weather, 'w <city>' for specific location.",
    "quote": "Quote Guide: 'q' for random wisdom, 'q <theme>' for themed (discipline, control, action).",
}

ADVANCED_HIDDEN_IN_SIMPLE = ["ooda", "tactics", "pool", "sim", "briefing", "vision", "iot"]


def log_usage(command: str):
    """Log command usage for metrics (lightweight, no PII)."""
    try:
        data = {}
        if os.path.exists(USAGE_LOG):
            with open(USAGE_LOG) as f:
                data = json.load(f)
        cmd = command.split()[0].lower() if command else "empty"
        data[cmd] = data.get(cmd, 0) + 1
        data["_last"] = datetime.now().isoformat()
        with open(USAGE_LOG, "w") as f:
            json.dump(data, f)
    except Exception:
        pass


def expand_alias(command: str) -> str:
    """Expand command alias to full command."""
    if not command:
        return command
    parts = command.strip().split(maxsplit=1)
    first = parts[0].lower()
    if first in ALIASES:
        expanded = ALIASES[first]
        return f"{expanded} {parts[1]}" if len(parts) > 1 else expanded
    return command


def is_simple_mode() -> bool:
    """Check if simple mode is enabled."""
    return SIMPLE_MODE


def get_visible_commands() -> list:
    """Get commands visible based on mode."""
    return CORE_COMMANDS if SIMPLE_MODE else CORE_COMMANDS + ADVANCED_COMMANDS


def get_quick_help() -> str:
    """Get appropriate help based on mode."""
    return QUICK_HELP_SIMPLE if SIMPLE_MODE else f"{QUICK_HELP_FULL}\n\nAdvanced: {', '.join(ADVANCED_COMMANDS)}"


def get_beginner_guide(topic: str) -> str | None:
    """Get beginner guide for a topic (simple mode only)."""
    if not SIMPLE_MODE:
        return None
    return BEGINNER_GUIDES.get(topic.lower())


def is_command_hidden(cmd: str) -> bool:
    """Check if command is hidden in simple mode."""
    return SIMPLE_MODE and cmd.lower() in ADVANCED_HIDDEN_IN_SIMPLE


def check_first_run() -> str | None:
    """Check if first run and return welcome message."""
    if not os.path.exists(FIRST_RUN_FLAG):
        try:
            with open(FIRST_RUN_FLAG, "w") as f:
                f.write("welcomed")
            return f"Welcome to Aetherius!\n\n{get_quick_help()}\n\nType 'walk' for a quick tutorial."
        except Exception:
            pass
    return None


def handle_shortcut(command: str) -> str | None:
    """Handle shortcut commands. Returns response or None to pass through."""
    cmd = command.strip().lower()
    log_usage(cmd)

    if cmd in ["help", "h", "?"]:
        return get_quick_help()

    if cmd in ["walk", "walkthrough", "tutorial"]:
        return "\n".join([f"{i + 1}. {s[0]}: {s[1]}" for i, s in enumerate(WALKTHROUGH_STEPS)])

    if cmd.startswith("pool "):
        if SIMPLE_MODE:
            return "Pool is an advanced feature. Set AETHERIUS_SIMPLE_MODE=false to enable."
        prompt = command[5:].strip()
        if prompt:
            try:
                from jarvis.classes.llm_pooler import pool_llms

                result = pool_llms(prompt, providers=["grok"])
                if result.get("top_response", {}).get("response"):
                    return f"[Pool] {result['top_response']['response'][:300]}..."
                return "[Pool] No response received."
            except Exception as e:
                return f"[Pool] Error: {e}"
        return "[Pool] Usage: pool <your prompt>"

    if cmd.startswith("sim "):
        if SIMPLE_MODE:
            return "Sim is an advanced feature. Set AETHERIUS_SIMPLE_MODE=false to enable."
        idea = command[4:].strip()
        if idea:
            try:
                from jarvis.classes.philosophy import PhilosophyCorner

                pc = PhilosophyCorner()
                q = pc.get_fusion_quote()
                return f"[Sim] On '{idea}':\n{q['quote']}"
            except Exception:
                return f"[Sim] Reflect on '{idea}' with discipline and clarity."
        return "[Sim] Usage: sim <idea to contemplate>"

    if cmd in ["tactics", "tac", "ooda"]:
        if SIMPLE_MODE:
            return "Tactics is an advanced feature. Set AETHERIUS_SIMPLE_MODE=false to enable."
        from jarvis.compat import is_persona_enabled

        if not is_persona_enabled():
            return "Tactics disabled. Set AETHERIUS_PERSONA=true to enable warrior-sage mode."
        try:
            from jarvis.classes.philosophy import PhilosophyCorner

            pc = PhilosophyCorner()
            q = pc.get_tactical_quote()
            return f"🎯 {q['quote']}"
        except Exception:
            return "🎯 OODA: Observe, Orient, Decide, Act."

    if cmd.startswith("guide "):
        topic = cmd[6:].strip()
        guide = get_beginner_guide(topic)
        if guide:
            return guide
        return f"No guide for '{topic}'. Try: guide tasks, guide notes, guide weather, guide quote"

    if cmd == "guide":
        return "Available guides: tasks, notes, weather, quote\nUsage: guide <topic>"

    return None


def graceful_error(error: str) -> str:
    """Return user-friendly error message."""
    if "timeout" in error.lower():
        return "Request timed out. Try again or use offline commands (quote, tasks)."
    if "api" in error.lower() or "key" in error.lower():
        return "Service unavailable. Try offline commands or check configuration."
    if "not found" in error.lower():
        return "Command not recognized. Type 'help' for available commands."
    return "Something went wrong. Try 'help' for guidance."
