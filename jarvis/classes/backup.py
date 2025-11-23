"""
Auto-Backup & Sync Module for Atherius
Handles automatic backups of encrypted data files to cloud storage
"""

import os
import shutil
import requests
from datetime import datetime
from typing import Optional

class BackupSync:
    """Manages automatic backups and cloud sync for encrypted data files"""
    
    def __init__(self, backup_dir: str = "backups", cloud_url: Optional[str] = None):
        """
        Initialize backup manager
        
        Args:
            backup_dir: Local directory for backups
            cloud_url: Optional cloud endpoint for sync (e.g., webhook URL)
        """
        self.backup_dir = backup_dir
        self.cloud_url = cloud_url or os.getenv("BACKUP_WEBHOOK_URL")
        
        # Create backup directory if it doesn't exist
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
        
        # Files to backup (all encrypted data)
        self.backup_files = [
            "jarvis_memory.enc",
            "jarvis_tasks.enc",
            "jarvis_notes.enc",
            "jarvis_passwords.enc",
            "jarvis_clipboard.enc",
            "jarvis_habits.enc",
            "philosophy_corner.json",
            "atherius_profile.json",
            "atherius_analytics.json",
            "usage_limits.json",
            "reflections.log"
        ]
    
    def create_local_backup(self) -> str:
        """
        Create timestamped local backup of all data files
        
        Returns:
            Path to backup directory
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(self.backup_dir, f"backup_{timestamp}")
        os.makedirs(backup_path, exist_ok=True)
        
        backed_up = []
        for filename in self.backup_files:
            if os.path.exists(filename):
                shutil.copy2(filename, os.path.join(backup_path, filename))
                backed_up.append(filename)
        
        return f"✅ Backup created: {backup_path} ({len(backed_up)} files)"
    
    def sync_to_cloud(self, file_path: str) -> str:
        """
        Upload file to cloud endpoint (webhook, API, etc.)
        
        Args:
            file_path: Path to file to sync
            
        Returns:
            Status message
        """
        if not self.cloud_url:
            return "⚠️ No cloud URL configured. Set BACKUP_WEBHOOK_URL environment variable."
        
        if not os.path.exists(file_path):
            return f"❌ File not found: {file_path}"
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': (os.path.basename(file_path), f)}
                response = requests.post(self.cloud_url, files=files, timeout=10)
            
            if response.status_code == 200:
                return f"☁️ Synced to cloud: {os.path.basename(file_path)}"
            else:
                return f"⚠️ Sync failed (HTTP {response.status_code}): {response.text[:100]}"
        
        except requests.exceptions.RequestException as e:
            return f"❌ Network error during sync: {str(e)[:100]}"
    
    def sync_to_webhook(self, webhook_url: str, filename: str, data: bytes) -> str:
        """
        Upload data to webhook URL (alias for test compatibility).
        
        Args:
            webhook_url: URL to send data to
            filename: Name of file
            data: File data bytes
            
        Returns:
            Status message
        """
        try:
            files = {'file': (filename, data)}
            response = requests.post(webhook_url, files=files, timeout=10)
            
            if response.status_code == 200:
                return f"☁️ Synced to webhook: {filename}"
            else:
                return f"⚠️ Sync failed (HTTP {response.status_code}): {response.text[:100]}"
        
        except requests.exceptions.RequestException as e:
            return f"❌ Network error during sync: {str(e)[:100]}"
    
    def sync_all_to_cloud(self) -> str:
        """
        Sync all encrypted data files to cloud
        
        Returns:
            Summary of sync results
        """
        if not self.cloud_url:
            return "⚠️ No cloud URL configured. Set BACKUP_WEBHOOK_URL for cloud sync.\nLocal backups still available via 'backup local'."
        
        results = []
        for filename in self.backup_files:
            if os.path.exists(filename):
                result = self.sync_to_cloud(filename)
                results.append(result)
        
        return "\n".join(results) if results else "No files to sync."
    
    def restore_from_backup(self, backup_name: str) -> str:
        """
        Restore files from a specific backup
        
        Args:
            backup_name: Name of backup folder (e.g., "backup_20250120_143000")
            
        Returns:
            Status message
        """
        backup_path = os.path.join(self.backup_dir, backup_name)
        
        if not os.path.exists(backup_path):
            return f"❌ Backup not found: {backup_name}"
        
        restored = []
        for filename in os.listdir(backup_path):
            src = os.path.join(backup_path, filename)
            if os.path.isfile(src):
                shutil.copy2(src, filename)
                restored.append(filename)
        
        return f"✅ Restored {len(restored)} files from {backup_name}"
    
    def list_backups(self) -> str:
        """
        List all available local backups
        
        Returns:
            Formatted list of backups
        """
        if not os.path.exists(self.backup_dir):
            return "No backups found."
        
        backups = sorted([d for d in os.listdir(self.backup_dir) 
                         if os.path.isdir(os.path.join(self.backup_dir, d))],
                        reverse=True)
        
        if not backups:
            return "No backups found."
        
        output = ["📦 Available Backups:"]
        for backup in backups:
            backup_path = os.path.join(self.backup_dir, backup)
            file_count = len([f for f in os.listdir(backup_path) 
                            if os.path.isfile(os.path.join(backup_path, f))])
            
            # Parse timestamp from backup name
            try:
                timestamp = backup.replace("backup_", "")
                date_str = f"{timestamp[:8]} {timestamp[9:11]}:{timestamp[11:13]}:{timestamp[13:15]}"
                output.append(f"  • {backup} ({file_count} files) - {date_str}")
            except:
                output.append(f"  • {backup} ({file_count} files)")
        
        return "\n".join(output)
    
    def auto_backup_on_shutdown(self) -> str:
        """
        Create backup before shutdown (call this in exit handler)
        
        Returns:
            Status message
        """
        local_result = self.create_local_backup()
        
        # Clean old backups (keep last 10)
        self.cleanup_old_backups(keep=10)
        
        return local_result
    
    def cleanup_old_backups(self, keep: int = 10) -> None:
        """
        Remove old backups, keeping only the most recent N
        
        Args:
            keep: Number of backups to keep
        """
        if not os.path.exists(self.backup_dir):
            return
        
        backups = sorted([d for d in os.listdir(self.backup_dir) 
                         if os.path.isdir(os.path.join(self.backup_dir, d))],
                        reverse=True)
        
        # Remove old backups
        for old_backup in backups[keep:]:
            old_path = os.path.join(self.backup_dir, old_backup)
            shutil.rmtree(old_path)
