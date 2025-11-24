"""
Offline Sync Queue - Queue local changes for batch sync on reconnect.
Phase 3: Privacy-first offline support with encrypted queue.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any
from cryptography.fernet import Fernet


SYNC_QUEUE_FILE = "sync_queue.enc"


class OfflineSyncQueue:
    """
    Offline sync queue for batch synchronization.
    Queues local changes (tasks, notes, etc.) for sync when online.
    """
    
    def __init__(self, cipher: Fernet):
        """
        Initialize sync queue with encryption.
        
        Args:
            cipher: Fernet cipher for encryption
        """
        self.cipher = cipher
        self.queue = self._load_queue()
    
    def _load_queue(self) -> List[Dict[str, Any]]:
        """Load and decrypt sync queue."""
        if os.path.exists(SYNC_QUEUE_FILE):
            try:
                with open(SYNC_QUEUE_FILE, "rb") as f:
                    data = self.cipher.decrypt(f.read())
                return json.loads(data.decode())
            except Exception:
                return []
        return []
    
    def _save_queue(self):
        """Encrypt and save sync queue."""
        encrypted = self.cipher.encrypt(json.dumps(self.queue).encode())
        with open(SYNC_QUEUE_FILE, "wb") as f:
            f.write(encrypted)
        os.chmod(SYNC_QUEUE_FILE, 0o600)
    
    def add_change(self, module: str, operation: str, data: Dict[str, Any]) -> str:
        """
        Queue a change for sync (Phase 3).
        
        Args:
            module: Module name (tasks, notes, habits, etc.)
            operation: Operation type (create, update, delete)
            data: Change data
            
        Returns:
            str: Change ID
        """
        change = {
            "id": f"{module}_{operation}_{datetime.now().timestamp()}",
            "module": module,
            "operation": operation,
            "data": data,
            "timestamp": datetime.now().isoformat(),
            "synced": False
        }
        
        self.queue.append(change)
        self._save_queue()
        
        return change["id"]
    
    def get_pending(self, module: str = None) -> List[Dict[str, Any]]:
        """
        Get pending changes for sync.
        
        Args:
            module: Optional module filter
            
        Returns:
            list: Pending changes
        """
        pending = [c for c in self.queue if not c.get("synced", False)]
        
        if module:
            pending = [c for c in pending if c["module"] == module]
        
        return pending
    
    def mark_synced(self, change_id: str) -> bool:
        """
        Mark change as synced.
        
        Args:
            change_id: Change ID to mark
            
        Returns:
            bool: Success status
        """
        for change in self.queue:
            if change["id"] == change_id:
                change["synced"] = True
                change["synced_at"] = datetime.now().isoformat()
                self._save_queue()
                return True
        
        return False
    
    def clear_synced(self) -> int:
        """
        Clear synced changes from queue.
        
        Returns:
            int: Number of changes cleared
        """
        before_count = len(self.queue)
        self.queue = [c for c in self.queue if not c.get("synced", False)]
        self._save_queue()
        
        return before_count - len(self.queue)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get sync queue statistics.
        
        Returns:
            dict: Queue stats
        """
        pending = [c for c in self.queue if not c.get("synced", False)]
        synced = [c for c in self.queue if c.get("synced", False)]
        
        # Group by module
        modules = {}
        for change in pending:
            module = change["module"]
            modules[module] = modules.get(module, 0) + 1
        
        return {
            "total_changes": len(self.queue),
            "pending": len(pending),
            "synced": len(synced),
            "by_module": modules,
            "oldest_pending": pending[0]["timestamp"] if pending else None
        }
    
    def format_stats(self) -> str:
        """
        Format sync stats for display.
        
        Returns:
            str: Formatted stats
        """
        stats = self.get_stats()
        
        output = f"""🔄 **Offline Sync Queue Status**
{'=' * 50}
Total Changes: {stats['total_changes']}
Pending: {stats['pending']}
Synced: {stats['synced']}
"""
        
        if stats['by_module']:
            output += "\n**Pending by Module:**\n"
            for module, count in stats['by_module'].items():
                output += f"  • {module}: {count}\n"
        
        if stats['oldest_pending']:
            output += f"\nOldest Pending: {stats['oldest_pending']}\n"
        
        output += "=" * 50
        return output
