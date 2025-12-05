"""
Tests for Integrations & Multimodal Capabilities (Category 3)

Tests cover:
- Plugin marketplace functionality
- Plugin search, install, uninstall
- Multimodal context management
- Image analyzer
- Audio processor
- Long-term memory
"""

import pytest
import os
import json
from pathlib import Path
from unittest.mock import patch, MagicMock


class TestPluginMarketplace:
    """Test plugin marketplace functionality."""
    
    @pytest.fixture
    def manager(self, tmp_path):
        from jarvis.classes.plugin_manager import PluginManager
        return PluginManager(plugins_dir=str(tmp_path / "plugins"))
    
    def test_init_creates_directory(self, tmp_path):
        from jarvis.classes.plugin_manager import PluginManager
        manager = PluginManager(plugins_dir=str(tmp_path / "new_plugins"))
        assert (tmp_path / "new_plugins").exists()
    
    def test_register_plugin(self, manager):
        result = manager.register_plugin("test-plugin", "1.0.0", "plugins.test")
        assert result["name"] == "test-plugin"
        assert result["version"] == "1.0.0"
        assert result["verified"] == False
    
    def test_list_plugins_empty(self, manager):
        plugins = manager.list_plugins()
        assert isinstance(plugins, list)
    
    def test_list_plugins_with_registered(self, manager):
        manager.register_plugin("plugin1", "1.0.0", "plugins.p1")
        manager.register_plugin("plugin2", "2.0.0", "plugins.p2")
        plugins = manager.list_plugins()
        assert len(plugins) == 2
    
    def test_enable_plugin_requires_verification(self, manager):
        manager.register_plugin("unverified", "1.0.0", "plugins.uv")
        result = manager.enable_plugin("unverified")
        assert result == False
    
    def test_disable_plugin(self, manager):
        manager.register_plugin("to-disable", "1.0.0", "plugins.td")
        manager.registry["to-disable"]["verified"] = True
        manager.registry["to-disable"]["enabled"] = True
        
        result = manager.disable_plugin("to-disable")
        assert result == True
        assert manager.registry["to-disable"]["enabled"] == False
    
    def test_security_scan_no_code(self, manager):
        manager.register_plugin("empty-plugin", "1.0.0", "plugins.empty")
        result = manager.security_scan("empty-plugin")
        assert result["passed"] == True
    
    def test_security_scan_not_found(self, manager):
        result = manager.security_scan("nonexistent")
        assert result["passed"] == False
        assert "error" in result


class TestPluginMarketplaceSearch:
    """Test marketplace search functionality."""
    
    @pytest.fixture
    def manager(self, tmp_path):
        from jarvis.classes.plugin_manager import PluginManager
        return PluginManager(plugins_dir=str(tmp_path / "plugins"))
    
    def test_search_returns_builtin(self, manager):
        results = manager.search_marketplace()
        assert len(results) >= 2
    
    def test_search_by_query(self, manager):
        results = manager.search_marketplace(query="code")
        assert any("code" in r.get("name", "").lower() or 
                  "code" in r.get("description", "").lower() for r in results)
    
    def test_search_by_category(self, manager):
        results = manager.search_marketplace(category="coding-assistant")
        for r in results:
            assert r.get("category") == "coding-assistant"
    
    def test_search_verified_only(self, manager):
        results = manager.search_marketplace(verified_only=True)
        for r in results:
            assert r.get("verified") == True
    
    def test_get_categories(self, manager):
        categories = manager.get_categories()
        assert "coding-assistant" in categories
        assert "productivity" in categories
        assert "integration" in categories


class TestPluginInstallation:
    """Test plugin installation and uninstallation."""
    
    @pytest.fixture
    def manager(self, tmp_path):
        from jarvis.classes.plugin_manager import PluginManager
        return PluginManager(plugins_dir=str(tmp_path / "plugins"))
    
    def test_install_from_manifest(self, manager):
        manifest = {
            "name": "my-plugin",
            "version": "1.0.0",
            "entry": "plugins.my_plugin",
            "description": "Test plugin",
            "category": "utility"
        }
        result = manager.install_from_manifest(manifest)
        assert result == True
        assert "my-plugin" in manager.registry
    
    def test_install_without_name_fails(self, manager):
        manifest = {"version": "1.0.0"}
        result = manager.install_from_manifest(manifest)
        assert result == False
    
    def test_uninstall_plugin(self, manager):
        manager.register_plugin("removable", "1.0.0", "plugins.rm")
        result = manager.uninstall_plugin("removable")
        assert result == True
        assert "removable" not in manager.registry
    
    def test_uninstall_builtin_fails(self, manager):
        result = manager.uninstall_plugin("aetherius-code-assist")
        assert result == False
    
    def test_uninstall_nonexistent(self, manager):
        result = manager.uninstall_plugin("fake-plugin")
        assert result == False


