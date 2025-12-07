"""
Centralized logging configuration for Aetherius v2.0.
Privacy-first: Encrypted rotating logs with OODA retry decorator.
"""

import logging
import logging.handlers
import os
import traceback
import time
import tempfile
from pathlib import Path
from functools import wraps
from typing import Callable, Tuple, Any
from cryptography.fernet import Fernet

_DEFAULT_LOGS_DIR = os.path.join(tempfile.gettempdir(), "aetherius_logs")
LOGS_DIR = Path(os.getenv("AETHERIUS_LOGS_DIR", _DEFAULT_LOGS_DIR))
LOGS_DIR.mkdir(exist_ok=True)
LOG_LEVEL = os.getenv("AETHERIUS_LOG_LEVEL", "ERROR").upper()
LEVEL_MAP = {"DEBUG": logging.DEBUG, "INFO": logging.INFO, "WARNING": logging.WARNING, "ERROR": logging.ERROR, "CRITICAL": logging.CRITICAL}

def _get_encryption_key() -> bytes:
    """Get or generate Fernet key for log encryption."""
    key_path = Path.home() / ".aetherius_log_key"
    if key_path.exists():
        return key_path.read_bytes()
    key = Fernet.generate_key()
    key_path.write_bytes(key)
    key_path.chmod(0o600)
    return key

class EncryptedFileHandler(logging.handlers.RotatingFileHandler):
    """Rotating file handler with Fernet encryption for privacy."""
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        self._fernet = Fernet(_get_encryption_key())

    def emit(self, record):
        try:
            msg = self.format(record)
            encrypted = self._fernet.encrypt(msg.encode())
            with open(self.baseFilename, "ab") as f:
                f.write(encrypted + b"\n")
        except Exception:
            self.handleError(record)

def decrypt_logs(filepath: str = "") -> list:
    """Decrypt log file and return lines (for authorized viewing)."""
    filepath = filepath or str(LOGS_DIR / "aetherius_secure.log")
    if not os.path.exists(filepath):
        return []
    fernet = Fernet(_get_encryption_key())
    lines = []
    with open(filepath, "rb") as f:
        for line in f:
            try:
                lines.append(fernet.decrypt(line.strip()).decode())
            except Exception:
                continue
    return lines

def setup_logger(name="aetherius", level=None):
    """Configure logger with console, plain file, and encrypted secure handlers."""
    if level is None:
        level = LEVEL_MAP.get(LOG_LEVEL, logging.ERROR)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.DEBUG)
    fmt = logging.Formatter('%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    console = logging.StreamHandler()
    console.setLevel(level)
    console.setFormatter(fmt)
    logger.addHandler(console)
    file_h = logging.handlers.RotatingFileHandler(LOGS_DIR / "aetherius.log", maxBytes=10*1024*1024, backupCount=5, encoding='utf-8')
    file_h.setLevel(logging.DEBUG)
    file_h.setFormatter(fmt)
    logger.addHandler(file_h)
    secure_h = EncryptedFileHandler(LOGS_DIR / "aetherius_secure.log", maxBytes=10*1024*1024, backupCount=3)
    secure_h.setLevel(logging.WARNING)
    secure_h.setFormatter(fmt)
    logger.addHandler(secure_h)
    return logger

def get_logger(name=None):
    """Get logger instance for module."""
    root = logging.getLogger("aetherius")
    if not root.handlers:
        setup_logger("aetherius")
    return logging.getLogger(name or "aetherius")

def log_info(msg, module="aetherius"): get_logger(module).info(msg)
def log_warning(msg, module="aetherius"): get_logger(module).warning(msg)
def log_error(msg, module="aetherius", exc_info=False): get_logger(module).error(msg, exc_info=exc_info)
def log_debug(msg, module="aetherius"): get_logger(module).debug(msg)
def log_critical(msg, module="aetherius"): get_logger(module).critical(msg)

def ooda_retry(max_attempts: int = 3, delay: float = 1.0, backoff: float = 2.0, fallback: Any = None) -> Callable:
    """OODA-based retry decorator: Observe->Orient->Decide->Act on failures."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = get_logger(func.__module__)
            attempt, wait = 0, delay
            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempt += 1
                    logger.warning(f"[OODA] {func.__name__} OBSERVE: Attempt {attempt}/{max_attempts} failed - {e}")
                    if attempt < max_attempts:
                        logger.info(f"[OODA] ORIENT: Analyzing failure, DECIDE: Retry in {wait:.1f}s, ACT: Executing")
                        time.sleep(wait)
                        wait *= backoff
                    else:
                        logger.error(f"[OODA] {func.__name__} exhausted retries", exc_info=True)
                        if fallback is not None:
                            return fallback
                        raise
            return fallback
        return wrapper
    return decorator

def safe_execute(func: Callable, *args, default=None, log_errors=True, **kwargs) -> Tuple[bool, Any]:
    """Execute function safely with error capture. Returns (success, result_or_error)."""
    try:
        return True, func(*args, **kwargs)
    except Exception as e:
        if log_errors:
            log_error(f"{func.__name__} failed: {e}\n{traceback.format_exc()}", exc_info=False)
        return False, str(e)

setup_logger()
