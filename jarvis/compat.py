"""
Backward compatibility layer for Aetherius v2.0+

Provides:
- Feature flags for experimental features
- Deprecation warnings with grace periods
- Shims for v1.x API compatibility
- Persona toggle for complexity reduction
"""

import os
import warnings
from functools import wraps

COMPAT_MODE = os.getenv("AETHERIUS_COMPAT_MODE", "0") == "1"
ENABLE_EXPERIMENTAL = os.getenv("AETHERIUS_EXPERIMENTAL", "0") == "1"
DEBUG_MODE = os.getenv("AETHERIUS_DEBUG", "0") == "1"
PERSONA_ENABLED = os.getenv("AETHERIUS_PERSONA", "true").lower() == "true"

FHE_ENABLED = os.getenv("AETHERIUS_FHE_ENABLED", "false").lower() == "true"
PRIVACY_STRICT = os.getenv("AETHERIUS_PRIVACY_STRICT", "false").lower() == "true"

TRACK = os.getenv("AETHERIUS_TRACK", "personal").lower()
VALID_TRACKS = ("personal", "enterprise")

# Optional dependency flags (fallback to stdlib when disabled)
USE_CHROMADB = os.getenv("AETHERIUS_USE_CHROMADB", "true").lower() == "true"
USE_OLLAMA = os.getenv("AETHERIUS_USE_OLLAMA", "false").lower() == "true"
USE_GITHUB = os.getenv("AETHERIUS_USE_GITHUB", "true").lower() == "true"

# Check if optional deps are actually available
def _check_optional_dep(name: str) -> bool:
    """Check if an optional dependency is installed."""
    try:
        __import__(name)
        return True
    except ImportError:
        return False

CHROMADB_AVAILABLE = _check_optional_dep("chromadb")
OLLAMA_AVAILABLE = _check_optional_dep("ollama")
GITHUB_AVAILABLE = _check_optional_dep("github")


def use_chromadb() -> bool:
    """Check if ChromaDB should be used (flag enabled + available)."""
    return USE_CHROMADB and CHROMADB_AVAILABLE


def use_sqlite_fallback() -> bool:
    """Check if SQLite fallback should be used for vector search."""
    return not use_chromadb()


def is_persona_enabled() -> bool:
    """Check if warrior-sage persona and tactics are enabled."""
    return PERSONA_ENABLED


def get_ai_style() -> str:
    """Get AI response style based on persona setting."""
    return "warrior-sage" if PERSONA_ENABLED else "assistant"


def get_track() -> str:
    """Get current track (personal or enterprise)."""
    return TRACK if TRACK in VALID_TRACKS else "personal"


def is_enterprise() -> bool:
    """Check if running in enterprise track."""
    return get_track() == "enterprise"


def is_personal() -> bool:
    """Check if running in personal track (default)."""
    return get_track() == "personal"


def get_track_features() -> dict:
    """Get feature flags for current track."""
    base = {"encryption": True, "tools": True, "offline_ai": True}
    if is_enterprise():
        return {**base, "rbac": True, "audit_full": True, "saas": True, "teams": True}
    return {**base, "single_user": True, "audit_basic": True}

DEPRECATED_FUNCTIONS = {
    "get_ai_response": ("query_ai", "3.0.0"),
    "old_storage_format": ("storage.save", "3.0.0"),
    "jarvis_memory": ("aetherius_memory", "3.0.0"),
}


def deprecated(replacement: str, removal_version: str):
    """Decorator to mark functions as deprecated with grace period."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            warnings.warn(
                f"{func.__name__}() is deprecated, use {replacement}() instead. "
                f"Will be removed in v{removal_version}.",
                DeprecationWarning,
                stacklevel=2
            )
            return func(*args, **kwargs)
        return wrapper
    return decorator


def feature_flag(flag_name: str, default: bool = False):
    """Check if a feature flag is enabled via environment variable."""
    env_key = f"AETHERIUS_{flag_name.upper()}"
    return os.getenv(env_key, str(default).lower()) == "true"


def check_compat_version(required: str, current: str) -> bool:
    """Check if current version meets minimum compatibility requirement."""
    def parse_version(v):
        return tuple(int(x) for x in v.split(".")[:3])
    return parse_version(current) >= parse_version(required)


@deprecated("query_ai", "3.0.0")
def get_ai_response(prompt: str, context: dict | None = None) -> str:
    """Legacy function - use query_ai() instead."""
    from .utils import ask_grok
    return ask_grok(prompt)


def query_ai(prompt: str, context: dict | None = None) -> str:
    """Modern AI query interface (v2.0+)."""
    from .utils import ask_grok
    return ask_grok(prompt)
