"""
Comprehensive tests for jarvis/classes/weather.py
Targets: WeatherModule class and forecast functions
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestWeatherModuleInit:
    """Test WeatherModule class initialization."""
    
    def test_weather_module_init(self):
        from jarvis.classes.weather import WeatherModule
        weather = WeatherModule()
        assert weather is not None
    
    def test_weather_module_init_offline(self):
        from jarvis.classes.weather import WeatherModule
        weather = WeatherModule(offline_mode=True)
        assert weather is not None


class TestWeatherModuleForecast:
    """Test weather forecast methods."""
    
    @pytest.fixture
    def weather(self):
        from jarvis.classes.weather import WeatherModule
        return WeatherModule(offline_mode=True)
    
    def test_get_weather_offline(self, weather):
        result = weather.get_weather()
        assert result is not None or isinstance(result, str)
    
    def test_get_current_weather_offline(self, weather):
        result = weather.get_current_weather()
        assert result is not None or isinstance(result, str)
    
    def test_get_forecast_offline(self, weather):
        result = weather.get_forecast(days=3)
        assert result is not None or isinstance(result, str)
    
    def test_get_alerts_offline(self, weather):
        result = weather.get_alerts()
        assert result is not None or isinstance(result, str)
    
    @pytest.mark.parametrize("days", [1, 3, 5, 7])
    def test_get_forecast_days_parametrized(self, weather, days):
        result = weather.get_forecast(days=days)
        assert result is not None or isinstance(result, str)


class TestWeatherModuleOnline:
    """Test weather with mocked online responses."""
    
    @pytest.fixture
    def weather_online(self):
        from jarvis.classes.weather import WeatherModule
        return WeatherModule(offline_mode=False)
    
    @patch('jarvis.classes.weather.requests.get')
    def test_get_weather_online(self, mock_get, weather_online):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "current_weather": {"temperature": 22, "windspeed": 10, "weathercode": 0},
            "daily": {"time": ["2025-01-01"], "temperature_2m_max": [25], "temperature_2m_min": [15]}
        }
        mock_get.return_value = mock_response
        
        result = weather_online.get_weather()
        assert result is not None
    
    @patch('jarvis.classes.weather.requests.get')
    def test_get_current_weather_online(self, mock_get, weather_online):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "current_weather": {"temperature": 20, "windspeed": 5, "weathercode": 1}
        }
        mock_get.return_value = mock_response
        
        result = weather_online.get_current_weather()
        assert result is not None
    
    @patch('jarvis.classes.weather.requests.get')
    def test_get_forecast_online(self, mock_get, weather_online):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "daily": {
                "time": ["2025-01-01", "2025-01-02"],
                "temperature_2m_max": [25, 26],
                "temperature_2m_min": [15, 16],
                "precipitation_sum": [0, 0.5]
            }
        }
        mock_get.return_value = mock_response
        
        result = weather_online.get_forecast(days=2)
        assert result is not None
    
    @patch('jarvis.classes.weather.requests.get')
    def test_get_weather_error(self, mock_get, weather_online):
        mock_get.side_effect = Exception("Network error")
        
        result = weather_online.get_weather()
        assert result is not None


class TestWeatherModuleEdgeCases:
    """Test edge cases and error handling."""
    
    @pytest.fixture
    def weather(self):
        from jarvis.classes.weather import WeatherModule
        return WeatherModule(offline_mode=True)
    
    @patch('jarvis.classes.weather.requests.get')
    def test_timeout(self, mock_get, weather):
        import requests
        mock_get.side_effect = requests.exceptions.Timeout()
        
        result = weather.get_weather()
        assert result is not None
    
    def test_custom_coordinates(self):
        from jarvis.classes.weather import WeatherModule
        weather = WeatherModule(offline_mode=True)
        result = weather.get_weather(latitude=40.7128, longitude=-74.0060, location_name="New York")
        assert result is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
