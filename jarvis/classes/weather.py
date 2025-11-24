"""
Weather Module - Weather forecasts using Open-Meteo API (free, no key required).
"""

import requests
from datetime import datetime, timedelta


class WeatherModule:
    """
    Weather forecast module using Open-Meteo free API.
    """
    
    def __init__(self, offline_mode=False):
        """Initialize weather module."""
        self.offline_mode = offline_mode
        self.api_url = "https://api.open-meteo.com/v1/forecast"
        self.cache = {}
        self.cache_timestamp = None
        self.cache_duration = timedelta(hours=1)
    
    def _is_cache_valid(self):
        """Check if cache is still valid."""
        if self.cache_timestamp is None:
            return False
        return datetime.now() - self.cache_timestamp < self.cache_duration
    
    def get_current_weather(self, latitude=35.128, longitude=-79.228, location_name="Raeford, NC"):
        """
        Get current weather (alias for get_weather for API compatibility).
        
        Args:
            latitude (float): Location latitude
            longitude (float): Location longitude
            location_name (str): Display name for location
            
        Returns:
            str: Current weather report
        """
        return self.get_weather(latitude, longitude, location_name)
    
    def get_weather(self, latitude=35.128, longitude=-79.228, location_name="Raeford, NC"):
        """
        Get current weather and forecast.
        
        Args:
            latitude (float): Location latitude
            longitude (float): Location longitude
            location_name (str): Display name for location
            
        Returns:
            str: Weather report
        """
        if self.offline_mode:
            return "☁️ Offline Mode: Weather unavailable"
        
        # Check cache
        if self._is_cache_valid() and location_name in self.cache:
            return self.cache[location_name]
        
        try:
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current_weather": True,
                "temperature_unit": "fahrenheit",
                "windspeed_unit": "mph",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
                "timezone": "America/New_York",
                "forecast_days": 3
            }
            
            response = requests.get(self.api_url, params=params, timeout=10)
            if response.status_code != 200:
                return f"❌ Weather API error: {response.status_code}"
            
            data = response.json()
            current = data["current_weather"]
            daily = data["daily"]
            
            # Weather code to description mapping (WMO codes)
            weather_codes = {
                0: "Clear sky ☀️", 1: "Mainly clear 🌤️", 2: "Partly cloudy ⛅",
                3: "Overcast ☁️", 45: "Foggy 🌫️", 48: "Foggy 🌫️",
                51: "Light drizzle 🌦️", 53: "Drizzle 🌦️", 55: "Heavy drizzle 🌧️",
                61: "Light rain 🌧️", 63: "Rain 🌧️", 65: "Heavy rain 🌧️",
                71: "Light snow ❄️", 73: "Snow ❄️", 75: "Heavy snow ❄️",
                95: "Thunderstorm ⛈️"
            }
            
            current_desc = weather_codes.get(current["weathercode"], "Unknown ❓")
            
            result = f"""🌤️ **Weather for {location_name}**
════════════════════════════════════════
Current: {current['temperature']}°F - {current_desc}
Wind: {current['windspeed']} mph
Time: {current['time']}

📅 **3-Day Forecast:**
"""
            
            for i in range(3):
                day = datetime.strptime(daily["time"][i], "%Y-%m-%d")
                day_name = "Today" if i == 0 else day.strftime("%A")
                high = daily["temperature_2m_max"][i]
                low = daily["temperature_2m_min"][i]
                precip = daily["precipitation_sum"][i]
                code_desc = weather_codes.get(daily["weathercode"][i], "Unknown")
                
                result += f"\n{day_name}: {high}°F / {low}°F - {code_desc}"
                if precip > 0:
                    result += f" | Rain: {precip}mm"
            
            # Cache the result
            self.cache[location_name] = result
            self.cache_timestamp = datetime.now()
            
            return result
            
        except requests.exceptions.Timeout:
            return "❌ Weather API timeout. Please try again."
        except requests.exceptions.RequestException as e:
            return f"❌ Weather API error: {str(e)}"
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def get_forecast(self, days=5, latitude=35.128, longitude=-79.228, location_name="Raeford, NC"):
        """
        Get extended forecast.
        
        Args:
            days (int): Number of days (1-7)
            latitude (float): Location latitude
            longitude (float): Location longitude
            location_name (str): Display name
            
        Returns:
            str: Extended forecast
        """
        if self.offline_mode:
            return "☁️ Offline Mode: Weather unavailable"
        
        try:
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "temperature_unit": "fahrenheit",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
                "timezone": "America/New_York",
                "forecast_days": min(days, 7)
            }
            
            response = requests.get(self.api_url, params=params, timeout=10)
            data = response.json()
            daily = data["daily"]
            
            result = f"📅 **{days}-Day Forecast for {location_name}**\n" + "=" * 50 + "\n"
            
            for i in range(len(daily["time"])):
                day = datetime.strptime(daily["time"][i], "%Y-%m-%d")
                high = daily["temperature_2m_max"][i]
                low = daily["temperature_2m_min"][i]
                result += f"\n{day.strftime('%A, %b %d')}: {high}°F / {low}°F"
            
            return result
            
        except Exception as e:
            return f"❌ Error fetching forecast: {str(e)}"
    
    # === PHASE 2: SEVERE WEATHER ALERTS ===
    
    def get_alerts(self, latitude=35.128, longitude=-79.228):
        """
        Check for severe weather alerts (Phase 2).
        Uses weathercode to detect severe conditions.
        
        Args:
            latitude (float): Location latitude
            longitude (float): Location longitude
            
        Returns:
            dict: Alert information
        """
        if self.offline_mode:
            return {"has_alerts": False, "alerts": []}
        
        try:
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current_weather": True,
                "daily": "weathercode,temperature_2m_max,temperature_2m_min,precipitation_sum",
                "timezone": "America/New_York",
                "forecast_days": 1
            }
            
            response = requests.get(self.api_url, params=params, timeout=10)
            if response.status_code != 200:
                return {"has_alerts": False, "alerts": []}
            
            data = response.json()
            alerts = []
            
            # Check current weather for severe conditions
            current = data.get("current_weather", {})
            current_code = current.get("weathercode", 0)
            current_wind = current.get("windspeed", 0)
            
            # Severe weather codes (WMO)
            if current_code in [95, 96, 99]:  # Thunderstorms
                alerts.append({
                    "type": "thunderstorm",
                    "severity": "high",
                    "message": "⛈️ Thunderstorm warning - seek shelter"
                })
            
            elif current_code in [71, 73, 75, 85, 86]:  # Heavy snow
                alerts.append({
                    "type": "snow",
                    "severity": "medium",
                    "message": "❄️ Heavy snow expected - travel with caution"
                })
            
            elif current_code in [65, 67, 82]:  # Heavy rain
                alerts.append({
                    "type": "rain",
                    "severity": "medium",
                    "message": "🌧️ Heavy rain alert - flooding possible"
                })
            
            # Wind alerts
            if current_wind > 25:
                alerts.append({
                    "type": "wind",
                    "severity": "medium",
                    "message": f"💨 High winds ({current_wind} mph) - secure outdoor items"
                })
            
            # Temperature extremes
            if "daily" in data:
                daily = data["daily"]
                if daily["temperature_2m_max"][0] > 95:
                    alerts.append({
                        "type": "heat",
                        "severity": "medium",
                        "message": f"🌡️ Extreme heat ({daily['temperature_2m_max'][0]}°F) - stay hydrated"
                    })
                elif daily["temperature_2m_min"][0] < 20:
                    alerts.append({
                        "type": "cold",
                        "severity": "medium",
                        "message": f"🥶 Extreme cold ({daily['temperature_2m_min'][0]}°F) - dress warmly"
                    })
            
            return {
                "has_alerts": len(alerts) > 0,
                "alerts": alerts,
                "count": len(alerts)
            }
            
        except Exception:
            return {"has_alerts": False, "alerts": []}
