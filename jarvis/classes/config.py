"""
Configuration Manager for Atherius
Supports YAML config files and runtime customization
"""

import json
import os
from typing import Any, Dict, Optional


class ConfigManager:
    """
    Manage Atherius configuration with YAML/JSON support.
    Note: Using JSON instead of YAML to avoid extra dependency.
    """
    
    def __init__(self, config_file: str = "atherius_config.json"):
        """
        Initialize configuration manager.
        
        Args:
            config_file: Path to config file
        """
        self.config_file = config_file
        self.settings = self.load()
    
    def load(self) -> Dict[str, Any]:
        """Load configuration from file or create defaults"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        # Default configuration
        defaults = {
            "llm": {
                "provider": "grok",
                "model": "grok-3",
                "temperature": 0.7,
                "max_tokens": 1000
            },
            "features": {
                "voice_enabled": True,
                "offline_mode": False,
                "auto_backup": True,
                "analytics": True
            },
            "ui": {
                "theme": "retro_amber",
                "show_onboarding": True,
                "compact_mode": False
            },
            "limits": {
                "free_tier_calls": 50,
                "premium_tier_calls": 500,
                "max_backups": 10
            },
            "plugins": {
                "enabled": [],
                "plugin_dir": "plugins/"
            }
        }
        
        self.save(defaults)
        return defaults
    
    def save(self, settings: Optional[Dict[str, Any]] = None) -> None:
        """
        Save configuration to file.
        
        Args:
            settings: Settings dict to save (uses self.settings if None)
        """
        data = settings if settings is not None else self.settings
        with open(self.config_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-notation key.
        
        Args:
            key: Key path like "llm.provider" or "features.voice_enabled"
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.settings
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> str:
        """
        Set configuration value by dot-notation key.
        
        Args:
            key: Key path like "llm.model"
            value: Value to set
            
        Returns:
            str: Confirmation message
        """
        keys = key.split('.')
        settings = self.settings
        
        # Navigate to parent dict
        for k in keys[:-1]:
            if k not in settings:
                settings[k] = {}
            settings = settings[k]
        
        # Set value
        old_value = settings.get(keys[-1])
        settings[keys[-1]] = value
        self.save()
        
        return f"✅ Updated {key}: {old_value} → {value}"
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration for easy swapping"""
        return self.settings.get('llm', {})
    
    def update_llm_provider(self, provider: str, model: str) -> str:
        """
        Switch LLM provider.
        
        Args:
            provider: Provider name (grok, ollama, openai, etc.)
            model: Model identifier
            
        Returns:
            str: Confirmation message
        """
        self.settings['llm']['provider'] = provider
        self.settings['llm']['model'] = model
        self.save()
        
        return f"🔄 Switched LLM to {provider} ({model})"
    
    def enable_plugin(self, plugin_name: str) -> str:
        """
        Enable a plugin.
        
        Args:
            plugin_name: Name of plugin to enable
            
        Returns:
            str: Status message
        """
        enabled = self.settings.get('plugins', {}).get('enabled', [])
        
        if plugin_name not in enabled:
            enabled.append(plugin_name)
            self.settings.setdefault('plugins', {})['enabled'] = enabled
            self.save()
            return f"✅ Enabled plugin: {plugin_name}"
        else:
            return f"⚠️ Plugin already enabled: {plugin_name}"
    
    def disable_plugin(self, plugin_name: str) -> str:
        """
        Disable a plugin.
        
        Args:
            plugin_name: Name of plugin to disable
            
        Returns:
            str: Status message
        """
        enabled = self.settings.get('plugins', {}).get('enabled', [])
        
        if plugin_name in enabled:
            enabled.remove(plugin_name)
            self.save()
            return f"✅ Disabled plugin: {plugin_name}"
        else:
            return f"⚠️ Plugin not enabled: {plugin_name}"
    
    def export_config(self) -> str:
        """Export configuration as formatted string"""
        output = ["⚙️  Atherius Configuration\n"]
        output.append("=" * 50)
        
        def format_dict(d, indent=0):
            lines = []
            for key, value in d.items():
                if isinstance(value, dict):
                    lines.append(f"{'  ' * indent}{key}:")
                    lines.extend(format_dict(value, indent + 1))
                else:
                    lines.append(f"{'  ' * indent}{key}: {value}")
            return lines
        
        output.extend(format_dict(self.settings))
        return "\n".join(output)
