"""
Aetherius Encryption Library - Standalone Fernet encryption utilities.
Can be used independently or as part of Aetherius framework.

Usage:
    from jarvis.encryption_lib import encrypt, decrypt, EncryptionManager
    
    # Simple API
    ciphertext = encrypt(b"secret data")
    plaintext = decrypt(ciphertext)
    
    # Manager API (with custom key)
    mgr = EncryptionManager(key=my_key)
    encrypted = mgr.encrypt_json({"user": "data"})
"""

import os
import json
from pathlib import Path
from typing import Optional, Union, Any
from cryptography.fernet import Fernet

__version__ = "1.0.0"
__all__ = ["encrypt", "decrypt", "EncryptionManager", "generate_key", "load_key"]

_DEFAULT_KEY_PATH = Path(os.getenv("AETHERIUS_DATA_DIR", "data")) / ".master_key"
_cached_fernet: Optional[Fernet] = None


def generate_key() -> bytes:
    """Generate a new Fernet encryption key."""
    return Fernet.generate_key()


def load_key(path: Optional[Path] = None) -> Optional[bytes]:
    """Load key from file, returns None if not found."""
    target = path or _DEFAULT_KEY_PATH
    if target.exists():
        return target.read_bytes()
    return None


def _get_fernet() -> Fernet:
    """Get or create default Fernet instance."""
    global _cached_fernet
    if _cached_fernet is None:
        key = load_key()
        if key is None:
            key = generate_key()
            _DEFAULT_KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
            _DEFAULT_KEY_PATH.write_bytes(key)
            os.chmod(_DEFAULT_KEY_PATH, 0o600)
        _cached_fernet = Fernet(key)
    return _cached_fernet


def encrypt(data: bytes) -> bytes:
    """Encrypt bytes using default key."""
    return _get_fernet().encrypt(data)


def decrypt(data: bytes) -> bytes:
    """Decrypt bytes using default key."""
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
