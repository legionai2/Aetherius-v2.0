"""
Key Bindings Manager with encrypted storage and conflict detection.
Provides customizable keyboard shortcuts for Aetherius actions.
"""

import os
import json
import re
import bleach
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from cryptography.fernet import Fernet
from ..logger import get_logger

logger = get_logger(__name__)

KEYBINDS_ENABLED = os.getenv("AETHERIUS_KEYBINDS_ENABLED", "1") == "1"
KEYBINDS_FILE = os.path.join("data", "keybindings.enc")

SAFE_KEYS = {
    'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm',
    'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
    '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
    'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12',
    'enter', 'escape', 'space', 'tab', 'backspace', 'delete', 'insert',
    'home', 'end', 'pageup', 'pagedown',
    'arrowup', 'arrowdown', 'arrowleft', 'arrowright',
    '/', '[', ']', '\\', ';', "'", ',', '.', '-', '=', '`'
}

MODIFIERS = {'ctrl', 'alt', 'shift', 'meta'}

RESERVED_BROWSER_SHORTCUTS = {
    'ctrl+t', 'ctrl+n', 'ctrl+w', 'ctrl+q', 'ctrl+tab',
    'ctrl+shift+tab', 'ctrl+r', 'ctrl+l', 'ctrl+d',
    'alt+f4', 'f5', 'f11', 'ctrl+f', 'ctrl+g',
    'ctrl+p', 'ctrl+s', 'ctrl+a', 'ctrl+c', 'ctrl+v', 'ctrl+x', 'ctrl+z'
}

DEFAULT_BINDINGS = {
    "quick_chat": {
        "action": "quick_chat",
        "bind": "q",
        "description": "Quick open chat input",
        "category": "navigation"
    },
    "open_tasks": {
        "action": "open_tasks",
        "bind": "ctrl+shift+t",
        "description": "Open Tasks tab",
        "category": "navigation"
    },
    "open_notes": {
        "action": "open_notes",
        "bind": "ctrl+shift+n",
        "description": "Open Notes tab",
        "category": "navigation"
    },
    "open_settings": {
        "action": "open_settings",
        "bind": "ctrl+,",
        "description": "Open Settings",
        "category": "navigation"
    },
    "open_shell": {
        "action": "open_shell",
        "bind": "ctrl+`",
        "description": "Open Shell terminal",
        "category": "navigation"
    },
    "open_projects": {
        "action": "open_projects",
        "bind": "ctrl+shift+p",
        "description": "Open Projects tab",
        "category": "navigation"
    },
    "toggle_sidebar": {
        "action": "toggle_sidebar",
        "bind": "ctrl+b",
        "description": "Toggle sidebar visibility",
        "category": "ui"
    },
    "search": {
        "action": "search",
        "bind": "ctrl+k",
        "description": "Open search",
        "category": "tools"
    },
    "new_task": {
        "action": "new_task",
        "bind": "ctrl+shift+a",
        "description": "Create new task",
        "category": "productivity"
    },
    "new_note": {
        "action": "new_note",
        "bind": "ctrl+shift+m",
        "description": "Create new note",
        "category": "productivity"
    },
    "run_ooda": {
        "action": "run_ooda",
        "bind": "ctrl+shift+o",
        "description": "Run OODA analysis on current",
        "category": "ai"
    },
    "voice_input": {
        "action": "voice_input",
        "bind": "ctrl+shift+v",
        "description": "Toggle voice input",
        "category": "input"
    },
    "clear_chat": {
        "action": "clear_chat",
        "bind": "ctrl+shift+c",
        "description": "Clear chat history",
        "category": "chat"
    },
    "send_message": {
        "action": "send_message",
        "bind": "ctrl+enter",
        "description": "Send message in chat",
        "category": "chat"
    },
    "focus_input": {
        "action": "focus_input",
        "bind": "/",
        "description": "Focus on main input",
        "category": "navigation"
    }
}

CATEGORIES = {
    "navigation": "Navigation",
    "ui": "User Interface",
    "tools": "Tools",
    "productivity": "Productivity",
    "ai": "AI Features",
    "input": "Input Methods",
    "chat": "Chat",
    "custom": "Custom"
}


