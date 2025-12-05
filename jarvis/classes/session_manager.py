"""
Session Manager for Aetherius v2.0 - Persistent encrypted memory.
Stores chat history, projects, and state across sessions.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from ..encryption_lib import encrypt, decrypt, refresh_key

PERSIST_ENABLED = os.getenv("AETHERIUS_PERSIST", "1") == "1"
SESSION_DIR = Path(os.getenv("AETHERIUS_SESSION_DIR", ".aetherius/sessions"))


def get_session_path(session_id: str = "default") -> Path:
    """Get path for session file."""
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    return SESSION_DIR / f"{session_id}.enc"


def save_session(
    data: Dict[str, Any],
    session_id: str = "default",
    force: bool = False
) -> bool:
    """
    Save session state with encryption.
    
    Args:
        data: Session data (chat history, projects, settings)
        session_id: Session identifier
        force: Save even if AETHERIUS_PERSIST is disabled
    
    Returns:
        True if saved successfully
    """
    if not PERSIST_ENABLED and not force:
        return False
    
    try:
        refresh_key()
        data["_saved_at"] = datetime.now().isoformat()
        json_bytes = json.dumps(data).encode("utf-8")
        enc_data = encrypt(json_bytes)
        get_session_path(session_id).write_bytes(enc_data)
        return True
    except Exception:
        return False


def load_session(session_id: str = "default") -> Optional[Dict[str, Any]]:
    """
    Load session state with decryption.
    
    Args:
        session_id: Session identifier
    
    Returns:
        Session data or None if not found/failed
    """
    path = get_session_path(session_id)
    if not path.exists():
        return None
    
    try:
        refresh_key()
        enc_data = path.read_bytes()
        json_bytes = decrypt(enc_data)
        return json.loads(json_bytes.decode("utf-8"))
    except Exception:
        return None


def clear_session(session_id: str = "default") -> bool:
    """Delete a session file."""
    path = get_session_path(session_id)
    if path.exists():
        path.unlink()
        return True
    return False


def list_sessions() -> list:
    """List all available sessions."""
    if not SESSION_DIR.exists():
        return []
    return [f.stem for f in SESSION_DIR.glob("*.enc")]
