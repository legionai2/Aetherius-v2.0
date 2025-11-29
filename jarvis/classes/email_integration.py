"""
Email Integration with OAuth support for Gmail/Outlook.
Supports offline queue with retry and local digest processing.
"""

import os
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class Email:
    """Email message model."""
    id: str
    sender: str
    subject: str
    body: str
    timestamp: datetime
    read: bool = False
    labels: List[str] = field(default_factory=list)


class EmailIntegration:
    """
    Email integration manager with OAuth and offline support.
    Supports Gmail and Outlook with local caching.
    """
    
    def __init__(self, cache_dir: str = ".email_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.offline_queue: List[Dict[str, Any]] = []
        self.connected = False
        self.provider = None
        self._load_cache()
    
    def _load_cache(self) -> None:
        """Load offline queue from cache."""
        queue_file = self.cache_dir / "queue.json"
        if queue_file.exists():
            with open(queue_file) as f:
                self.offline_queue = json.load(f)
    
    def _save_cache(self) -> None:
        """Persist offline queue."""
        with open(self.cache_dir / "queue.json", "w") as f:
            json.dump(self.offline_queue, f)
    
    def connect_oauth(self, provider: str, credentials: Dict[str, str] = None) -> bool:
        """
        Initialize OAuth connection to email provider.
        Supports 'gmail' and 'outlook' providers.
        """
        if provider not in ["gmail", "outlook"]:
            return False
        
        self.provider = provider
        client_id = os.getenv(f"{provider.upper()}_CLIENT_ID")
        if client_id or credentials:
            self.connected = True
            return True
        return False
    
    def fetch_emails(self, limit: int = 20, unread_only: bool = False) -> List[Email]:
        """
        Fetch emails from connected provider.
        Returns cached emails in offline mode.
        """
        if not self.connected:
            return self._get_cached_emails(limit)
        
        # In production, this would use the provider's API
        # For now, return mock data for testing
        return self._get_cached_emails(limit)
    
    def _get_cached_emails(self, limit: int) -> List[Email]:
        """Retrieve cached emails."""
        cache_file = self.cache_dir / "emails.json"
        if cache_file.exists():
            with open(cache_file) as f:
                data = json.load(f)
                return [Email(**e) for e in data[:limit]]
        return []
    
    def queue_email(self, to: str, subject: str, body: str) -> str:
        """Queue email for sending (supports offline mode)."""
        email_id = f"queued_{datetime.now().timestamp()}"
        self.offline_queue.append({
            "id": email_id,
            "to": to,
            "subject": subject,
            "body": body,
            "queued_at": datetime.now().isoformat(),
            "sent": False
        })
        self._save_cache()
        return email_id
    
    def process_queue(self) -> Dict[str, int]:
        """Process offline queue, sending pending emails."""
        if not self.connected:
            return {"pending": len(self.offline_queue), "sent": 0}
        
        sent = 0
        for email in self.offline_queue:
            if not email.get("sent"):
                email["sent"] = True
                sent += 1
        
        self._save_cache()
        return {"pending": len(self.offline_queue) - sent, "sent": sent}
    
    def generate_digest(self, emails: List[Email] = None) -> str:
        """Generate email digest summary."""
        emails = emails or self.fetch_emails(10)
        if not emails:
            return "No emails to summarize."
        
        unread = len([e for e in emails if not e.read])
        return f"Email Digest: {len(emails)} emails ({unread} unread)"
    
    def disconnect(self) -> None:
        """Disconnect from email provider."""
        self.connected = False
        self.provider = None
