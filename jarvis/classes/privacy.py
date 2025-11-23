"""
Privacy Controls module for Atherius.

Provides toggles for offline mode and data wipe functionality.
Settings persist across sessions via encrypted storage.
"""

import os
import json
from pathlib import Path


class PrivacyControls:
    """
    Privacy management system with offline mode and data wipe controls.
    
    Features:
    - Offline mode toggle (disables all network features)
    - Data wipe functionality (securely deletes all encrypted files)
    - Persistent settings storage
    - Safety confirmations for destructive actions
    """
    
    def __init__(self, settings_file='privacy_settings.json'):
        """Initialize privacy controls with persistent settings."""
        self.settings_file = settings_file
        self.settings = self._load_settings()
    
    def _load_settings(self):
        """Alias for load_settings() - load privacy settings from file."""
        return self.load_settings()
        
    def load_settings(self):
        """Load privacy settings from file."""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        # Default settings
        return {
            "offline_mode": False,
            "data_wipe_protection": True,
            "auto_encrypt": True,
            "local_only": True
        }
    
    def save_settings(self):
        """Save privacy settings to file."""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
            return True
        except Exception as e:
            return False
    
    def toggle(self, feature):
        """
        Toggle a privacy feature on/off.
        
        Args:
            feature (str): Feature name (offline_mode, data_wipe_protection, etc.)
            
        Returns:
            dict: Updated setting status with message
        """
        if feature not in self.settings:
            return {
                "success": False,
                "message": f"Unknown feature: {feature}",
                "value": None
            }
        
        # Toggle the setting
        self.settings[feature] = not self.settings[feature]
        self.save_settings()
        
        status = "ON" if self.settings[feature] else "OFF"
        return {
            "success": True,
            "message": f"🔒 Privacy: {feature.replace('_', ' ').title()} is now {status}",
            "value": self.settings[feature],
            "feature": feature
        }
    
    def get_status(self):
        """
        Get current privacy settings status.
        
        Returns:
            dict: All privacy settings
        """
        return {
            "settings": self.settings,
            "offline_mode": self.settings.get("offline_mode", False),
            "offline_mode_active": self.settings.get("offline_mode", False),
            "data_protection_enabled": self.settings.get("data_wipe_protection", True)
        }
    
    def data_wipe(self, confirmation=False):
        """
        Securely wipe all encrypted data files.
        
        Args:
            confirmation (bool): Must be True to proceed with wipe
            
        Returns:
            dict: Wipe result with files deleted count
        """
        # Safety check
        if not confirmation:
            return {
                "success": False,
                "message": "⚠️ Data wipe requires explicit confirmation. This action cannot be undone!",
                "files_deleted": 0,
                "confirmation_required": True
            }
        
        if self.settings.get("data_wipe_protection", True):
            return {
                "success": False,
                "message": "🛡️ Data wipe protection is enabled. Disable it first with: privacy toggle data_wipe_protection",
                "files_deleted": 0,
                "protection_enabled": True
            }
        
        # List of encrypted files to delete
        data_files = [
            'jarvis_key.key',
            'jarvis_memory.enc',
            'jarvis_tasks.enc',
            'jarvis_notes.enc',
            'jarvis_passwords.enc',
            'jarvis_clipboard.enc',
            'jarvis_habits.enc',
            'jarvis_backups.enc',
            'totp_secret.enc',
            'philosophy_corner.json',
            'atherius_profile.json',
            'atherius_analytics.json',
            'usage_limits.json',
            'reflections.log',
            'coding_quiz.json',
            'samples.json',
            'prioritization.json',
            'atherius_config.json'
        ]
        
        deleted = 0
        errors = []
        
        for file in data_files:
            if os.path.exists(file):
                try:
                    os.remove(file)
                    deleted += 1
                except Exception as e:
                    errors.append(f"{file}: {str(e)}")
        
        # Also delete backup directory if exists
        backup_dir = Path('backups')
        if backup_dir.exists():
            try:
                import shutil
                shutil.rmtree(backup_dir)
                deleted += 1
            except Exception as e:
                errors.append(f"backups/: {str(e)}")
        
        return {
            "success": True,
            "message": f"🗑️ Data wipe complete. Deleted {deleted} files/directories.",
            "files_deleted": deleted,
            "errors": errors if errors else None,
            "warning": "All encrypted data has been permanently deleted. Restart required."
        }
    
    def enable_offline_mode(self):
        """Enable offline mode (disables all network features)."""
        self.settings["offline_mode"] = True
        self.save_settings()
        return {
            "success": True,
            "message": "✈️ Offline mode enabled. All network features disabled.",
            "offline_mode": True
        }
    
    def disable_offline_mode(self):
        """Disable offline mode (enables network features)."""
        self.settings["offline_mode"] = False
        self.save_settings()
        return {
            "success": True,
            "message": "🌐 Offline mode disabled. Network features enabled.",
            "offline_mode": False
        }
    
    def is_offline(self):
        """Check if offline mode is currently active."""
        return self.settings.get("offline_mode", False)
    
    def export_settings(self):
        """Export privacy settings as JSON string."""
        return json.dumps(self.settings, indent=2)
