"""
Auto-Save Manager with background threading and Fernet encryption.
Saves notes, workflows, and code progress at configurable intervals.
"""

import os
import json
import threading
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, Callable
from cryptography.fernet import Fernet
from ..logger import get_logger, ooda_retry

logger = get_logger(__name__)

AUTO_SAVE_ENABLED = os.getenv("AETHERIUS_AUTO_SAVE", "1") == "1"
AUTO_SAVE_INTERVAL = int(os.getenv("AETHERIUS_AUTO_SAVE_INTERVAL", "300"))
DATA_DIR = Path(os.getenv("AETHERIUS_DATA_DIR", "data"))
SAVE_FILE = DATA_DIR / "autosave.enc"


def _get_save_key() -> bytes:
    """Get or create Fernet key for encrypted saves."""
    key_file = DATA_DIR / ".save_key"
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if key_file.exists():
        return key_file.read_bytes()
    key = Fernet.generate_key()
    key_file.write_bytes(key)
    os.chmod(key_file, 0o600)
    return key


class SaveManager:
    """Thread-safe auto-save manager with encrypted storage."""
    
    def __init__(self, interval: int = AUTO_SAVE_INTERVAL, enabled: bool = AUTO_SAVE_ENABLED):
        self.interval = interval
        self.enabled = enabled
        self._data: Dict[str, Any] = {}
        self._dirty = False
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._fernet = Fernet(_get_save_key())
        self._callbacks: list[Callable] = []
        self._load_existing()
    
    def _load_existing(self):
        """Load existing save file if present."""
        if SAVE_FILE.exists():
            try:
                encrypted = SAVE_FILE.read_bytes()
                decrypted = self._fernet.decrypt(encrypted)
                self._data = json.loads(decrypted.decode())
                logger.info(f"Loaded {len(self._data)} saved items")
            except Exception as e:
                logger.warning(f"Could not load save file: {e}")
                self._data = {}
    
    def start(self):
        """Start background auto-save thread."""
        if not self.enabled or self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True, name="AutoSave")
        self._thread.start()
        logger.info(f"Auto-save started (interval: {self.interval}s)")
    
    def stop(self):
        """Stop auto-save thread and perform final save."""
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)
        self._save_now()
        logger.info("Auto-save stopped")
    
    def _run_loop(self):
        """Background loop - saves every interval seconds."""
        while not self._stop_event.wait(timeout=self.interval):
            if self._dirty:
                self._save_now()
    
    @ooda_retry(max_attempts=3, delay=1.0, fallback=False)
    def _save_now(self) -> bool:
        """Encrypt and write data to disk."""
        with self._lock:
            if not self._dirty and SAVE_FILE.exists():
                return True
            try:
                self._data["_saved_at"] = datetime.now().isoformat()
                payload = json.dumps(self._data).encode()
                encrypted = self._fernet.encrypt(payload)
                DATA_DIR.mkdir(parents=True, exist_ok=True)
                SAVE_FILE.write_bytes(encrypted)
                self._dirty = False
                for cb in self._callbacks:
                    try:
                        cb(self._data)
                    except Exception:
                        pass
                logger.debug(f"Auto-saved {len(self._data)} items")
                return True
            except Exception as e:
                logger.error(f"Save failed: {e}")
                return False
    
    def set(self, key: str, value: Any):
        """Set a value (marks dirty for next save)."""
        with self._lock:
            self._data[key] = value
            self._dirty = True
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a saved value."""
        with self._lock:
            return self._data.get(key, default)
    
    def delete(self, key: str):
        """Delete a saved key."""
        with self._lock:
            if key in self._data:
                del self._data[key]
                self._dirty = True
    
    def get_all(self) -> Dict[str, Any]:
        """Get all saved data (copy)."""
        with self._lock:
            return dict(self._data)
    
    def force_save(self) -> bool:
        """Force immediate save (OODA: Decide→Act)."""
        self._dirty = True
        return self._save_now()
    
    def on_save(self, callback: Callable):
        """Register callback to run after each save."""
        self._callbacks.append(callback)
    
    def is_running(self) -> bool:
        """Check if auto-save thread is running."""
        return self._thread is not None and self._thread.is_alive()


_manager: Optional[SaveManager] = None


def get_save_manager() -> SaveManager:
    """Get singleton SaveManager instance."""
    global _manager
    if _manager is None:
        _manager = SaveManager()
    return _manager


def auto_save(key: str, value: Any):
    """Quick helper to save a value."""
    get_save_manager().set(key, value)


def auto_load(key: str, default: Any = None) -> Any:
    """Quick helper to load a value."""
    return get_save_manager().get(key, default)