class TestPluginInfo:
    """Test plugin information and rating."""
    
    @pytest.fixture
    def manager(self, tmp_path):
        from jarvis.classes.plugin_manager import PluginManager
        return PluginManager(plugins_dir=str(tmp_path / "plugins"))
    
    def test_get_plugin_info_builtin(self, manager):
        info = manager.get_plugin_info("aetherius-code-assist")
        assert info is not None
        assert info["name"] == "aetherius-code-assist"
    
    def test_get_plugin_info_registered(self, manager):
        manager.register_plugin("info-test", "1.0.0", "plugins.it")
        info = manager.get_plugin_info("info-test")
        assert info is not None
    
    def test_get_plugin_info_not_found(self, manager):
        info = manager.get_plugin_info("nonexistent")
        assert info is None
    
    def test_rate_plugin(self, manager):
        manager.register_plugin("rateable", "1.0.0", "plugins.rate")
        result = manager.rate_plugin("rateable", 4.5)
        assert result == True
        assert manager.registry["rateable"]["rating"] == 4.5
    
    def test_rate_plugin_invalid_rating(self, manager):
        manager.register_plugin("rateable2", "1.0.0", "plugins.rate2")
        result = manager.rate_plugin("rateable2", 10)
        assert result == False
    
    def test_rate_plugin_average(self, manager):
        manager.register_plugin("multi-rate", "1.0.0", "plugins.mr")
        manager.rate_plugin("multi-rate", 5.0)
        manager.rate_plugin("multi-rate", 3.0)
        assert manager.registry["multi-rate"]["rating"] == 4.0


class TestPluginDependencies:
    """Test plugin dependency checking."""
    
    @pytest.fixture
    def manager(self, tmp_path):
        from jarvis.classes.plugin_manager import PluginManager
        return PluginManager(plugins_dir=str(tmp_path / "plugins"))
    
    def test_check_dependencies_satisfied(self, manager):
        manager.register_plugin("base", "1.0.0", "plugins.base")
        manager.registry["base"]["dependencies"] = ["aetherius-code-assist"]
        
        deps = manager.check_dependencies("base")
        assert deps["aetherius-code-assist"] == True
    
    def test_check_dependencies_missing(self, manager):
        manager.register_plugin("needy", "1.0.0", "plugins.needy")
        manager.registry["needy"]["dependencies"] = ["missing-dep"]
        
        deps = manager.check_dependencies("needy")
        assert deps["missing-dep"] == False


class TestPluginStats:
    """Test marketplace statistics."""
    
    @pytest.fixture
    def manager(self, tmp_path):
        from jarvis.classes.plugin_manager import PluginManager
        return PluginManager(plugins_dir=str(tmp_path / "plugins"))
    
    def test_get_stats(self, manager):
        stats = manager.get_stats()
        assert "total_plugins" in stats
        assert "builtin_count" in stats
        assert stats["builtin_count"] == 2


class TestPluginManifestDataclass:
    """Test PluginManifest dataclass."""
    
    def test_manifest_defaults(self):
        from jarvis.classes.plugin_manager import PluginManifest
        
        manifest = PluginManifest(name="test", version="1.0.0", entry="plugins.test")
        assert manifest.description == ""
        assert manifest.category == "utility"
        assert manifest.permissions == []
        assert manifest.verified == False
    
    def test_manifest_custom(self):
        from jarvis.classes.plugin_manager import PluginManifest
        
        manifest = PluginManifest(
            name="custom",
            version="2.0.0",
            entry="plugins.custom",
            category="integration",
            author="Test Author"
        )
        assert manifest.category == "integration"
        assert manifest.author == "Test Author"


