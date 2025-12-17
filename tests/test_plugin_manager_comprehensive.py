"""
Comprehensive tests for jarvis/classes/plugin_manager.py
Targets: PluginManager, PluginManifest, MARKETPLACE_CATEGORIES, BUILTIN_PLUGINS
"""

import pytest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from pathlib import Path


class TestPluginManagerImport:
    """Test plugin_manager module imports."""
    
    def test_plugin_manager_import(self):
        from jarvis.classes import plugin_manager
        assert plugin_manager is not None
    
    def test_plugin_manager_class_import(self):
        from jarvis.classes.plugin_manager import PluginManager
        assert PluginManager is not None
    
    def test_plugin_manifest_import(self):
        from jarvis.classes.plugin_manager import PluginManifest
        assert PluginManifest is not None
    
    def test_marketplace_categories_import(self):
        from jarvis.classes.plugin_manager import MARKETPLACE_CATEGORIES
        assert isinstance(MARKETPLACE_CATEGORIES, list)
        assert len(MARKETPLACE_CATEGORIES) > 0
    
    def test_builtin_plugins_import(self):
        from jarvis.classes.plugin_manager import BUILTIN_PLUGINS
        assert isinstance(BUILTIN_PLUGINS, dict)


class TestMarketplaceCategories:
    """Test marketplace categories."""
    
    def test_contains_coding_assistant(self):
        from jarvis.classes.plugin_manager import MARKETPLACE_CATEGORIES
        assert "coding-assistant" in MARKETPLACE_CATEGORIES
    
    def test_contains_productivity(self):
        from jarvis.classes.plugin_manager import MARKETPLACE_CATEGORIES
        assert "productivity" in MARKETPLACE_CATEGORIES
    
    def test_contains_integration(self):
        from jarvis.classes.plugin_manager import MARKETPLACE_CATEGORIES
        assert "integration" in MARKETPLACE_CATEGORIES


class TestBuiltinPlugins:
    """Test builtin plugins definitions."""
    
    def test_code_assist_exists(self):
        from jarvis.classes.plugin_manager import BUILTIN_PLUGINS
        assert "aetherius-code-assist" in BUILTIN_PLUGINS
    
    def test_summarizer_exists(self):
        from jarvis.classes.plugin_manager import BUILTIN_PLUGINS
        assert "aetherius-summarizer" in BUILTIN_PLUGINS
    
    def test_builtin_plugins_have_required_fields(self):
        from jarvis.classes.plugin_manager import BUILTIN_PLUGINS
        for name, plugin in BUILTIN_PLUGINS.items():
            assert "name" in plugin
            assert "version" in plugin
            assert "entry" in plugin


class TestPluginManifest:
    """Test PluginManifest dataclass."""
    
    def test_required_fields(self):
        from jarvis.classes.plugin_manager import PluginManifest
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            entry="test.plugin"
        )
        assert manifest.name == "test-plugin"
        assert manifest.version == "1.0.0"
        assert manifest.entry == "test.plugin"
    
    def test_default_values(self):
        from jarvis.classes.plugin_manager import PluginManifest
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            entry="test.plugin"
        )
        assert manifest.description == ""
        assert manifest.category == "utility"
        assert manifest.author == "Unknown"
        assert manifest.verified is False
        assert manifest.enabled is False
    
    def test_post_init(self):
        from jarvis.classes.plugin_manager import PluginManifest
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            entry="test.plugin"
        )
        assert manifest.permissions == []
        assert manifest.dependencies == []
        assert manifest.created_at != ""
        assert manifest.updated_at != ""


class TestPluginManagerInit:
    """Test PluginManager initialization."""
    
    def test_init_creates_directory(self):
        from jarvis.classes.plugin_manager import PluginManager
        with tempfile.TemporaryDirectory() as tmpdir:
            plugins_dir = os.path.join(tmpdir, "plugins")
            pm = PluginManager(plugins_dir)
            assert os.path.exists(plugins_dir)
    
    def test_init_loads_registry(self):
        from jarvis.classes.plugin_manager import PluginManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = PluginManager(tmpdir)
            assert pm.registry is not None


class TestPluginManagerOperations:
    """Test PluginManager operations."""
    
    @pytest.fixture
    def plugin_manager(self):
        from jarvis.classes.plugin_manager import PluginManager
        with tempfile.TemporaryDirectory() as tmpdir:
            yield PluginManager(tmpdir)
    
    def test_list_plugins(self, plugin_manager):
        if hasattr(plugin_manager, 'list_plugins'):
            plugins = plugin_manager.list_plugins()
            assert isinstance(plugins, (list, dict))
    
    def test_get_plugin(self, plugin_manager):
        if hasattr(plugin_manager, 'get_plugin'):
            result = plugin_manager.get_plugin("nonexistent")
            assert result is None
    
    def test_is_verified(self, plugin_manager):
        if hasattr(plugin_manager, 'is_verified'):
            result = plugin_manager.is_verified("unknown")
            assert result is False


class TestPluginDiscovery:
    """Test plugin discovery."""
    
    def test_load_registry(self):
        from jarvis.classes.plugin_manager import PluginManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = PluginManager(tmpdir)
            if hasattr(pm, '_load_registry'):
                pm._load_registry()
                assert pm.registry is not None


class TestPluginValidation:
    """Test plugin validation."""
    
    def test_validate_manifest(self):
        from jarvis.classes.plugin_manager import PluginManager, PluginManifest
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = PluginManager(tmpdir)
            manifest = PluginManifest(
                name="test",
                version="1.0.0",
                entry="test.entry"
            )
            if hasattr(pm, 'validate_manifest'):
                result = pm.validate_manifest(manifest)
                assert isinstance(result, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
