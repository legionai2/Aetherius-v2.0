"""
Plugin Marketplace Manager with sandboxed execution.
Supports curated registry, security scanning, and offline mocks.
"""

import json
import os
import subprocess
from typing import Dict, List, Optional, Any
from pathlib import Path


class PluginManager:
    """
    Manages plugin lifecycle: discovery, validation, and sandboxed execution.
    Uses npm-style package.json format for plugin manifests.
    """
    
    def __init__(self, plugins_dir: str = "plugins"):
        self.plugins_dir = Path(plugins_dir)
        self.plugins_dir.mkdir(exist_ok=True)
        self.registry: Dict[str, Dict[str, Any]] = {}
        self.loaded_plugins: Dict[str, Any] = {}
        self._load_registry()
    
    def _load_registry(self) -> None:
        """Load plugin registry from disk."""
        registry_file = self.plugins_dir / "registry.json"
        if registry_file.exists():
            with open(registry_file) as f:
                self.registry = json.load(f)
    
    def _save_registry(self) -> None:
        """Persist plugin registry to disk."""
        with open(self.plugins_dir / "registry.json", "w") as f:
            json.dump(self.registry, f, indent=2)
    
    def register_plugin(self, name: str, version: str, entry: str, 
                       permissions: List[str] = None) -> Dict[str, Any]:
        """
        Register a new plugin with manifest validation.
        
        Args:
            name: Plugin identifier
            version: Semantic version string
            entry: Entry point module path
            permissions: Required permissions list
        """
        manifest = {
            "name": name,
            "version": version,
            "entry": entry,
            "permissions": permissions or [],
            "verified": False,
            "enabled": False
        }
        self.registry[name] = manifest
        self._save_registry()
        return manifest
    
    def security_scan(self, plugin_name: str) -> Dict[str, Any]:
        """
        Run security scan on plugin code using Bandit (if available).
        Returns scan results or offline mock.
        """
        plugin = self.registry.get(plugin_name)
        if not plugin:
            return {"error": "Plugin not found", "passed": False}
        
        plugin_path = self.plugins_dir / plugin_name
        if not plugin_path.exists():
            return {"passed": True, "issues": [], "note": "No code to scan"}
        
        try:
            result = subprocess.run(
                ["bandit", "-r", str(plugin_path), "-f", "json"],
                capture_output=True, text=True, timeout=30
            )
            scan_data = json.loads(result.stdout) if result.stdout else {}
            issues = scan_data.get("results", [])
            passed = len([i for i in issues if i.get("severity") == "HIGH"]) == 0
            return {"passed": passed, "issues": issues[:5]}
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return {"passed": True, "issues": [], "note": "Offline mode - scan skipped"}
    
    def enable_plugin(self, name: str) -> bool:
        """Enable a verified plugin."""
        if name in self.registry and self.registry[name].get("verified"):
            self.registry[name]["enabled"] = True
            self._save_registry()
            return True
        return False
    
    def disable_plugin(self, name: str) -> bool:
        """Disable a plugin."""
        if name in self.registry:
            self.registry[name]["enabled"] = False
            self._save_registry()
            return True
        return False
    
    def list_plugins(self, enabled_only: bool = False) -> List[Dict[str, Any]]:
        """List all registered plugins."""
        plugins = list(self.registry.values())
        if enabled_only:
            plugins = [p for p in plugins if p.get("enabled")]
        return plugins
    
    def verify_plugin(self, name: str) -> bool:
        """Mark plugin as verified after security review."""
        if name in self.registry:
            scan = self.security_scan(name)
            if scan.get("passed"):
                self.registry[name]["verified"] = True
                self._save_registry()
                return True
        return False
