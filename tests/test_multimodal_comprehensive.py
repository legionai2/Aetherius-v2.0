"""
Comprehensive tests for jarvis/classes/multimodal.py
Targets: MediaType, MediaAsset, ImageAnalyzer
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestMultimodalImport:
    """Test multimodal module imports."""
    
    def test_multimodal_import(self):
        from jarvis.classes import multimodal
        assert multimodal is not None
    
    def test_media_type_import(self):
        from jarvis.classes.multimodal import MediaType
        assert MediaType is not None
    
    def test_media_asset_import(self):
        from jarvis.classes.multimodal import MediaAsset
        assert MediaAsset is not None
    
    def test_image_analyzer_import(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        assert ImageAnalyzer is not None
    
    def test_multimodal_enabled(self):
        from jarvis.classes.multimodal import MULTIMODAL_ENABLED
        assert isinstance(MULTIMODAL_ENABLED, bool)


class TestMediaType:
    """Test MediaType enum."""
    
    def test_image_type(self):
        from jarvis.classes.multimodal import MediaType
        assert MediaType.IMAGE.value == "image"
    
    def test_audio_type(self):
        from jarvis.classes.multimodal import MediaType
        assert MediaType.AUDIO.value == "audio"
    
    def test_video_type(self):
        from jarvis.classes.multimodal import MediaType
        assert MediaType.VIDEO.value == "video"
    
    def test_document_type(self):
        from jarvis.classes.multimodal import MediaType
        assert MediaType.DOCUMENT.value == "document"


class TestMediaAsset:
    """Test MediaAsset dataclass."""
    
    def test_basic_asset(self):
        from jarvis.classes.multimodal import MediaAsset, MediaType
        asset = MediaAsset(
            path="/test/image.jpg",
            media_type=MediaType.IMAGE
        )
        assert asset.path == "/test/image.jpg"
        assert asset.media_type == MediaType.IMAGE
    
    def test_asset_defaults(self):
        from jarvis.classes.multimodal import MediaAsset, MediaType
        asset = MediaAsset(
            path="/test/audio.mp3",
            media_type=MediaType.AUDIO
        )
        assert asset.mime_type == ""
        assert asset.size_bytes == 0
        assert asset.metadata == {}
    
    def test_asset_with_metadata(self):
        from jarvis.classes.multimodal import MediaAsset, MediaType
        asset = MediaAsset(
            path="/test/doc.pdf",
            media_type=MediaType.DOCUMENT,
            metadata={"author": "Test"}
        )
        assert asset.metadata["author"] == "Test"


class TestImageAnalyzer:
    """Test ImageAnalyzer class."""
    
    def test_init(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        analyzer = ImageAnalyzer()
        assert analyzer is not None
    
    def test_supported_formats(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        analyzer = ImageAnalyzer()
        assert ".jpg" in analyzer.SUPPORTED_FORMATS
        assert ".png" in analyzer.SUPPORTED_FORMATS
        assert ".gif" in analyzer.SUPPORTED_FORMATS
    
    def test_is_supported_jpg(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        analyzer = ImageAnalyzer()
        assert analyzer.is_supported("/test/image.jpg") is True
    
    def test_is_supported_png(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        analyzer = ImageAnalyzer()
        assert analyzer.is_supported("/test/image.png") is True
    
    def test_is_not_supported(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        analyzer = ImageAnalyzer()
        assert analyzer.is_supported("/test/file.xyz") is False
    
    def test_extract_text_no_ocr(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        analyzer = ImageAnalyzer()
        analyzer._ocr_available = False
        result = analyzer.extract_text("/test/image.jpg")
        assert result == ""
    
    def test_cache_initialization(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        analyzer = ImageAnalyzer()
        assert analyzer._cache == {}


class TestOCRCheck:
    """Test OCR availability checking."""
    
    def test_check_ocr(self):
        from jarvis.classes.multimodal import ImageAnalyzer
        analyzer = ImageAnalyzer()
        result = analyzer._check_ocr()
        assert isinstance(result, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
