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


def is_persona_enabled() -> bool:
    """Check if warrior-sage persona and tactics are enabled."""
    return PERSONA_ENABLED


def get_ai_style() -> str:
    """Get AI response style based on persona setting."""
    return "warrior-sage" if PERSONA_ENABLED else "assistant"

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
