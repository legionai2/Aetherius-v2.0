"""
Clipboard Manager - Encrypted clipboard history with auto-expiration.
Phase 1 enhancements: Sensitivity detection for secure data protection.
"""

import json
import os
import re
from datetime import datetime, timedelta
from cryptography.fernet import Fernet


CLIPBOARD_FILE = "clipboard.enc"
EXPIRY_HOURS = 24

# Sensitivity detection patterns (Phase 1 quick win)
SENSITIVITY_PATTERNS = {
    'credit_card': r'\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b',
    'ssn': r'\b\d{3}[\s\-]?\d{2}[\s\-]?\d{4}\b',
    'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
    'api_key': r'\b[A-Za-z0-9]{32,}\b',  # Generic API key pattern
    'private_key': r'-----BEGIN (RSA |EC |DSA )?PRIVATE KEY-----',
    'bearer_token': r'\bBearer\s+[A-Za-z0-9\-._~+/]+=*\b',
    'password': r'(?i)(password|passwd|pwd)\s*[:=]\s*\S+',
    'phone': r'\b\d{3}[\s\-]?\d{3}[\s\-]?\d{4}\b'
}


class ClipboardManager:
    """
    Encrypted clipboard history with automatic 24-hour expiration.
    """
    
    def __init__(self, cipher):
        """Initialize clipboard manager with encryption cipher."""
        self.cipher = cipher
        self.clips = self._load_clips()
        self._cleanup_expired()
        # Persistent counter for unique clip IDs
        self.next_id = max([c['id'] for c in self.clips], default=0) + 1
    
    def _load_clips(self):
        """Load and decrypt clipboard history."""
        if os.path.exists(CLIPBOARD_FILE):
            try:
                with open(CLIPBOARD_FILE, "rb") as f:
                    data = self.cipher.decrypt(f.read())
                return json.loads(data.decode())
            except Exception:
                return []
        return []
    
    def _save_clips(self):
        """Encrypt and save clipboard history."""
        encrypted = self.cipher.encrypt(json.dumps(self.clips).encode())
        with open(CLIPBOARD_FILE, "wb") as f:
            f.write(encrypted)
        os.chmod(CLIPBOARD_FILE, 0o600)  # Secure permissions
    
    def _cleanup_expired(self):
        """Remove clips older than 24 hours."""
        cutoff = datetime.now() - timedelta(hours=EXPIRY_HOURS)
        original_count = len(self.clips)
        
        self.clips = [
            clip for clip in self.clips 
            if datetime.strptime(clip['timestamp'], "%Y-%m-%d %H:%M:%S") > cutoff
        ]
        
        if len(self.clips) < original_count:
            self._save_clips()
    
    def add_clip(self, content):
        """
        Save content to clipboard history.
        
        Args:
            content (str): Content to save
            
        Returns:
            str: Confirmation message
        """
        # Avoid duplicates of the last clip
        if self.clips and self.clips[-1]['content'] == content:
            return "ℹ️ Already in clipboard history"
        
        clip = {
            "id": self.next_id,
            "content": content,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.clips.append(clip)
        self.next_id += 1
        self._save_clips()
        
        preview = content[:50] + "..." if len(content) > 50 else content
        return f"📋 Clipboard saved: {preview}"
    
    def search_history(self, keyword):
        """
        Search clipboard history.
        
        Args:
            keyword (str): Search term
            
        Returns:
            str: Matching clips
        """
        self._cleanup_expired()
        matches = [c for c in self.clips if keyword.lower() in c['content'].lower()]
        
        if not matches:
            return f"🔍 No clipboard entries matching '{keyword}'"
        
        result = f"🔍 Found {len(matches)} clipboard entry(ies):\n" + "=" * 50 + "\n"
        for clip in matches[-10:]:  # Show last 10 matches
            preview = clip['content'][:100] + "..." if len(clip['content']) > 100 else clip['content']
            result += f"\n#{clip['id']} ({clip['timestamp']})\n{preview}\n"
        
        return result
    
    def list_history(self, limit=10):
        """
        List recent clipboard history.
        
        Args:
            limit (int): Number of entries to show
            
        Returns:
            str: Recent clips
        """
        self._cleanup_expired()
        
        if not self.clips:
            return "📋 Clipboard history is empty"
        
        recent = self.clips[-limit:][::-1]  # Last N clips, reversed
        
        result = f"📋 **Clipboard History** (showing {len(recent)} of {len(self.clips)})\n" + "=" * 50 + "\n"
        for clip in recent:
            preview = clip['content'][:80] + "..." if len(clip['content']) > 80 else clip['content']
            result += f"\n#{clip['id']} ({clip['timestamp']})\n{preview}\n"
        
        result += f"\n⏰ Clips auto-expire after {EXPIRY_HOURS} hours"
        return result
    
    def get_clip(self, clip_id):
        """
        Retrieve a specific clip by ID.
        
        Args:
            clip_id (int): Clip ID
            
        Returns:
            str: Clip content
        """
        for clip in self.clips:
            if clip['id'] == clip_id:
                return f"📋 Clip #{clip_id} ({clip['timestamp']}):\n{clip['content']}"
        
        return f"❌ Clip #{clip_id} not found"
    
    def clear_history(self):
        """Clear all clipboard history."""
        count = len(self.clips)
        self.clips = []
        self._save_clips()
        return f"🗑️ Cleared {count} clipboard entry(ies)"
    
    def detect_sensitivity(self, content):
        """
        Detect sensitive data in clipboard content (Phase 1 quick win).
        Uses regex patterns to identify PII and credentials.
        
        Args:
            content (str): Content to analyze
            
        Returns:
            dict: {"sensitive": bool, "types": list, "warning": str}
        """
        detected_types = []
        
        for data_type, pattern in SENSITIVITY_PATTERNS.items():
            if re.search(pattern, content):
                detected_types.append(data_type)
        
        is_sensitive = len(detected_types) > 0
        
        result = {
            "sensitive": is_sensitive,
            "types": detected_types,
            "warning": ""
        }
        
        if is_sensitive:
            types_str = ", ".join(detected_types)
            result["warning"] = f"⚠️ SENSITIVE DATA DETECTED: {types_str.upper()}. Auto-expires in {EXPIRY_HOURS}h."
        
        return result
    
    def audit_clipboard(self):
        """
        Audit clipboard history for sensitive data (Phase 1 quick win).
        
        Returns:
            str: Audit report with sensitivity warnings
        """
        self._cleanup_expired()
        
        if not self.clips:
            return "📋 Clipboard history is empty"
        
        sensitive_count = 0
        audit_results = []
        
        for clip in self.clips:
            detection = self.detect_sensitivity(clip['content'])
            
            if detection['sensitive']:
                sensitive_count += 1
                types = ", ".join(detection['types'])
                preview = clip['content'][:50] + "..." if len(clip['content']) > 50 else clip['content']
                audit_results.append(f"🔴 Clip #{clip['id']}: {types.upper()}\n   Preview: {preview}")
            else:
                preview = clip['content'][:50] + "..." if len(clip['content']) > 50 else clip['content']
                audit_results.append(f"🟢 Clip #{clip['id']}: No sensitive data detected\n   Preview: {preview}")
        
        # Build report
        result = "📋 **Clipboard Sensitivity Audit**\n" + "=" * 50 + "\n"
        result += f"Total clips: {len(self.clips)}\n"
        result += f"Sensitive: {sensitive_count} ⚠️\n"
        result += f"Safe: {len(self.clips) - sensitive_count} ✅\n"
        result += f"Auto-expiry: {EXPIRY_HOURS} hours\n"
        result += "\n" + "=" * 50 + "\n"
        result += "\n".join(audit_results)
        
        if sensitive_count > 0:
            result += f"\n\n⚠️ {sensitive_count} clip(s) contain sensitive data (encrypted & auto-expire in {EXPIRY_HOURS}h)"
        
        return result
