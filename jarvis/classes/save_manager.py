"""
Auto-Save Manager with background threading, Fernet encryption, and recovery.
Saves notes, workflows, and code progress at configurable intervals.
Supports crash recovery via backup rotation and lock file detection.
"""

import os
import json
import threading
import atexit
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, Callable, Tuple
from cryptography.fernet import Fernet
from ..logger import get_logger, ooda_retry

logger = get_logger(__name__)

AUTO_SAVE_ENABLED = os.getenv("AETHERIUS_AUTO_SAVE", "1") == "1"
AUTO_SAVE_INTERVAL = int(os.getenv("AETHERIUS_AUTO_SAVE_INTERVAL", "300"))
BACKUP_COUNT = int(os.getenv("AETHERIUS_BACKUP_COUNT", "3"))
DATA_DIR = Path(os.getenv("AETHERIUS_DATA_DIR", "data"))
SAVE_FILE = DATA_DIR / "autosave.enc"
LOCK_FILE = DATA_DIR / ".autosave.lock"
BACKUP_EXT = ".autosave"


def _get_save_key(existing_data: bytes = None) -> bytes:
    """Get or create Fernet key for encrypted saves (via KeyManager)."""
    from .key_manager import key_get_or_create, key_needs_rotation, key_rotate
    key = key_get_or_create()
    if key_needs_rotation() and existing_data:
        key, re_encrypted = key_rotate(existing_data)
        if re_encrypted:
            SAVE_FILE.write_bytes(re_encrypted)
    elif key_needs_rotation():
        key, _ = key_rotate()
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
        existing = SAVE_FILE.read_bytes() if SAVE_FILE.exists() else None
        self._fernet = Fernet(_get_save_key(existing))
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
        self._release_lock()
        logger.info("Auto-save stopped")
    
    def _run_loop(self):
        """Background loop - saves every interval seconds."""
        while not self._stop_event.wait(timeout=self.interval):
            if self._dirty:
                self._save_now()
    
    @ooda_retry(max_attempts=3, delay=1.0, fallback=False)
    def _save_now(self) -> bool:
        """Encrypt and write data to disk with backup rotation."""
        with self._lock:
            if not self._dirty and SAVE_FILE.exists():
                return True
            try:
                self._create_backup()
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
    
    def _create_backup(self):
        """Rotate backups and create new one (OODA: Orient→Decide)."""
        if not SAVE_FILE.exists():
            return
        for i in range(BACKUP_COUNT - 1, 0, -1):
            old = DATA_DIR / f"{BACKUP_EXT}.{i}"
            new = DATA_DIR / f"{BACKUP_EXT}.{i + 1}"
            if old.exists():
                if new.exists():
                    new.unlink()
                old.rename(new)
        backup_1 = DATA_DIR / f"{BACKUP_EXT}.1"
        try:
            backup_1.write_bytes(SAVE_FILE.read_bytes())
            logger.debug("Backup created")
        except Exception as e:
            logger.warning(f"Backup creation failed: {e}")
    
    def _acquire_lock(self):
        """Create lock file to detect crashes."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        LOCK_FILE.write_text(datetime.now().isoformat())
        atexit.register(self._release_lock)
    
    def _release_lock(self):
        """Remove lock file on clean shutdown."""
        if LOCK_FILE.exists():
            LOCK_FILE.unlink()
    
    def check_recovery(self) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """Check if recovery is needed (OODA: Observe)."""
        if LOCK_FILE.exists():
            lock_time = LOCK_FILE.read_text().strip()
            logger.warning(f"Crash detected! Last session: {lock_time}")
            for i in range(1, BACKUP_COUNT + 1):
                backup = DATA_DIR / f"{BACKUP_EXT}.{i}"
                if backup.exists():
                    try:
                        encrypted = backup.read_bytes()
                        decrypted = self._fernet.decrypt(encrypted)
                        data = json.loads(decrypted.decode())
                        return True, data
                    except Exception:
                        continue
        return False, None
    
    def recover(self, data: Dict[str, Any]) -> bool:
        """Recover from backup data (OODA: Act)."""
        with self._lock:
            self._data = data
            self._dirty = True
        self._release_lock()
        self._cleanup_backups()
        logger.info(f"Recovered {len(data)} items from backup")
        return self.force_save()
    
    def _cleanup_backups(self):
        """Remove old backups after successful recovery."""
        for i in range(1, BACKUP_COUNT + 1):
            backup = DATA_DIR / f"{BACKUP_EXT}.{i}"
            if backup.exists():
                backup.unlink()
        logger.debug("Old backups cleaned up")
    
    def start_with_recovery(self, confirm_callback: Optional[Callable[[Dict], bool]] = None) -> bool:
        """Start auto-save with optional recovery (OODA full cycle)."""
        needs_recovery, backup_data = self.check_recovery()
        if needs_recovery and backup_data:
            if confirm_callback is None or confirm_callback(backup_data):
                self.recover(backup_data)
            else:
                self._release_lock()
                self._cleanup_backups()
                logger.info("Recovery declined by user")
        self._acquire_lock()
        self._create_backup()
        self.start()
        return needs_recovery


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
