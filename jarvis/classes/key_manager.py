"""
Encryption Key Manager for Aetherius v2.3.
Provides secure key generation, storage, rotation, and loading.
Thread-safe for multiprocessing/threading environments.
Supports PBKDF2 password-derived keys (OWASP 2023 compliant).
"""

import os
import base64
import threading
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from ..logger import get_logger

logger = get_logger(__name__)

PBKDF2_ITERATIONS = 600_000
SALT_LENGTH = 32
PASSWORD_DERIVED_KEYS_ENABLED = os.getenv("AETHERIUS_PASSWORD_DERIVED_KEYS", "false").lower() == "true"

DATA_DIR = Path(os.getenv("AETHERIUS_DATA_DIR", "data"))
KEY_FILE = DATA_DIR / ".master_key"
KEY_BACKUP = DATA_DIR / ".master_key.bak"
KEY_META = DATA_DIR / ".key_meta"

ROTATE_SCHEDULE = os.getenv("AETHERIUS_KEY_ROTATE", "never").lower()
VALID_SCHEDULES = ("never", "daily", "weekly", "monthly", "yearly")

_key_lock = threading.RLock()
_cached_key: Optional[bytes] = None


def key_generate() -> bytes:
    """Generate a new Fernet encryption key."""
    return Fernet.generate_key()


def key_store(key: bytes, path: Optional[Path] = None) -> bool:
    """Store key with secure file permissions (0o600)."""
    target = path or KEY_FILE
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(key)
        os.chmod(target, 0o600)
        logger.info(f"Key stored at {target} with 0o600 permissions")
        return True
    except Exception as e:
        logger.error(f"Failed to store key: {e}")
        return False


def key_load(path: Optional[Path] = None) -> Optional[bytes]:
    """Load key from file (thread-safe with caching). Uses RLock for re-entrant safety."""
    global _cached_key
    target = path or KEY_FILE
    
    with _key_lock:
        if _cached_key is not None and path is None:
            return _cached_key
        
        if not target.exists():
            return None
        
        try:
            key = target.read_bytes()
            if path is None:
                _cached_key = key
            return key
        except Exception as e:
            logger.error(f"Failed to load key: {e}")
            return None


def key_get_or_create(path: Optional[Path] = None) -> bytes:
    """Get existing key or create new one if not exists."""
    target = path or KEY_FILE
    
    with _key_lock:
        existing = key_load(target)
        if existing:
            return existing
        
        new_key = key_generate()
        key_store(new_key, target)
        _update_meta("created")
        
        global _cached_key
        if path is None:
            _cached_key = new_key
        return new_key


_rotation_callbacks: list = []


def register_rotation_callback(callback) -> None:
    """Register a callback to be called after key rotation."""
    _rotation_callbacks.append(callback)


def key_rotate(old_data: Optional[bytes] = None) -> Tuple[bytes, Optional[bytes]]:
    """
    Rotate encryption key. Returns (new_key, re_encrypted_data).
    Backs up old key before rotation. Calls registered callbacks.
    """
    with _key_lock:
        old_key = key_load()
        
        if old_key and KEY_FILE.exists():
            key_store(old_key, KEY_BACKUP)
            logger.info("Old key backed up")
        
        new_key = key_generate()
        key_store(new_key, KEY_FILE)
        _update_meta("rotated")
        
        global _cached_key
        _cached_key = new_key
        
        re_encrypted = None
        if old_data and old_key:
            try:
                old_fernet = Fernet(old_key)
                new_fernet = Fernet(new_key)
                decrypted = old_fernet.decrypt(old_data)
                re_encrypted = new_fernet.encrypt(decrypted)
                logger.info("Data re-encrypted with new key")
            except Exception as e:
                logger.error(f"Re-encryption failed: {e}")
        
        for cb in _rotation_callbacks:
            try:
                cb()
            except Exception as e:
                logger.warning(f"Rotation callback failed: {e}")
        
        return new_key, re_encrypted


def _update_meta(action: str):
    """Update key metadata file with last action timestamp."""
    try:
        KEY_META.parent.mkdir(parents=True, exist_ok=True)
        meta = f"{action}:{datetime.now().isoformat()}"
        KEY_META.write_text(meta)
        os.chmod(KEY_META, 0o600)
    except Exception:
        pass


def key_needs_rotation() -> bool:
    """Check if key needs rotation based on schedule."""
    if ROTATE_SCHEDULE == "never":
        return False
    
    if not KEY_META.exists():
        return True
    
    try:
        meta = KEY_META.read_text().strip()
        _, timestamp = meta.split(":", 1)
        last_action = datetime.fromisoformat(timestamp)
        
        thresholds = {
            "daily": timedelta(days=1),
            "weekly": timedelta(weeks=1),
            "monthly": timedelta(days=30),
            "yearly": timedelta(days=365),
        }
        threshold = thresholds.get(ROTATE_SCHEDULE, timedelta(days=365))
        return datetime.now() - last_action > threshold
    except Exception:
        return True


def key_clear_cache():
    """Clear cached key from memory (for testing/security)."""
    global _cached_key
    with _key_lock:
        _cached_key = None


def derive_key_from_password(password: str, salt: Optional[bytes] = None) -> Tuple[bytes, bytes]:
    """
    Derive a Fernet-compatible key from a password using PBKDF2.
    OWASP 2023 compliant: 600,000 iterations, SHA-256, 32-byte salt.
    Returns (derived_key, salt) for storage.
    """
    if not PASSWORD_DERIVED_KEYS_ENABLED:
        logger.warning("Password-derived keys disabled. Enable with AETHERIUS_PASSWORD_DERIVED_KEYS=true")
    
    if salt is None:
        salt = os.urandom(SALT_LENGTH)
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    
    derived = kdf.derive(password.encode('utf-8'))
    fernet_key = base64.urlsafe_b64encode(derived)
    
    return fernet_key, salt


def encrypt_with_password(data: bytes, password: str) -> bytes:
    """
    Encrypt data using a password-derived key.
    Returns salt + ciphertext for storage.
    """
    key, salt = derive_key_from_password(password)
    fernet = Fernet(key)
    ciphertext = fernet.encrypt(data)
    return salt + ciphertext


def decrypt_with_password(encrypted_data: bytes, password: str) -> bytes:
    """
    Decrypt data that was encrypted with encrypt_with_password.
    Expects salt (32 bytes) + ciphertext format.
    """
    if len(encrypted_data) < SALT_LENGTH:
        raise ValueError("Invalid encrypted data: too short")
    
    salt = encrypted_data[:SALT_LENGTH]
    ciphertext = encrypted_data[SALT_LENGTH:]
    
    key, _ = derive_key_from_password(password, salt)
    fernet = Fernet(key)
    return fernet.decrypt(ciphertext)
