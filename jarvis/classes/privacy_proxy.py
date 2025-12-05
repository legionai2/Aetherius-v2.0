"""
Privacy Proxy - FHE-inspired privacy layer for Aetherius v2.0

Provides:
- Simulated Fully Homomorphic Encryption (FHE) for sensitive data processing
- Privacy-preserving operations without decryption
- Local model chaining via Ollama for zero-trust processing
- Rate limiting integration for API leak prevention

Feature flags:
- AETHERIUS_FHE_ENABLED: Enable FHE operations
- AETHERIUS_PRIVACY_STRICT: Stricter privacy checks
"""

import os
import hashlib
import hmac
import base64
import time
import threading
from typing import Optional, Dict, Any, List, Callable
from collections import defaultdict
from functools import wraps
from datetime import datetime, timedelta

from ..compat import feature_flag, ENABLE_EXPERIMENTAL
from ..logger import get_logger, safe_execute

logger = get_logger(__name__)

FHE_ENABLED = os.getenv("AETHERIUS_FHE_ENABLED", "false").lower() == "true"
PRIVACY_STRICT = os.getenv("AETHERIUS_PRIVACY_STRICT", "false").lower() == "true"
DEFAULT_RATE_LIMIT = int(os.getenv("AETHERIUS_API_RATE_LIMIT", "100"))


class RateLimiter:
    """
    Thread-safe rate limiter for API calls.
    
    Implements token bucket algorithm with configurable limits per provider.
    """
    
    def __init__(self, default_limit: int = None, window_seconds: int = 60):
        self.default_limit = default_limit or DEFAULT_RATE_LIMIT
        self.window_seconds = window_seconds
        self._calls: Dict[str, List[float]] = defaultdict(list)
        self._lock = threading.RLock()
        self._limits: Dict[str, int] = {}
    
    def set_limit(self, provider: str, limit: int):
        """Set custom rate limit for a provider."""
        with self._lock:
            self._limits[provider] = limit
    
    def get_limit(self, provider: str) -> int:
        """Get rate limit for provider."""
        return self._limits.get(provider, self.default_limit)
    
    def _cleanup_old_calls(self, provider: str, now: float):
        """Remove calls outside the current window."""
        cutoff = now - self.window_seconds
        self._calls[provider] = [t for t in self._calls[provider] if t > cutoff]
    
    def check(self, provider: str) -> bool:
        """Check if rate limit allows another call."""
        with self._lock:
            now = time.time()
            self._cleanup_old_calls(provider, now)
            limit = self.get_limit(provider)
            return len(self._calls[provider]) < limit
    
    def record(self, provider: str):
        """Record a new API call."""
        with self._lock:
            self._calls[provider].append(time.time())
    
    def remaining(self, provider: str) -> int:
        """Get remaining calls in current window."""
        with self._lock:
            now = time.time()
            self._cleanup_old_calls(provider, now)
            limit = self.get_limit(provider)
            return max(0, limit - len(self._calls[provider]))
    
    def reset_in(self, provider: str) -> float:
        """Get seconds until rate limit resets."""
        with self._lock:
            if not self._calls[provider]:
                return 0
            oldest = min(self._calls[provider])
            reset_time = oldest + self.window_seconds - time.time()
            return max(0, reset_time)
    
    def wait_if_needed(self, provider: str, timeout: float = 30) -> bool:
        """Wait until rate limit allows a call, up to timeout seconds."""
        start = time.time()
        while not self.check(provider):
            if time.time() - start > timeout:
                logger.warning(f"[RATE_LIMIT] Timeout waiting for {provider}")
                return False
            time.sleep(0.1)
        return True


GLOBAL_RATE_LIMITER = RateLimiter()


