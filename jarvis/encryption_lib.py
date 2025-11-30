"""
Aetherius Encryption Library - Standalone Fernet encryption utilities.
Can be used independently or as part of Aetherius framework.

Usage:
    from jarvis.encryption_lib import encrypt, decrypt, EncryptionManager
    
    # Simple API (integrates with key_manager for rotation support)
    ciphertext = encrypt(b"secret data")
    plaintext = decrypt(ciphertext)
    
    # Manager API (with custom key)
    mgr = EncryptionManager(key=my_key)
    encrypted = mgr.encrypt_json({"user": "data"})
"""

import json
from pathlib import Path
from typing import Optional, Any
from cryptography.fernet import Fernet

from .classes.key_manager import key_get_or_create, key_load, key_generate, register_rotation_callback

__version__ = "1.0.0"
__all__ = ["encrypt", "decrypt", "EncryptionManager", "generate_key", "load_key", "refresh_key"]

_cached_fernet: Optional[Fernet] = None


def _on_key_rotated():
    """Internal callback for key rotation - clears cached Fernet."""
    global _cached_fernet
    _cached_fernet = None


register_rotation_callback(_on_key_rotated)


def generate_key() -> bytes:
    """Generate a new Fernet encryption key."""
    return key_generate()


def load_key(path: Optional[Path] = None) -> Optional[bytes]:
    """Load key from file via key_manager (thread-safe, cached)."""
    return key_load(path)


def refresh_key() -> None:
    """Refresh cached Fernet after key rotation. Call after key_manager.key_rotate()."""
    global _cached_fernet
    _cached_fernet = None


def _get_fernet() -> Fernet:
    """Get Fernet instance using key_manager (rotation-aware)."""
    global _cached_fernet
    if _cached_fernet is None:
        key = key_get_or_create()
        _cached_fernet = Fernet(key)
    return _cached_fernet


def encrypt(data: bytes) -> bytes:
    """Encrypt bytes using default key (via key_manager)."""
    return _get_fernet().encrypt(data)


def decrypt(data: bytes) -> bytes:
    """Decrypt bytes using default key (via key_manager)."""
    return _get_fernet().decrypt(data)


def encrypt_string(text: str) -> bytes:
    """Encrypt UTF-8 string."""
    return encrypt(text.encode("utf-8"))


def decrypt_string(data: bytes) -> str:
    """Decrypt to UTF-8 string."""
    return decrypt(data).decode("utf-8")


class EncryptionManager:
    """High-level encryption manager with JSON support."""
    
    def __init__(self, key: Optional[bytes] = None):
        """Initialize with optional custom key (uses default if None)."""
        if key:
            self._fernet = Fernet(key)
        else:
            self._fernet = _get_fernet()
    
    def encrypt(self, data: bytes) -> bytes:
        """Encrypt bytes."""
        return self._fernet.encrypt(data)
    
    def decrypt(self, data: bytes) -> bytes:
        """Decrypt bytes."""
        return self._fernet.decrypt(data)
    
    def encrypt_json(self, obj: Any) -> bytes:
        """Encrypt JSON-serializable object."""
        payload = json.dumps(obj).encode("utf-8")
        return self.encrypt(payload)
    
    def decrypt_json(self, data: bytes) -> Any:
        """Decrypt to JSON object."""
        plaintext = self.decrypt(data)
        return json.loads(plaintext.decode("utf-8"))
    
    def encrypt_file(self, src: Path, dst: Optional[Path] = None) -> Path:
        """Encrypt file, returns destination path."""
        dst = dst or src.with_suffix(src.suffix + ".enc")
        plaintext = src.read_bytes()
        dst.write_bytes(self.encrypt(plaintext))
        return dst
    
    def decrypt_file(self, src: Path, dst: Optional[Path] = None) -> Path:
        """Decrypt file, returns destination path."""
        dst = dst or src.with_suffix("")
        ciphertext = src.read_bytes()
        dst.write_bytes(self.decrypt(ciphertext))
        return dst
