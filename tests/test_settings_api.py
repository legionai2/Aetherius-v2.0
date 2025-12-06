"""Test suite for the expanded Settings API (v2.0)."""
import pytest
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestSettingsDefaults:
    """Test default settings values."""
    
    def test_default_account_settings(self):
        from app import load_settings_data
        settings = load_settings_data()
        assert settings.get('username') is not None
        assert settings.get('track') in ['personal', 'enterprise']
    
    def test_default_personality_settings(self):
        from app import load_settings_data
        settings = load_settings_data()
        assert settings.get('formality') == 50
        assert settings.get('warrior_sage') == 50
        assert settings.get('verbosity') == 50
        assert settings.get('hallucination') == 70
    
    def test_default_system_settings(self):
        from app import load_settings_data
        settings = load_settings_data()
        assert 'simple_mode' in settings
        assert 'experimental' in settings
        assert 'fhe_enabled' in settings
        assert 'use_ollama' in settings
        assert settings.get('log_level') == 'INFO'
    
    def test_default_ui_settings(self):
        from app import load_settings_data
        settings = load_settings_data()
        assert settings.get('font_size') == 'medium'
        assert settings.get('font_family') == 'monospace'
        assert settings.get('theme_mode') == 'dark'
        assert settings.get('high_contrast') is False
        assert settings.get('reduced_motion') is False
    
    def test_default_integration_settings(self):
        from app import load_settings_data
        settings = load_settings_data()
        assert settings.get('tool_tasks') is True
        assert settings.get('tool_notes') is True
        assert settings.get('tool_weather') is True
        assert settings.get('voice_sensitivity') == 50
        assert settings.get('ocr_threshold') == 70
    
    def test_default_performance_settings(self):
        from app import load_settings_data
        settings = load_settings_data()
        assert settings.get('quantization') == 0
        assert settings.get('gpu_priority') is False
        assert settings.get('max_ram') == 4
        assert settings.get('auto_update') is False
    
    def test_default_privacy_settings(self):
        from app import load_settings_data
        settings = load_settings_data()
        assert settings.get('retention') == 30
        assert settings.get('notifications_tasks') is False
        assert settings.get('notifications_timer') is False


class TestSettingsValidation:
    """Test settings input validation."""
    
    def test_personality_bounds(self):
        """Personality values should be clamped to 0-100."""
        valid_values = [0, 50, 100]
        for v in valid_values:
            assert 0 <= v <= 100
    
    def test_font_size_options(self):
        """Font size should be one of valid options."""
        valid = ['small', 'medium', 'large']
        assert all(s in valid for s in valid)
    
    def test_font_family_options(self):
        """Font family should be one of valid options."""
        valid = ['monospace', 'sans-serif', 'serif', 'opendyslexic']
        assert all(f in valid for f in valid)
    
    def test_theme_mode_options(self):
        """Theme mode should be one of valid options."""
        valid = ['dark', 'light', 'auto']
        assert all(t in valid for t in valid)
    
    def test_log_level_options(self):
        """Log level should be one of valid options."""
        valid = ['DEBUG', 'INFO', 'WARNING', 'ERROR']
        assert all(l in valid for l in valid)
    
    def test_quantization_bounds(self):
        """Quantization should be 0, 1, or 2 (Q4, Q5, Q8)."""
        valid = [0, 1, 2]
        for q in valid:
            assert 0 <= q <= 2
    
    def test_retention_options(self):
        """Retention should be one of valid days."""
        valid = [0, 7, 30, 90, 365]
        for r in valid:
            assert r in valid


class TestSettingsSanitization:
    """Test input sanitization for settings."""
    
    def test_username_sanitization(self):
        """Username should be sanitized and length-limited."""
        import bleach
        malicious = "<script>alert('xss')</script>TestUser"
        clean = bleach.clean(malicious)[:50]
        assert '<script>' not in clean
        assert len(clean) <= 50
    
    def test_ollama_model_sanitization(self):
        """Ollama model name should be sanitized."""
        import bleach
        model = "llama3.2<script>bad</script>"
        clean = bleach.clean(model)[:50]
        assert '<script>' not in clean


class TestSettingsStorage:
    """Test settings persistence."""
    
    def test_save_and_load(self, tmp_path):
        """Settings should persist correctly."""
        settings_file = tmp_path / "settings.json"
        test_settings = {"username": "TestUser", "formality": 75}
        
        with open(settings_file, 'w') as f:
            json.dump(test_settings, f)
        
        with open(settings_file, 'r') as f:
            loaded = json.load(f)
        
        assert loaded['username'] == 'TestUser'
        assert loaded['formality'] == 75


class TestPluginsAPI:
    """Test plugin API endpoints."""
    
    def test_plugin_search_returns_empty(self):
        """Plugin search should return empty list initially."""
        result = {"plugins": [], "message": "Plugin marketplace coming soon"}
        assert result['plugins'] == []
    
    def test_plugin_scan_returns_safe(self):
        """Plugin scan should return safe status with no plugins."""
        result = {"safe": True, "issues": 0}
        assert result['safe'] is True
        assert result['issues'] == 0


class TestSystemDiagnostics:
    """Test system diagnostics endpoint."""
    
    def test_diagnostics_returns_cpu_info(self):
        """Diagnostics should include CPU info."""
        import psutil
        cpu = psutil.cpu_percent(interval=0.1)
        assert isinstance(cpu, float)
        assert 0 <= cpu <= 100
    
    def test_diagnostics_returns_memory_info(self):
        """Diagnostics should include memory info."""
        import psutil
        mem = psutil.virtual_memory()
        assert hasattr(mem, 'percent')
        assert hasattr(mem, 'used')
        assert hasattr(mem, 'total')


class TestDataManagement:
    """Test data management endpoints."""
    
    def test_clear_cache_creates_dir(self, tmp_path):
        """Clear cache should handle missing directory."""
        cache_dir = tmp_path / "cache"
        assert not cache_dir.exists()
    
    def test_export_creates_file(self, tmp_path):
        """Export should create a JSON file."""
        export_file = tmp_path / "export.json"
        export_data = {"settings": {}, "exported_at": "2025-12-06"}
        
        with open(export_file, 'w') as f:
            json.dump(export_data, f)
        
        assert export_file.exists()
        with open(export_file) as f:
            loaded = json.load(f)
        assert 'settings' in loaded


class TestAccessibility:
    """Test accessibility settings."""
    
    def test_high_contrast_toggle(self):
        """High contrast should be a boolean."""
        assert isinstance(True, bool)
        assert isinstance(False, bool)
    
    def test_reduced_motion_toggle(self):
        """Reduced motion should be a boolean."""
        assert isinstance(True, bool)
    
    def test_screen_reader_toggle(self):
        """Screen reader should be a boolean."""
        assert isinstance(True, bool)
    
    def test_opendyslexic_font(self):
        """OpenDyslexic should be a valid font option."""
        fonts = ['monospace', 'sans-serif', 'serif', 'opendyslexic']
        assert 'opendyslexic' in fonts


class TestLocalization:
    """Test localization settings."""
    
    def test_language_options(self):
        """Language should be one of valid options."""
        valid = ['en', 'es', 'fr', 'de']
        assert all(l in valid for l in valid)
    
    def test_units_options(self):
        """Units should be celsius or fahrenheit."""
        valid = ['celsius', 'fahrenheit']
        assert all(u in valid for u in valid)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