class KeyBindingsManager:
    """Manages keyboard shortcuts with encrypted storage and conflict detection."""
    
    def __init__(self, storage_path: Optional[str] = None):
        self.storage_path = storage_path or KEYBINDS_FILE
        self._bindings: Dict[str, Dict[str, Any]] = {}
        self._key = self._get_or_create_key()
        self._load()
    
    def _get_or_create_key(self) -> bytes:
        """Get or create encryption key."""
        key_file = os.path.join("data", ".keybindings_key")
        os.makedirs("data", exist_ok=True)
        
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            os.chmod(key_file, 0o600)
            return key
    
    def _encrypt(self, data: str) -> bytes:
        """Encrypt data."""
        f = Fernet(self._key)
        return f.encrypt(data.encode('utf-8'))
    
    def _decrypt(self, data: bytes) -> str:
        """Decrypt data."""
        f = Fernet(self._key)
        return f.decrypt(data).decode('utf-8')
    
    def _load(self):
        """Load bindings from encrypted storage."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'rb') as f:
                    encrypted = f.read()
                decrypted = self._decrypt(encrypted)
                self._bindings = json.loads(decrypted)
                logger.debug(f"Loaded {len(self._bindings)} key bindings")
            except Exception as e:
                logger.warning(f"Failed to load keybindings, using defaults: {e}")
                self._bindings = DEFAULT_BINDINGS.copy()
        else:
            self._bindings = DEFAULT_BINDINGS.copy()
            self._save()
    
    def _save(self):
        """Save bindings to encrypted storage."""
        try:
            os.makedirs(os.path.dirname(self.storage_path) or ".", exist_ok=True)
            encrypted = self._encrypt(json.dumps(self._bindings, indent=2))
            with open(self.storage_path, 'wb') as f:
                f.write(encrypted)
            logger.debug(f"Saved {len(self._bindings)} key bindings")
            return True
        except Exception as e:
            logger.error(f"Failed to save keybindings: {e}")
            return False
    
    @staticmethod
    def normalize_bind(bind: str) -> str:
        """Normalize a key binding string (lowercase, sorted modifiers)."""
        if not bind:
            return ""
        
        parts = [p.strip().lower() for p in bind.split('+')]
        modifiers = sorted([p for p in parts if p in MODIFIERS])
        keys = [p for p in parts if p not in MODIFIERS]
        
        return '+'.join(modifiers + keys)
    
    @staticmethod
    def validate_bind(bind: str) -> Tuple[bool, str]:
        """
        Validate a key binding string.
        Returns (is_valid, error_message).
        """
        if not bind or not isinstance(bind, str):
            return False, "Binding cannot be empty"
        
        normalized = KeyBindingsManager.normalize_bind(bind)
        parts = normalized.split('+')
        
        if len(parts) > 4:
            return False, "Too many keys in combination (max 4)"
        
        mods = [p for p in parts if p in MODIFIERS]
        keys = [p for p in parts if p not in MODIFIERS]
        
        if len(keys) == 0:
            return False, "Must include at least one non-modifier key"
        
        if len(keys) > 1:
            return False, "Only one non-modifier key allowed per binding"
        
        key = keys[0]
        if key not in SAFE_KEYS:
            return False, f"Key '{key}' is not allowed"
        
        if normalized in RESERVED_BROWSER_SHORTCUTS:
            return False, f"'{bind}' conflicts with browser shortcut"
        
        return True, ""
    
    def check_conflicts(self, bind: str, exclude_action: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Check for conflicting bindings.
        Returns list of conflicting bindings.
        """
        normalized = self.normalize_bind(bind)
        conflicts = []
        
        for action_id, binding in self._bindings.items():
            if exclude_action and action_id == exclude_action:
                continue
            
            existing_normalized = self.normalize_bind(binding.get('bind', ''))
            if existing_normalized == normalized:
                conflicts.append({
                    "action": action_id,
                    "bind": binding.get('bind', ''),
                    "description": binding.get('description', '')
                })
        
        return conflicts
    
    def get_all(self) -> Dict[str, Dict[str, Any]]:
        """Get all bindings."""
        return self._bindings.copy()
    
    def get(self, action_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific binding by action ID."""
        return self._bindings.get(action_id)
    
    def get_by_category(self, category: str) -> Dict[str, Dict[str, Any]]:
        """Get bindings filtered by category."""
        return {
            k: v for k, v in self._bindings.items()
            if v.get('category') == category
        }
    
    def set(self, action_id: str, bind: str, description: str = "", 
            category: str = "custom", force: bool = False) -> Tuple[bool, str]:
        """
        Set or update a key binding.
        Returns (success, message).
        """
        is_valid, error = self.validate_bind(bind)
        if not is_valid:
            return False, error
        
        normalized = self.normalize_bind(bind)
        
        conflicts = self.check_conflicts(normalized, exclude_action=action_id)
        if conflicts and not force:
            conflict_desc = ", ".join([c['action'] for c in conflicts])
            return False, f"Conflicts with: {conflict_desc}. Use force=true to override."
        
        if conflicts and force:
            for conflict in conflicts:
                if conflict['action'] in self._bindings:
                    self._bindings[conflict['action']]['bind'] = ""
        
        action_id = bleach.clean(action_id)[:50]
        description = bleach.clean(description)[:200]
        
        if action_id in self._bindings:
            self._bindings[action_id]['bind'] = normalized
            self._bindings[action_id]['description'] = description or self._bindings[action_id].get('description', '')
            self._bindings[action_id]['updated_at'] = datetime.now().isoformat()
        else:
            self._bindings[action_id] = {
                "action": action_id,
                "bind": normalized,
                "description": description,
                "category": category if category in CATEGORIES else "custom",
                "created_at": datetime.now().isoformat(),
                "custom": True
            }
        
        self._save()
        return True, f"Binding set: {action_id} -> {normalized}"
    
    def delete(self, action_id: str) -> Tuple[bool, str]:
        """Delete a custom binding (or reset to default if it's a default action)."""
        if action_id not in self._bindings:
            return False, f"Binding '{action_id}' not found"
        
        if action_id in DEFAULT_BINDINGS:
            self._bindings[action_id] = DEFAULT_BINDINGS[action_id].copy()
            self._save()
            return True, f"Binding '{action_id}' reset to default"
        else:
            del self._bindings[action_id]
            self._save()
            return True, f"Binding '{action_id}' deleted"
    
    def reset_all(self) -> Tuple[bool, str]:
        """Reset all bindings to defaults."""
        self._bindings = DEFAULT_BINDINGS.copy()
        self._save()
        return True, "All bindings reset to defaults"
    
    def export_json(self) -> str:
        """Export bindings as JSON string."""
        export_data = {
            "version": "1.0",
            "exported_at": datetime.now().isoformat(),
            "bindings": self._bindings
        }
        return json.dumps(export_data, indent=2)
    
    def import_json(self, json_str: str, merge: bool = False) -> Tuple[bool, str]:
        """
        Import bindings from JSON string.
        If merge=True, merges with existing; otherwise replaces all.
        """
        try:
            data = json.loads(json_str)
            
            if "bindings" not in data:
                return False, "Invalid format: missing 'bindings' key"
            
            bindings = data["bindings"]
            if not isinstance(bindings, dict):
                return False, "Invalid format: 'bindings' must be an object"
            
            validated_bindings = {}
            errors = []
            
            for action_id, binding in bindings.items():
                if not isinstance(binding, dict):
                    continue
                
                bind = binding.get('bind', '')
                if bind:
                    is_valid, error = self.validate_bind(bind)
                    if not is_valid:
                        errors.append(f"{action_id}: {error}")
                        continue
                
                validated_bindings[bleach.clean(action_id)[:50]] = {
                    "action": bleach.clean(action_id)[:50],
                    "bind": self.normalize_bind(bind) if bind else "",
                    "description": bleach.clean(binding.get('description', ''))[:200],
                    "category": binding.get('category', 'custom') if binding.get('category') in CATEGORIES else 'custom',
                    "imported_at": datetime.now().isoformat()
                }
            
            if merge:
                self._bindings.update(validated_bindings)
            else:
                self._bindings = validated_bindings
            
            self._save()
            
            msg = f"Imported {len(validated_bindings)} bindings"
            if errors:
                msg += f" ({len(errors)} skipped due to errors)"
            
            return True, msg
            
        except json.JSONDecodeError:
            return False, "Invalid JSON format"
        except Exception as e:
            return False, f"Import failed: {str(e)}"
    
    def get_bind_for_action(self, action: str) -> Optional[str]:
        """Get the key binding for a specific action."""
        binding = self._bindings.get(action)
        return binding.get('bind') if binding else None
    
    def get_action_for_bind(self, bind: str) -> Optional[str]:
        """Get the action ID for a specific key binding."""
        normalized = self.normalize_bind(bind)
        for action_id, binding in self._bindings.items():
            if self.normalize_bind(binding.get('bind', '')) == normalized:
                return action_id
        return None
    
    def get_categories(self) -> Dict[str, str]:
        """Get all available categories."""
        return CATEGORIES.copy()
    
    def is_enabled(self) -> bool:
        """Check if keybindings feature is enabled."""
        return KEYBINDS_ENABLED
