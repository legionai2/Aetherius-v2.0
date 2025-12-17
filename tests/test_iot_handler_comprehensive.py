"""
Comprehensive tests for jarvis/classes/iot_handler.py
Targets: IoTDevice, HomeAssistantHandler
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestIoTHandlerImport:
    """Test iot_handler module imports."""
    
    def test_iot_handler_import(self):
        from jarvis.classes import iot_handler
        assert iot_handler is not None
    
    def test_iot_device_import(self):
        from jarvis.classes.iot_handler import IoTDevice
        assert IoTDevice is not None
    
    def test_home_assistant_handler_import(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        assert HomeAssistantHandler is not None


class TestIoTDevice:
    """Test IoTDevice dataclass."""
    
    def test_create_device(self):
        from jarvis.classes.iot_handler import IoTDevice
        device = IoTDevice(
            device_id="light_1",
            name="Test Light",
            device_type="light",
            state="off"
        )
        assert device.device_id == "light_1"
        assert device.name == "Test Light"
        assert device.device_type == "light"
        assert device.state == "off"
    
    def test_device_room_default(self):
        from jarvis.classes.iot_handler import IoTDevice
        device = IoTDevice("1", "Name", "light", "on")
        assert device.room == "unknown"


class TestHomeAssistantHandlerInit:
    """Test HomeAssistantHandler initialization."""
    
    def test_init_offline(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler()
        assert handler.offline_mode is True
        assert handler.connected is False
    
    def test_init_with_url(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler(ha_url="http://localhost:8123", token="test")
        assert handler.connected is True
        assert handler.offline_mode is False


class TestMockDevices:
    """Test mock device initialization."""
    
    def test_has_mock_devices(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler()
        assert len(handler.devices) > 0
        assert "light_1" in handler.devices


class TestParseVoiceCommand:
    """Test parse_voice_command method."""
    
    def test_parse_lights_on(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler()
        result = handler.parse_voice_command("turn on lights")
        assert result is not None
        assert result["device_type"] == "light"
        assert result["action"] == "on"
    
    def test_parse_lights_off(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler()
        result = handler.parse_voice_command("lights off")
        assert result is not None
        assert result["action"] == "off"
    
    def test_parse_unknown_command(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler()
        result = handler.parse_voice_command("random command")
        assert result is None


class TestControlDevice:
    """Test control_device method."""
    
    def test_control_existing_device(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler()
        result = handler.control_device("light_1", "on")
        assert result["success"] is True
        assert handler.devices["light_1"].state == "on"
    
    def test_control_nonexistent_device(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler()
        result = handler.control_device("nonexistent", "on")
        assert result["success"] is False


class TestControlByType:
    """Test control_by_type method."""
    
    def test_control_all_lights(self):
        from jarvis.classes.iot_handler import HomeAssistantHandler
        handler = HomeAssistantHandler()
        result = handler.control_by_type("light", "on")
        assert result["success"] is True
        assert len(result["affected_devices"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
