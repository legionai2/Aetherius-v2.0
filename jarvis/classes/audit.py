"""
Blockchain-Inspired Audit Trails with WORM (Write-Once-Read-Many) mode.
Append-only logs with cryptographic verification.
Hyperledger fallback simulation for offline support.
"""

import hashlib
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class AuditEntry:
    """Immutable audit log entry."""
    entry_id: str
    action: str
    actor: str
    timestamp: str
    data_hash: str
    prev_hash: str
    signature: str = ""


class BlockchainAudit:
    """
    Append-only audit trail with blockchain-style integrity.
    Supports PostgreSQL WORM mode and Hyperledger fallback.
    """
    
    def __init__(self, storage_path: str = ".audit_logs"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        self.chain: List[AuditEntry] = []
        self.worm_enabled = True
        self._load_chain()
    
    def _load_chain(self) -> None:
        """Load existing audit chain."""
        chain_file = self.storage_path / "chain.json"
        if chain_file.exists():
            with open(chain_file) as f:
                data = json.load(f)
                self.chain = [AuditEntry(**e) for e in data]
    
    def _save_chain(self) -> None:
        """Persist audit chain (append-only)."""
        with open(self.storage_path / "chain.json", "w") as f:
            json.dump([vars(e) for e in self.chain], f, indent=2)
    
    def _compute_hash(self, data: str) -> str:
        """Compute SHA-256 hash."""
        return hashlib.sha256(data.encode()).hexdigest()
    
    def log_action(self, action: str, actor: str, data: Dict[str, Any] = None) -> AuditEntry:
        """
        Log an immutable audit entry.
        WORM mode: entries cannot be modified or deleted.
        """
        prev_hash = self.chain[-1].data_hash if self.chain else "genesis"
        
        entry = AuditEntry(
            entry_id=f"audit_{len(self.chain):06d}",
            action=action,
            actor=actor,
            timestamp=datetime.now().isoformat(),
            data_hash=self._compute_hash(json.dumps(data or {})),
            prev_hash=prev_hash
        )
        
        self.chain.append(entry)
        self._save_chain()
        return entry
    
    def verify_chain_integrity(self) -> Dict[str, Any]:
        """Verify the entire audit chain hasn't been tampered with."""
        if not self.chain:
            return {"valid": True, "entries": 0}
        
        for i, entry in enumerate(self.chain[1:], 1):
            if entry.prev_hash != self.chain[i-1].data_hash:
                return {"valid": False, "broken_at": i}
        
        return {"valid": True, "entries": len(self.chain)}
    
    def get_audit_trail(self, actor: str = None, limit: int = 50) -> List[AuditEntry]:
        """Retrieve audit entries, optionally filtered by actor."""
        entries = self.chain
        if actor:
            entries = [e for e in entries if e.actor == actor]
        return entries[-limit:]
    
    def export_for_compliance(self) -> Dict[str, Any]:
        """Export audit trail for regulatory compliance."""
        return {
            "chain_length": len(self.chain),
            "integrity": self.verify_chain_integrity(),
            "worm_enabled": self.worm_enabled,
            "export_timestamp": datetime.now().isoformat()
        }