class TestImageAnalyzer:
    """Test image analyzer functionality."""
    
    @pytest.fixture
    def analyzer(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        return ImageAnalyzer()
    
    def test_supported_formats(self, analyzer):
        assert analyzer.is_supported("image.jpg")
        assert analyzer.is_supported("photo.PNG")
        assert not analyzer.is_supported("doc.pdf")
    
    def test_encode_base64(self, analyzer, tmp_path):
        test_file = tmp_path / "test.txt"
        test_file.write_bytes(b"test content")
        
        result = analyzer.encode_base64(str(test_file))
        assert len(result) > 0
    
    def test_encode_base64_missing_file(self, analyzer):
        result = analyzer.encode_base64("/nonexistent/file.jpg")
        assert result == ""
    
    def test_extract_text_no_ocr(self, analyzer):
        if not analyzer._ocr_available:
            result = analyzer.extract_text("test.jpg")
            assert result == ""
    
    def test_clear_cache(self, analyzer):
        analyzer._cache["test"] = {"data": "value"}
        analyzer.clear_cache()
        assert len(analyzer._cache) == 0


class TestAudioProcessor:
    """Test audio processor functionality."""
    
    @pytest.fixture
    def processor(self):
        from jarvis.classes.multimodal import AudioProcessor
        return AudioProcessor()
    
    def test_supported_formats(self, processor):
        assert processor.is_supported("audio.wav")
        assert processor.is_supported("sound.MP3")
        assert not processor.is_supported("image.jpg")
    
    def test_transcribe_no_backend(self, processor):
        if not processor._whisper_available and not processor._sr_available:
            result = processor.transcribe("audio.wav")
            assert "unavailable" in result


class TestMultimodalContext:
    """Test multimodal context management."""
    
    @pytest.fixture
    def context(self):
        from jarvis.classes.multimodal import MultimodalContext
        return MultimodalContext()
    
    def test_add_text(self, context):
        result = context.add_text("Hello world", label="greeting")
        assert result == True
    
    def test_add_image_unsupported(self, context):
        result = context.add_image("document.pdf")
        assert result == False
    
    def test_add_audio_unsupported(self, context):
        result = context.add_audio("video.mp4")
        assert result == False
    
    def test_build_prompt(self, context):
        context.add_text("Test content", label="note")
        prompt = context.build_prompt("What is this?")
        assert "What is this?" in prompt
        assert "note" in prompt
        assert "Test content" in prompt
    
    def test_clear(self, context):
        context.add_text("data")
        context.clear()
        summary = context.get_summary()
        assert summary["text"] == 0
    
    def test_get_summary(self, context):
        context.add_text("text1")
        context.add_text("text2")
        summary = context.get_summary()
        assert summary["text"] == 2
        assert summary["images"] == 0


class TestLongTermMemory:
    """Test long-term memory storage."""
    
    @pytest.fixture
    def memory(self):
        from jarvis.classes.multimodal import LongTermMemory
        return LongTermMemory()
    
    def test_store_returns_id(self, memory):
        mem_id = memory.store("Test content")
        assert len(mem_id) == 8
    
    def test_get_memory(self, memory):
        mem_id = memory.store("Retrievable content")
        result = memory.get(mem_id)
        assert result is not None
        assert result["content"] == "Retrievable content"
    
    def test_get_nonexistent(self, memory):
        result = memory.get("fake-id")
        assert result is None
    
    def test_search_memories(self, memory):
        memory.store("Python programming tutorial")
        memory.store("JavaScript basics")
        memory.store("Python data analysis")
        
        results = memory.search("Python")
        assert len(results) == 2
    
    def test_search_empty(self, memory):
        results = memory.search("nothing")
        assert results == []
    
    def test_delete_memory(self, memory):
        mem_id = memory.store("Deletable")
        result = memory.delete(mem_id)
        assert result == True
        assert memory.get(mem_id) is None
    
    def test_delete_nonexistent(self, memory):
        result = memory.delete("fake-id")
        assert result == False
    
    def test_clear(self, memory):
        memory.store("item1")
        memory.store("item2")
        memory.clear()
        stats = memory.get_stats()
        assert stats["total_memories"] == 0
    
    def test_get_stats(self, memory):
        memory.store("text content", content_type="text")
        memory.store("image content", content_type="image")
        
        stats = memory.get_stats()
        assert stats["total_memories"] == 2
        assert stats["types"]["text"] == 1
        assert stats["types"]["image"] == 1


class TestMediaAsset:
    """Test MediaAsset dataclass."""
    
    def test_media_asset_creation(self, tmp_path):
        from jarvis.classes.multimodal import MediaAsset, MediaType
        
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        
        asset = MediaAsset(
            path=str(test_file),
            media_type=MediaType.DOCUMENT
        )
        assert asset.checksum != ""
        assert asset.metadata == {}
    
    def test_media_types(self):
        from jarvis.classes.multimodal import MediaType
        
        assert MediaType.IMAGE.value == "image"
        assert MediaType.AUDIO.value == "audio"
        assert MediaType.VIDEO.value == "video"


class TestGlobalGetters:
    """Test global singleton getters."""
    
    def test_get_image_analyzer(self):
        from jarvis.classes.multimodal import get_image_analyzer
        a1 = get_image_analyzer()
        a2 = get_image_analyzer()
        assert a1 is a2
    
    def test_get_audio_processor(self):
        from jarvis.classes.multimodal import get_audio_processor
        p1 = get_audio_processor()
        p2 = get_audio_processor()
        assert p1 is p2
    
    def test_get_multimodal_context(self):
        from jarvis.classes.multimodal import get_multimodal_context
        c1 = get_multimodal_context()
        c2 = get_multimodal_context()
        assert c1 is c2
