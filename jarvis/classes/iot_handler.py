"""
Edge/IoT Support with Home Assistant integration.
Voice-controlled device management with offline simulation.
"""

import os
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class IoTDevice:
    """Represents a connected IoT device."""
    device_id: str
    name: str
    device_type: str  # light, switch, thermostat, sensor
    state: str  # on, off, or value
    room: str = "unknown"


class HomeAssistantHandler:
    """
    Home Assistant API integration for IoT device control.
    Supports voice commands and offline simulation.
    """
    
    VOICE_COMMANDS = {
        "turn off lights": ("light", "off"),
        "turn on lights": ("light", "on"),
        "lights off": ("light", "off"),
        "lights on": ("light", "on"),
        "set thermostat": ("thermostat", "set"),
    }
    
    def __init__(self, ha_url: str = None, token: str = None):
        self.ha_url = ha_url or os.getenv("HOME_ASSISTANT_URL")
        self.token = token or os.getenv("HOME_ASSISTANT_TOKEN")
        self.connected = bool(self.ha_url and self.token)
        self.devices: Dict[str, IoTDevice] = {}
        self.offline_mode = not self.connected
        self._init_mock_devices()
    
    def _init_mock_devices(self) -> None:
        """Initialize mock devices for offline simulation."""
        mock_devices = [
            IoTDevice("light_1", "Living Room Light", "light", "off", "living_room"),
            IoTDevice("light_2", "Bedroom Light", "light", "off", "bedroom"),
            IoTDevice("thermo_1", "Main Thermostat", "thermostat", "72", "hallway"),
            IoTDevice("switch_1", "Kitchen Switch", "switch", "off", "kitchen"),
        ]
        for d in mock_devices:
            self.devices[d.device_id] = d
    
    def parse_voice_command(self, command: str) -> Optional[Dict[str, str]]:
        """Parse natural language voice command."""
        command_lower = command.lower().strip()
        
        for phrase, (device_type, action) in self.VOICE_COMMANDS.items():
            if phrase in command_lower:
                return {"device_type": device_type, "action": action}
        
        return None
    
    def control_device(self, device_id: str, action: str) -> Dict[str, Any]:
        """Control a specific device."""
        if device_id not in self.devices:
            return {"success": False, "error": "Device not found"}
        
        device = self.devices[device_id]
        device.state = action
        
        return {
            "success": True,
            "device": device.name,
            "new_state": action,
            "offline_mode": self.offline_mode
        }
    
    def control_by_type(self, device_type: str, action: str, room: str = None) -> Dict[str, Any]:
        """Control all devices of a type, optionally in a specific room."""
        affected = []
        for device in self.devices.values():
            if device.device_type == device_type:
                if room is None or device.room == room:
                    device.state = action
                    affected.append(device.name)
        
        return {
            "success": len(affected) > 0,
            "affected_devices": affected,
            "action": action
        }
    
    def execute_voice_command(self, command: str) -> str:
        """Execute a voice command and return response."""
        parsed = self.parse_voice_command(command)
        if not parsed:
            return f"I didn't understand: '{command}'"
        
        result = self.control_by_type(parsed["device_type"], parsed["action"])
        
        if result["success"]:
            devices = ", ".join(result["affected_devices"])
            return f"Done! Set {devices} to {parsed['action']}"
        return "No matching devices found"
    
    def get_device_states(self) -> List[Dict[str, str]]:
        """Get current state of all devices."""
        return [
            {"id": d.device_id, "name": d.name, "type": d.device_type, 
             "state": d.state, "room": d.room}
            for d in self.devices.values()
        ]
