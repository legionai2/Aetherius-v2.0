"""
Comprehensive tests for jarvis/classes/monitoring.py
Targets: SystemMonitor
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestMonitoringImport:
    """Test monitoring module imports."""
    
    def test_monitoring_import(self):
        from jarvis.classes import monitoring
        assert monitoring is not None
    
    def test_system_monitor_import(self):
        from jarvis.classes.monitoring import SystemMonitor
        assert SystemMonitor is not None


class TestSystemMonitorInit:
    """Test SystemMonitor initialization."""
    
    def test_init(self):
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        assert monitor.enabled is False
        assert monitor.alerts == []
        assert monitor.cpu_threshold == 80
        assert monitor.mem_threshold == 85


class TestStartMonitoring:
    """Test start_monitoring method."""
    
    def test_start_monitoring(self):
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        result = monitor.start_monitoring()
        assert monitor.enabled is True
        assert "monitoring activated" in result
        monitor.stop_monitoring()


class TestStopMonitoring:
    """Test stop_monitoring method."""
    
    def test_stop_monitoring(self):
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        monitor.enabled = True
        result = monitor.stop_monitoring()
        assert monitor.enabled is False
        assert "deactivated" in result


class TestGetStatus:
    """Test get_status method."""
    
    def test_get_status(self):
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        result = monitor.get_status()
        assert "System Status" in result
        assert "CPU" in result


class TestThresholds:
    """Test threshold configuration."""
    
    def test_default_thresholds(self):
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        assert monitor.cpu_threshold == 80
        assert monitor.mem_threshold == 85
        assert monitor.disk_threshold == 90
    
    def test_modify_threshold(self):
        from jarvis.classes.monitoring import SystemMonitor
        monitor = SystemMonitor()
        monitor.cpu_threshold = 90
        assert monitor.cpu_threshold == 90


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
