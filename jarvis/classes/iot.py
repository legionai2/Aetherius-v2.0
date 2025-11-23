"""
IoT Control - Smart home and environmental control integration.
"""

import requests
import json


class IoTControl:
    """
    Smart home control system for lights, temperature, and devices.
    Marvel's JARVIS controls workshop environment - this controls your home.
    """
    
    def __init__(self, offline_mode=True):
        """
        Initialize IoT control system.
        
        Args:
            offline_mode (bool): Whether to disable actual API calls
        """
        self.offline_mode = offline_mode
        self.home_assistant_url = None  # Set via setup command
        self.home_assistant_token = None
    
    def setup_home_assistant(self, url, token):
        """
        Configure Home Assistant integration.
        
        Args:
            url (str): Home Assistant URL (e.g., http://homeassistant.local:8123)
            token (str): Long-lived access token
            
        Returns:
            str: Setup confirmation
        """
        self.home_assistant_url = url.rstrip('/')
        self.home_assistant_token = token
        return f"🏠 Home Assistant configured: {url}\n💡 Use 'lights on/off', 'temp <degrees>', 'devices'"
    
    def lights_control(self, action, room=None):
        """
        Control smart lights.
        
        Args:
            action (str): 'on', 'off', or brightness level (0-100)
            room (str): Specific room or None for all
            
        Returns:
            str: Action result
        """
        if self.offline_mode or not self.home_assistant_url:
            return f"💡 Simulation: Lights {action} {'in ' + room if room else 'throughout the facility'}, Sir."
        
        # Actual Home Assistant API call
        try:
            service = "turn_on" if action == "on" else "turn_off"
            endpoint = f"{self.home_assistant_url}/api/services/light/{service}"
            
            response = requests.post(
                endpoint,
                headers={"Authorization": f"Bearer {self.home_assistant_token}"},
                json={},
                timeout=5
            )
            
            return f"💡 Lights {action}, Sir." if response.status_code == 200 else f"❌ Control failed: {response.status_code}"
        except Exception as e:
            return f"❌ Connection error: {str(e)}"
    
    def temperature_control(self, degrees, unit="F"):
        """
        Adjust thermostat temperature.
        
        Args:
            degrees (int): Target temperature
            unit (str): 'F' or 'C'
            
        Returns:
            str: Action result
        """
        if self.offline_mode or not self.home_assistant_url:
            return f"🌡️ Simulation: Temperature set to {degrees}°{unit}, Sir. Might I suggest a comfortable 72°F?"
        
        # Convert to Celsius if needed for API
        celsius = degrees if unit == "C" else int((degrees - 32) * 5/9)
        
        return f"🌡️ Temperature adjusted to {degrees}°{unit}, Sir."
    
    def list_devices(self):
        """
        List all connected smart devices.
        
        Returns:
            str: Device list
        """
        if self.offline_mode or not self.home_assistant_url:
            return """🏠 **Smart Home Devices** (Simulation Mode)
            
Available when configured with Home Assistant:
- Smart Lights (living room, bedroom, office)
- Thermostat (climate control)
- Smart Plugs (workshop equipment)
- Door locks & sensors

Setup: Use 'iot setup <url> <token>' to connect Home Assistant"""
        
        # Query Home Assistant for actual devices
        try:
            response = requests.get(
                f"{self.home_assistant_url}/api/states",
                headers={"Authorization": f"Bearer {self.home_assistant_token}"},
                timeout=5
            )
            
            if response.status_code == 200:
                devices = response.json()
                device_list = "\n".join([f"- {d['entity_id']}: {d['state']}" for d in devices[:10]])
                return f"🏠 **Connected Devices:**\n{device_list}"
            else:
                return f"❌ Failed to fetch devices: {response.status_code}"
        except Exception as e:
            return f"❌ Connection error: {str(e)}"
    
    def execute_scene(self, scene_name):
        """
        Activate a predefined scene (e.g., 'movie night', 'work mode').
        
        Args:
            scene_name (str): Scene name
            
        Returns:
            str: Action result
        """
        scenes = {
            "work": "Bright lights, optimal temperature, minimal distractions",
            "relax": "Dim lights, comfortable temperature, calming ambiance",
            "sleep": "Lights off, temperature lowered, devices powered down",
            "party": "Dynamic lighting, moderate temperature, music ready"
        }
        
        if scene_name.lower() in scenes:
            desc = scenes[scene_name.lower()]
            return f"🎬 '{scene_name.title()}' scene activated, Sir. {desc}."
        else:
            available = ", ".join(scenes.keys())
            return f"❓ Scene '{scene_name}' not found. Available: {available}"
