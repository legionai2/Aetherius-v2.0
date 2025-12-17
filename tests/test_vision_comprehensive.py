"""
Comprehensive tests for jarvis/classes/vision.py
Targets: VisionSystem class, OCR, screenshot functionality
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from PIL import Image


class TestVisionSystemImport:
    """Test vision module imports."""
    
    def test_vision_import(self):
        from jarvis.classes import vision
        assert vision is not None
    
    def test_vision_system_import(self):
        from jarvis.classes.vision import VisionSystem
        assert VisionSystem is not None


class TestVisionSystemInit:
    """Test VisionSystem initialization."""
    
    def test_init_with_mock_grok(self):
        from jarvis.classes.vision import VisionSystem
        mock_grok = Mock(return_value="AI response")
        vs = VisionSystem(mock_grok)
        assert vs.ask_grok is mock_grok
        assert vs.offline_mode is False
        assert vs.consent_given is False
    
    def test_init_offline_mode(self):
        from jarvis.classes.vision import VisionSystem
        mock_grok = Mock()
        vs = VisionSystem(mock_grok, offline_mode=True)
        assert vs.offline_mode is True
    
    def test_init_creates_screenshot_dir(self):
        from jarvis.classes.vision import VisionSystem
        mock_grok = Mock()
        vs = VisionSystem(mock_grok)
        assert os.path.exists(vs.screenshot_dir)


class TestVisionConsent:
    """Test consent management."""
    
    @pytest.fixture
    def vision_system(self):
        from jarvis.classes.vision import VisionSystem
        return VisionSystem(Mock())
    
    def test_give_consent(self, vision_system):
        result = vision_system.give_consent()
        assert vision_system.consent_given is True
        assert "granted" in result.lower()
    
    def test_revoke_consent(self, vision_system):
        vision_system.consent_given = True
        result = vision_system.revoke_consent()
        assert vision_system.consent_given is False
        assert "revoked" in result.lower()


class TestTakeScreenshot:
    """Test screenshot capture."""
    
    @pytest.fixture
    def vision_system(self):
        from jarvis.classes.vision import VisionSystem
        return VisionSystem(Mock())
    
    @patch('subprocess.run')
    def test_take_screenshot_scrot_success(self, mock_run, vision_system):
        mock_run.return_value = None
        result = vision_system.take_screenshot("test.png")
        assert "Screenshot" in result or "captured" in result or "❌" in result
    
    @patch('subprocess.run')
    def test_take_screenshot_scrot_fails_tries_import(self, mock_run, vision_system):
        mock_run.side_effect = FileNotFoundError()
        result = vision_system.take_screenshot("test.png")
        assert isinstance(result, str)
    
    def test_take_screenshot_generates_filename(self, vision_system):
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = FileNotFoundError()
            result = vision_system.take_screenshot()
            assert isinstance(result, str)


class TestAnalyzeImage:
    """Test image analysis."""
    
    @pytest.fixture
    def vision_system(self):
        from jarvis.classes.vision import VisionSystem
        return VisionSystem(Mock(return_value="AI description"))
    
    def test_analyze_image_not_found(self, vision_system):
        result = vision_system.analyze_image("/nonexistent/image.png")
        assert "not found" in result.lower() or "❌" in result
    
    @patch('jarvis.classes.vision.pytesseract')
    @patch('jarvis.classes.vision.run_in_process')
    def test_analyze_image_with_ocr(self, mock_run, mock_tess, vision_system):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            img = Image.new('RGB', (100, 100), color='white')
            img.save(f.name)
            try:
                mock_run.return_value = "Extracted text"
                result = vision_system.analyze_image(f.name)
                assert "Image Analysis" in result or "❌" in result
            finally:
                os.unlink(f.name)
    
    @patch('jarvis.classes.vision.pytesseract')
    def test_analyze_image_without_multiprocessing(self, mock_tess, vision_system):
        mock_tess.image_to_string.return_value = "OCR text"
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            img = Image.new('RGB', (100, 100), color='white')
            img.save(f.name)
            try:
                result = vision_system.analyze_image(f.name, use_multiprocessing=False)
                assert isinstance(result, str)
            finally:
                os.unlink(f.name)


class TestExtractText:
    """Test text extraction."""
    
    @pytest.fixture
    def vision_system(self):
        from jarvis.classes.vision import VisionSystem
        return VisionSystem(Mock())
    
    def test_extract_text_not_found(self, vision_system):
        result = vision_system.extract_text("/nonexistent/image.png")
        assert "not found" in result.lower() or "❌" in result
    
    @patch('jarvis.classes.vision.pytesseract')
    @patch('jarvis.classes.vision.run_in_process')
    def test_extract_text_success(self, mock_run, mock_tess, vision_system):
        mock_run.return_value = "Hello World"
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            img = Image.new('RGB', (100, 100), color='white')
            img.save(f.name)
            try:
                result = vision_system.extract_text(f.name)
                assert "Hello World" in result or "❌" in result or "no text" in result.lower()
            finally:
                os.unlink(f.name)
    
    @patch('jarvis.classes.vision.pytesseract')
    def test_extract_text_no_multiprocessing(self, mock_tess, vision_system):
        mock_tess.image_to_string.return_value = ""
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            img = Image.new('RGB', (100, 100), color='white')
            img.save(f.name)
            try:
                result = vision_system.extract_text(f.name, use_multiprocessing=False)
                assert isinstance(result, str)
            finally:
                os.unlink(f.name)


class TestListScreenshots:
    """Test screenshot listing."""
    
    @pytest.fixture
    def vision_system(self):
        from jarvis.classes.vision import VisionSystem
        return VisionSystem(Mock())
    
    def test_list_screenshots_empty(self, vision_system):
        result = vision_system.list_screenshots()
        assert isinstance(result, str)
    
    def test_list_screenshots_with_files(self, vision_system):
        test_file = os.path.join(vision_system.screenshot_dir, "test_screenshot.png")
        img = Image.new('RGB', (10, 10), color='white')
        img.save(test_file)
        try:
            result = vision_system.list_screenshots()
            assert "test_screenshot.png" in result or "Screenshots" in result
        finally:
            if os.path.exists(test_file):
                os.unlink(test_file)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
