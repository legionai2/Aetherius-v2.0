"""
Comprehensive tests for jarvis/classes/iot.py
Targets: IoTControl
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestIoTImport:
    """Test iot module imports."""
    
    def test_iot_import(self):
        from jarvis.classes import iot
        assert iot is not None
    
    def test_iot_control_import(self):
        from jarvis.classes.iot import IoTControl
        assert IoTControl is not None


class TestIoTControlInit:
    """Test IoTControl initialization."""
    
    def test_init_default(self):
        from jarvis.classes.iot import IoTControl
        ctrl = IoTControl()
        assert ctrl.offline_mode is True
    
    def test_init_online(self):
        from jarvis.classes.iot import IoTControl
        ctrl = IoTControl(offline_mode=False)
        assert ctrl.offline_mode is False


class TestSetupHomeAssistant:
    """Test setup_home_assistant method."""
    
    def test_setup(self):
        from jarvis.classes.iot import IoTControl
        ctrl = IoTControl()
        result = ctrl.setup_home_assistant("http://localhost:8123", "token123")
        assert ctrl.home_assistant_url == "http://localhost:8123"
        assert ctrl.home_assistant_token == "token123"
        assert "Home Assistant" in result


class TestLightsControl:
    """Test lights_control method."""
    
    def test_lights_on_offline(self):
        from jarvis.classes.iot import IoTControl
        ctrl = IoTControl(offline_mode=True)
        result = ctrl.lights_control("on")
        assert "Simulation" in result
        assert "Lights on" in result
    
    def test_lights_off_offline(self):
        from jarvis.classes.iot import IoTControl
        ctrl = IoTControl(offline_mode=True)
        result = ctrl.lights_control("off")
        assert "Simulation" in result
    
    def test_lights_with_room(self):
        from jarvis.classes.iot import IoTControl
        ctrl = IoTControl(offline_mode=True)
        result = ctrl.lights_control("on", room="bedroom")
        assert "bedroom" in result


class TestTemperatureControl:
    """Test temperature_control method."""
    
    def test_temp_control_offline(self):
        from jarvis.classes.iot import IoTControl
        ctrl = IoTControl(offline_mode=True)
        result = ctrl.temperature_control(72)
        assert isinstance(result, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
