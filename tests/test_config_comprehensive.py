"""
Comprehensive tests for jarvis/classes/config.py
Targets: ConfigManager
"""

import pytest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestConfigImport:
    """Test config module imports."""
    
    def test_config_import(self):
        from jarvis.classes import config
        assert config is not None
    
    def test_config_manager_import(self):
        from jarvis.classes.config import ConfigManager
        assert ConfigManager is not None


class TestConfigManagerInit:
    """Test ConfigManager initialization."""
    
    def test_init_creates_defaults(self):
        from jarvis.classes.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, "config.json")
            cm = ConfigManager(config_file)
            assert cm.settings is not None
            assert 'llm' in cm.settings
    
    def test_init_loads_existing(self):
        from jarvis.classes.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, "config.json")
            with open(config_file, 'w') as f:
                json.dump({"custom": "value"}, f)
            cm = ConfigManager(config_file)
            assert cm.settings.get("custom") == "value"


class TestLoad:
    """Test load method."""
    
    def test_load_defaults(self):
        from jarvis.classes.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmpdir:
            cm = ConfigManager(os.path.join(tmpdir, "nonexistent.json"))
            settings = cm.load()
            assert 'llm' in settings
            assert 'features' in settings
            assert 'ui' in settings


class TestSave:
    """Test save method."""
    
    def test_save(self):
        from jarvis.classes.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, "config.json")
            cm = ConfigManager(config_file)
            cm.settings["test_key"] = "test_value"
            cm.save()
            
            with open(config_file) as f:
                saved = json.load(f)
                assert saved["test_key"] == "test_value"


class TestGet:
    """Test get method."""
    
    def test_get_simple_key(self):
        from jarvis.classes.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmpdir:
            cm = ConfigManager(os.path.join(tmpdir, "config.json"))
            cm.settings["simple"] = "value"
            assert cm.get("simple") == "value"
    
    def test_get_nested_key(self):
        from jarvis.classes.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmpdir:
            cm = ConfigManager(os.path.join(tmpdir, "config.json"))
            result = cm.get("llm.provider")
            assert result is not None
    
    def test_get_default(self):
        from jarvis.classes.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmpdir:
            cm = ConfigManager(os.path.join(tmpdir, "config.json"))
            result = cm.get("nonexistent.key", "default")
            assert result == "default"


class TestSet:
    """Test set method."""
    
    def test_set_value(self):
        from jarvis.classes.config import ConfigManager
        with tempfile.TemporaryDirectory() as tmpdir:
            cm = ConfigManager(os.path.join(tmpdir, "config.json"))
            cm.set("ui.theme", "dark")
            assert cm.get("ui.theme") == "dark"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
