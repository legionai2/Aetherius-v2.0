"""
Comprehensive tests for jarvis/classes/privacy.py
Targets: PrivacyControls class
"""

import pytest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestPrivacyImport:
    """Test privacy module imports."""
    
    def test_privacy_import(self):
        from jarvis.classes import privacy
        assert privacy is not None
    
    def test_privacy_controls_import(self):
        from jarvis.classes.privacy import PrivacyControls
        assert PrivacyControls is not None


class TestPrivacyControlsInit:
    """Test PrivacyControls initialization."""
    
    def test_init_default(self):
        from jarvis.classes.privacy import PrivacyControls
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            try:
                pc = PrivacyControls(f.name)
                assert pc.settings is not None
            finally:
                if os.path.exists(f.name):
                    os.unlink(f.name)
    
    def test_init_creates_defaults(self):
        from jarvis.classes.privacy import PrivacyControls
        pc = PrivacyControls("/nonexistent/file.json")
        assert "offline_mode" in pc.settings
        assert "data_wipe_protection" in pc.settings


class TestLoadSettings:
    """Test settings loading."""
    
    def test_load_existing_settings(self):
        from jarvis.classes.privacy import PrivacyControls
        with tempfile.NamedTemporaryFile(mode='w', suffix=".json", delete=False) as f:
            json.dump({"offline_mode": True, "custom": "value"}, f)
            f.flush()
            try:
                pc = PrivacyControls(f.name)
                assert pc.settings["offline_mode"] is True
            finally:
                os.unlink(f.name)
    
    def test_load_invalid_json(self):
        from jarvis.classes.privacy import PrivacyControls
        with tempfile.NamedTemporaryFile(mode='w', suffix=".json", delete=False) as f:
            f.write("invalid json {{{")
            f.flush()
            try:
                pc = PrivacyControls(f.name)
                assert "offline_mode" in pc.settings
            finally:
                os.unlink(f.name)


class TestSaveSettings:
    """Test settings saving."""
    
    def test_save_settings_success(self):
        from jarvis.classes.privacy import PrivacyControls
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            try:
                pc = PrivacyControls(f.name)
                pc.settings["test_key"] = "test_value"
                result = pc.save_settings()
                assert result is True
                
                with open(f.name) as rf:
                    saved = json.load(rf)
                    assert saved["test_key"] == "test_value"
            finally:
                os.unlink(f.name)
    
    def test_save_settings_failure(self):
        from jarvis.classes.privacy import PrivacyControls
        pc = PrivacyControls("/invalid/path/file.json")
        result = pc.save_settings()
        assert result is False


class TestToggle:
    """Test feature toggling."""
    
    @pytest.fixture
    def privacy_controls(self):
        from jarvis.classes.privacy import PrivacyControls
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            pc = PrivacyControls(f.name)
            yield pc
            if os.path.exists(f.name):
                os.unlink(f.name)
    
    def test_toggle_offline_mode(self, privacy_controls):
        original = privacy_controls.settings["offline_mode"]
        result = privacy_controls.toggle("offline_mode")
        assert result["success"] is True
        assert result["value"] != original
    
    def test_toggle_unknown_feature(self, privacy_controls):
        result = privacy_controls.toggle("unknown_feature")
        assert result["success"] is False
        assert "Unknown" in result["message"]
    
    def test_toggle_returns_message(self, privacy_controls):
        result = privacy_controls.toggle("offline_mode")
        assert "Privacy" in result["message"]


class TestGetStatus:
    """Test status retrieval."""
    
    def test_get_status(self):
        from jarvis.classes.privacy import PrivacyControls
        pc = PrivacyControls("/nonexistent.json")
        status = pc.get_status()
        assert isinstance(status, dict)
        assert "offline_mode" in status or "settings" in status


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
