"""
Cache Module - Performance optimization for Aetherius v2.0.
Provides in-memory and disk-based caching with TTL support.
All disk cache data is encrypted for privacy-first design.
"""

import os
import time
import sqlite3
import hashlib
import json
import threading
import base64
from functools import wraps, lru_cache
from typing import Any, Callable, Optional
from pathlib import Path

try:
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

from .logger import get_logger

logger = get_logger(__name__)

CACHE_DIR = Path("data/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)
DISK_CACHE_DB = CACHE_DIR / "disk_cache.db"

def _get_cache_key() -> Optional[bytes]:
    """Get or generate encryption key for cache."""
    key_file = CACHE_DIR / ".cache_key"
    if key_file.exists():
        return key_file.read_bytes()
    if CRYPTO_AVAILABLE:
        key = Fernet.generate_key()
        key_file.write_bytes(key)
        os.chmod(key_file, 0o600)
        return key
    return None

_cache_lock = threading.Lock()


def _hash_key(*args, **kwargs) -> str:
    """Generate hash key from function arguments."""
    key_str = json.dumps((args, sorted(kwargs.items())), sort_keys=True, default=str)
    return hashlib.sha256(key_str.encode()).hexdigest()[:32]


def memoize(maxsize: int = 128, ttl_seconds: Optional[int] = None):
    """
    In-memory cache decorator with optional TTL.
    Uses functools.lru_cache with TTL expiration.
    
    Args:
        maxsize: Maximum cache entries (default 128)
        ttl_seconds: Time-to-live in seconds (None = no expiration)
    """
    def decorator(func: Callable) -> Callable:
        cache = {}
        timestamps = {}
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = _hash_key(*args, **kwargs)
            now = time.time()
            
            with _cache_lock:
                if key in cache:
                    if ttl_seconds is None or (now - timestamps[key]) < ttl_seconds:
                        logger.debug(f"[CACHE:HIT] {func.__name__} key={key[:8]}")
                        return cache[key]
                    else:
                        del cache[key]
                        del timestamps[key]
            
            result = func(*args, **kwargs)
            
            with _cache_lock:
                if len(cache) >= maxsize:
                    oldest = min(timestamps, key=timestamps.get)
                    del cache[oldest]
                    del timestamps[oldest]
                cache[key] = result
                timestamps[key] = now
                logger.debug(f"[CACHE:MISS] {func.__name__} key={key[:8]} stored")
            
            return result
        
        wrapper.cache_clear = lambda: (cache.clear(), timestamps.clear())
        wrapper.cache_info = lambda: {"size": len(cache), "maxsize": maxsize}
        return wrapper
    return decorator


def memoize_lru(maxsize: int = 128):
    """
    Simple LRU cache wrapper using functools.lru_cache.
    For hashable arguments only.
    """
    def decorator(func: Callable) -> Callable:
        cached = lru_cache(maxsize=maxsize)(func)
        return cached
    return decorator


class DiskCache:
    """
    Encrypted SQLite-based disk cache for persistence across sessions.
    Thread-safe with automatic cleanup of expired entries.
    Privacy-first: all values are encrypted at rest using Fernet.
    Requires cryptography package - will not store data without encryption.
    """
    
    def __init__(self, db_path: Path = DISK_CACHE_DB, default_ttl: int = 3600):
        if not CRYPTO_AVAILABLE:
            raise RuntimeError(
                "DiskCache requires 'cryptography' package for encrypted storage. "
                "Install with: pip install cryptography"
            )
        
        self.db_path = db_path
        self.default_ttl = default_ttl
        key = _get_cache_key()
        if not key:
            raise RuntimeError("Failed to generate encryption key for disk cache")
        self.cipher = Fernet(key)
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    key TEXT PRIMARY KEY,
                    value BLOB,
                    expires_at REAL,
                    created_at REAL
                )
            """)
            conn.commit()
    
    def _encrypt(self, data: str) -> bytes:
        """Encrypt data for storage."""
        if self.cipher:
            return self.cipher.encrypt(data.encode())
        return data.encode()
    
    def _decrypt(self, data: bytes) -> str:
        """Decrypt data from storage."""
        if self.cipher:
            return self.cipher.decrypt(data).decode()
        return data.decode()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT value, expires_at FROM cache WHERE key = ?", (key,)
            )
            row = cursor.fetchone()
            if row:
                encrypted_value, expires_at = row
                if expires_at > time.time():
                    try:
                        decrypted = self._decrypt(encrypted_value)
                        logger.debug(f"[DISK_CACHE:HIT] key={key[:8]}")
                        return json.loads(decrypted)
                    except Exception:
                        conn.execute("DELETE FROM cache WHERE key = ?", (key,))
                        conn.commit()
                        return None
                else:
                    conn.execute("DELETE FROM cache WHERE key = ?", (key,))
                    conn.commit()
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set encrypted value in cache with TTL."""
        ttl = ttl or self.default_ttl
        expires_at = time.time() + ttl
        json_data = json.dumps(value, default=str)
        encrypted = self._encrypt(json_data)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO cache (key, value, expires_at, created_at) VALUES (?, ?, ?, ?)",
                (key, encrypted, expires_at, time.time())
            )
            conn.commit()
        logger.debug(f"[DISK_CACHE:SET] key={key[:8]} ttl={ttl}s encrypted=True")
    
    def delete(self, key: str):
        """Delete entry from cache."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM cache WHERE key = ?", (key,))
            conn.commit()
    
    def clear(self):
        """Clear all cache entries."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM cache")
            conn.commit()
        logger.info("[DISK_CACHE] Cleared all entries")
    
    def cleanup_expired(self):
        """Remove all expired entries."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "DELETE FROM cache WHERE expires_at < ?", (time.time(),)
            )
            conn.commit()
            logger.debug(f"[DISK_CACHE] Cleaned {cursor.rowcount} expired entries")


def disk_cached(ttl: int = 3600, key_prefix: str = ""):
    """
    Disk cache decorator for persistent caching.
    
    Args:
        ttl: Time-to-live in seconds (default 1 hour)
        key_prefix: Prefix for cache keys
    """
    cache = DiskCache()
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{key_prefix}{func.__name__}:{_hash_key(*args, **kwargs)}"
            
            cached_value = cache.get(key)
            if cached_value is not None:
                return cached_value
            
            result = func(*args, **kwargs)
            cache.set(key, result, ttl)
            return result
        
        wrapper.cache = cache
        return wrapper
    return decorator


def clear_all_caches():
    """Clear all caches when AETHERIUS_CACHE_CLEAR is set."""
    if os.getenv("AETHERIUS_CACHE_CLEAR", "").lower() == "true":
        DiskCache().clear()
        logger.info("[CACHE] All caches cleared via environment flag")