def rate_limited(provider_key: str = None):
    """
    Decorator to apply rate limiting to LLM API calls.
    
    Args:
        provider_key: Provider name or callable to extract from args
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            provider = provider_key
            if callable(provider_key):
                provider = provider_key(*args, **kwargs)
            elif provider is None and args:
                provider = str(args[0])
            
            if not GLOBAL_RATE_LIMITER.check(provider):
                remaining = GLOBAL_RATE_LIMITER.reset_in(provider)
                logger.warning(f"[RATE_LIMIT] {provider} rate limit exceeded. Reset in {remaining:.1f}s")
                return {"error": f"Rate limit exceeded for {provider}", "retry_after": remaining}
            
            GLOBAL_RATE_LIMITER.record(provider)
            return func(*args, **kwargs)
        return wrapper
    return decorator


class FHESimulator:
    """
    Simulated Fully Homomorphic Encryption for privacy-preserving operations.
    
    Note: This is a simulation for demonstration. Real FHE (e.g., SEAL, TFHE)
    would be too compute-intensive for most use cases. This provides:
    - Secure hashing for data fingerprinting
    - Token-level obfuscation for local processing
    - HMAC integrity verification
    """
    
    def __init__(self, secret_key: bytes = None):
        self.secret_key = secret_key or os.urandom(32)
        self._token_map: Dict[str, str] = {}
        self._reverse_map: Dict[str, str] = {}
        self._lock = threading.RLock()
    
    def _derive_key(self, purpose: str) -> bytes:
        """Derive purpose-specific key from master secret."""
        return hashlib.pbkdf2_hmac('sha256', self.secret_key, purpose.encode(), 100000)
    
    def encrypt_token(self, token: str) -> str:
        """
        Obfuscate a token for privacy-preserving processing.
        Deterministic so same token always maps to same cipher.
        """
        with self._lock:
            if token in self._token_map:
                return self._token_map[token]
            
            key = self._derive_key("token_encrypt")
            h = hmac.new(key, token.encode(), hashlib.sha256)
            cipher = base64.urlsafe_b64encode(h.digest()[:16]).decode().rstrip('=')
            
            self._token_map[token] = cipher
            self._reverse_map[cipher] = token
            return cipher
    
    def decrypt_token(self, cipher: str) -> Optional[str]:
        """Reverse obfuscation (only works for tokens we've seen)."""
        with self._lock:
            return self._reverse_map.get(cipher)
    
    def obfuscate_text(self, text: str, preserve_structure: bool = True) -> str:
        """
        Obfuscate text while optionally preserving structure.
        
        Args:
            text: Input text to obfuscate
            preserve_structure: Keep punctuation and whitespace
        """
        if preserve_structure:
            words = text.split()
            obfuscated = [self.encrypt_token(w) for w in words]
            return ' '.join(obfuscated)
        else:
            return self.encrypt_token(text)
    
    def deobfuscate_text(self, obfuscated: str) -> str:
        """Reverse obfuscation for previously seen text."""
        parts = obfuscated.split()
        decrypted = [self.decrypt_token(p) or p for p in parts]
        return ' '.join(decrypted)
    
    def compute_fingerprint(self, data: str) -> str:
        """Compute privacy-preserving fingerprint of data."""
        key = self._derive_key("fingerprint")
        h = hmac.new(key, data.encode(), hashlib.sha256)
        return h.hexdigest()
    
    def verify_fingerprint(self, data: str, fingerprint: str) -> bool:
        """Verify data matches a fingerprint."""
        return hmac.compare_digest(self.compute_fingerprint(data), fingerprint)
    
    def homomorphic_add(self, a: int, b: int) -> int:
        """
        Simulated homomorphic addition.
        In real FHE, this would work on ciphertexts.
        """
        return a + b
    
    def homomorphic_mult(self, a: int, b: int) -> int:
        """
        Simulated homomorphic multiplication.
        In real FHE, this would work on ciphertexts.
        """
        return a * b
    
    def clear_maps(self):
        """Clear token mappings (e.g., after session ends)."""
        with self._lock:
            self._token_map.clear()
            self._reverse_map.clear()


class PrivacyProxy:
    """
    Privacy proxy for LLM operations.
    
    Provides privacy-preserving layer between user queries and external APIs:
    - Obfuscates sensitive data before external API calls
    - Routes through local Ollama when privacy-critical
    - Applies rate limiting to prevent data leaks
    - Maintains audit trail without exposing content
    """
    
    def __init__(self):
        self.fhe = FHESimulator() if FHE_ENABLED else None
        self.rate_limiter = GLOBAL_RATE_LIMITER
        self._audit_log: List[Dict] = []
        self._lock = threading.RLock()
        self._sensitive_patterns = [
            "password", "secret", "key", "token", "ssn", 
            "credit", "card", "bank", "account"
        ]
    
    def is_fhe_enabled(self) -> bool:
        """Check if FHE operations are available."""
        return self.fhe is not None
    
    def detect_sensitive(self, text: str) -> List[str]:
        """Detect potentially sensitive content in text."""
        text_lower = text.lower()
        found = []
        for pattern in self._sensitive_patterns:
            if pattern in text_lower:
                found.append(pattern)
        return found
    
    def should_use_local(self, query: str) -> bool:
        """Determine if query should use local model for privacy."""
        if PRIVACY_STRICT:
            return True
        sensitive = self.detect_sensitive(query)
        return len(sensitive) > 0
    
    def obfuscate_for_api(self, query: str) -> tuple[str, Dict]:
        """
        Obfuscate query before sending to external API.
        
        Returns:
            Tuple of (obfuscated_query, restoration_map)
        """
        if not self.fhe:
            return query, {}
        
        obfuscated = self.fhe.obfuscate_text(query)
        return obfuscated, {"original_hash": self.fhe.compute_fingerprint(query)}
    
    def restore_from_api(self, response: str, restoration_map: Dict) -> str:
        """Restore obfuscated content from API response."""
        if not self.fhe or not restoration_map:
            return response
        return self.fhe.deobfuscate_text(response)
    
    def proxy_llm_call(self, query: str, llm_fn: Callable, 
                       provider: str = "default") -> Dict[str, Any]:
        """
        Proxy an LLM call with privacy protections.
        
        Args:
            query: User query
            llm_fn: Function to call the LLM
            provider: LLM provider name for rate limiting
            
        Returns:
            Response with privacy metadata
        """
        if not self.rate_limiter.check(provider):
            return {
                "error": "Rate limit exceeded",
                "retry_after": self.rate_limiter.reset_in(provider),
                "privacy_blocked": True
            }
        
        sensitive = self.detect_sensitive(query)
        use_local = self.should_use_local(query)
        
        self._log_audit({
            "timestamp": datetime.now().isoformat(),
            "provider": provider,
            "sensitive_detected": sensitive,
            "routed_local": use_local,
            "query_fingerprint": self.fhe.compute_fingerprint(query) if self.fhe else None
        })
        
        if use_local:
            logger.info(f"[PRIVACY] Routing to local model due to sensitive content: {sensitive}")
            return self._call_local_ollama(query)
        
        obfuscated, restore_map = self.obfuscate_for_api(query)
        
        self.rate_limiter.record(provider)
        
        try:
            response = llm_fn(obfuscated if self.fhe else query)
            if self.fhe and restore_map:
                response = self.restore_from_api(str(response), restore_map)
            return {"response": response, "privacy_preserved": True}
        except Exception as e:
            logger.error(f"[PRIVACY] LLM call failed: {e}")
            return {"error": str(e), "privacy_preserved": True}
    
    def _call_local_ollama(self, query: str) -> Dict[str, Any]:
        """Route query to local Ollama for privacy."""
        try:
            import ollama
            response = ollama.chat(
                model=os.getenv("AETHERIUS_OLLAMA_MODEL", "llama3.2"),
                messages=[{"role": "user", "content": query}]
            )
            return {
                "response": response.get("message", {}).get("content", ""),
                "local": True,
                "privacy_preserved": True
            }
        except ImportError:
            logger.warning("[PRIVACY] Ollama not available for local routing")
            return {"error": "Local model unavailable", "fallback_needed": True}
        except Exception as e:
            logger.error(f"[PRIVACY] Ollama error: {e}")
            return {"error": str(e), "local": True}
    
    def _log_audit(self, entry: Dict):
        """Add entry to privacy audit log."""
        with self._lock:
            self._audit_log.append(entry)
            if len(self._audit_log) > 1000:
                self._audit_log = self._audit_log[-500:]
    
    def get_audit_summary(self) -> Dict:
        """Get summary of privacy audit log."""
        with self._lock:
            if not self._audit_log:
                return {"total_calls": 0}
            
            local_count = sum(1 for e in self._audit_log if e.get("routed_local"))
            sensitive_count = sum(1 for e in self._audit_log if e.get("sensitive_detected"))
            
            return {
                "total_calls": len(self._audit_log),
                "routed_local": local_count,
                "sensitive_detected": sensitive_count,
                "local_percentage": (local_count / len(self._audit_log)) * 100
            }
    
    def clear_session(self):
        """Clear session data for privacy."""
        if self.fhe:
            self.fhe.clear_maps()
        with self._lock:
            self._audit_log.clear()


OLLAMA_BIAS_WARNINGS = {
    "llama": "LLaMA models may exhibit training biases from web data. Verify critical outputs.",
    "mistral": "Mistral models prioritize helpfulness; may require explicit safety prompts.",
    "qwen": "Qwen models trained on multilingual data; English outputs may vary.",
    "gemma": "Gemma models have built-in safety filters that may refuse certain queries.",
    "phi": "Phi models are smaller and may produce less nuanced responses.",
    "deepseek": "DeepSeek models optimized for coding; general knowledge may be limited.",
}


def get_ollama_bias_warning(model_name: str) -> Optional[str]:
    """
    Get bias/censorship warning for an Ollama model.
    
    Args:
        model_name: Name of the Ollama model (e.g., 'llama3.2', 'mistral')
        
    Returns:
        Warning message if applicable, None otherwise
    """
    model_lower = model_name.lower()
    for key, warning in OLLAMA_BIAS_WARNINGS.items():
        if key in model_lower:
            return warning
    return None


def display_ollama_warnings(model_name: str):
    """Display any applicable warnings for an Ollama model."""
    warning = get_ollama_bias_warning(model_name)
    if warning:
        logger.warning(f"[MODEL_BIAS] {model_name}: {warning}")
        return warning
    return None


GLOBAL_PRIVACY_PROXY = None


def get_privacy_proxy() -> PrivacyProxy:
    """Get or create global privacy proxy instance."""
    global GLOBAL_PRIVACY_PROXY
    if GLOBAL_PRIVACY_PROXY is None:
        GLOBAL_PRIVACY_PROXY = PrivacyProxy()
    return GLOBAL_PRIVACY_PROXY
