"""
v2.0 Feature Tests - Comprehensive integration tests for new features.
Covers: Plugin Manager, RBAC, Voice Handler, Email Integration, Analytics.
"""

import pytest
import tempfile
import os
import json
from pathlib import Path
from unittest.mock import MagicMock, patch


class TestPluginManager:
    """Tests for Plugin Marketplace (Step 1)."""
    
    def test_plugin_registration(self):
        """Test plugin registration with manifest."""
        from jarvis.classes.plugin_manager import PluginManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = PluginManager(tmpdir)
            manifest = pm.register_plugin("test-plugin", "1.0.0", "main.py", ["read"])
            assert manifest["name"] == "test-plugin"
            assert manifest["version"] == "1.0.0"
            assert manifest["verified"] is False
    
    def test_plugin_list(self):
        """Test listing registered plugins."""
        from jarvis.classes.plugin_manager import PluginManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = PluginManager(tmpdir)
            pm.register_plugin("plugin-a", "1.0.0", "a.py")
            pm.register_plugin("plugin-b", "2.0.0", "b.py")
            plugins = pm.list_plugins()
            assert len(plugins) == 2
    
    def test_plugin_security_scan_offline(self):
        """Test security scan in offline mode."""
        from jarvis.classes.plugin_manager import PluginManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = PluginManager(tmpdir)
            pm.register_plugin("safe-plugin", "1.0.0", "main.py")
            result = pm.security_scan("safe-plugin")
            assert result["passed"] is True
    
    def test_plugin_enable_disable(self):
        """Test plugin enable/disable flow."""
        from jarvis.classes.plugin_manager import PluginManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = PluginManager(tmpdir)
            pm.register_plugin("toggle-plugin", "1.0.0", "main.py")
            pm.verify_plugin("toggle-plugin")
            assert pm.enable_plugin("toggle-plugin") is True
            assert pm.disable_plugin("toggle-plugin") is True


class TestRBACManager:
    """Tests for Multi-User RBAC (Step 2)."""
    
    def test_user_creation(self):
        """Test user creation with role."""
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        user = rbac.create_user("testuser", Role.USER)
        assert user.username == "testuser"
        assert user.role == Role.USER
    
    def test_permission_check(self):
        """Test role-based permission checking."""
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        rbac.create_user("admin", Role.ADMIN)
        rbac.create_user("guest", Role.GUEST)
        assert rbac.check_permission("admin", "admin") is True
        assert rbac.check_permission("guest", "admin") is False
    
    def test_session_management(self):
        """Test session token creation and validation."""
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        rbac.create_user("session-user", Role.USER)
        token = rbac.create_session("session-user")
        assert token is not None
        user = rbac.validate_session(token)
        assert user.username == "session-user"
    
    def test_role_promotion(self):
        """Test user role promotion."""
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        rbac.create_user("promotee", Role.GUEST)
        assert rbac.promote_user("promotee", Role.ADMIN) is True
        user = rbac.get_user("promotee")
        assert user.role == Role.ADMIN


class TestWebRTCVoiceHandler:
    """Tests for WebRTC Voice (Step 6)."""
    
    def test_voice_handler_init(self):
        """Test voice handler initialization."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler, VoiceConfig
        config = VoiceConfig(stt_model="whisper-tiny")
        handler = WebRTCVoiceHandler(config)
        assert handler.config.stt_model == "whisper-tiny"
    
    def test_start_stop_listening(self):
        """Test listening state management."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        handler = WebRTCVoiceHandler()
        assert handler.start_listening() is True
        assert handler.is_listening is True
        assert handler.stop_listening() is True
        assert handler.is_listening is False
    
    def test_vad_detection(self):
        """Test voice activity detection."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        handler = WebRTCVoiceHandler()
        silent = bytes([0] * 100)
        loud = bytes([100] * 100)
        assert handler.detect_voice_activity(silent) is False
        assert handler.detect_voice_activity(loud) is True
    
    def test_callback_registration(self):
        """Test event callback registration."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        handler = WebRTCVoiceHandler()
        callback_fired = []
        handler.register_callback("on_listen_start", lambda: callback_fired.append(True))
        handler.start_listening()
        assert len(callback_fired) == 1


class TestEmailIntegration:
    """Tests for Email Integration (Step 7)."""
    
    def test_email_queue_offline(self):
        """Test email queuing in offline mode."""
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            email = EmailIntegration(tmpdir)
            email_id = email.queue_email("test@example.com", "Test", "Body")
            assert email_id.startswith("queued_")
    
    def test_email_digest_generation(self):
        """Test digest generation."""
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            email = EmailIntegration(tmpdir)
            digest = email.generate_digest([])
            assert "No emails" in digest
    
    def test_oauth_connect_invalid_provider(self):
        """Test OAuth with invalid provider."""
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            email = EmailIntegration(tmpdir)
            assert email.connect_oauth("invalid") is False
    
    def test_queue_processing(self):
        """Test offline queue processing."""
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            email = EmailIntegration(tmpdir)
            email.queue_email("a@b.com", "Test 1", "Body")
            email.queue_email("c@d.com", "Test 2", "Body")
            result = email.process_queue()
            assert result["pending"] == 2  # Not connected, nothing sent


class TestAnalyticsDashboard:
    """Tests for Analytics Dashboard (Step 8)."""
    
    def test_analytics_log_command(self):
        """Test command logging."""
        from jarvis.classes.analytics import AnalyticsModule
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics_file = os.path.join(tmpdir, "test_analytics.json")
            analytics = AnalyticsModule(analytics_file)
            analytics.log_command("test-cmd", 150.5)
            assert len(analytics.events) >= 1
    
    def test_usage_summary(self):
        """Test usage summary generation."""
        from jarvis.classes.analytics import AnalyticsModule
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics_file = os.path.join(tmpdir, "test_analytics.json")
            analytics = AnalyticsModule(analytics_file)
            analytics.log_command("chat", 100)
            analytics.log_api_call("grok", 500)
            summary = analytics.get_usage_summary(days=1)
            assert "total_events" in summary
    
    def test_pattern_analysis(self):
        """Test pattern analysis."""
        from jarvis.classes.analytics import AnalyticsModule
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics_file = os.path.join(tmpdir, "test_analytics.json")
            analytics = AnalyticsModule(analytics_file)
            for _ in range(5):
                analytics.log_event("test")
            patterns = analytics.get_patterns()
            assert patterns["total_events"] == 5


class TestKubernetesManifests:
    """Tests for Kubernetes Deployment (Step 3)."""
    
    def test_helm_chart_exists(self):
        """Verify Helm chart structure."""
        chart_path = Path("deploy/helm/Chart.yaml")
        assert chart_path.exists()
    
    def test_values_yaml_valid(self):
        """Verify values.yaml is valid YAML."""
        import yaml
        with open("deploy/helm/values.yaml") as f:
            values = yaml.safe_load(f)
        assert values["replicaCount"] == 2
        assert values["redis"]["fallback"] == "local"
    
    def test_k8s_deployment_exists(self):
        """Verify k8s deployment manifest."""
        deployment_path = Path("deploy/k8s/deployment.yaml")
        assert deployment_path.exists()


class TestMobileCapacitor:
    """Tests for React Native/Capacitor (Step 4)."""
    
    def test_capacitor_config_exists(self):
        """Verify Capacitor config exists."""
        config_path = Path("mobile/capacitor.config.json")
        assert config_path.exists()
    
    def test_capacitor_config_valid(self):
        """Verify Capacitor config is valid JSON."""
        with open("mobile/capacitor.config.json") as f:
            config = json.load(f)
        assert config["appId"] == "com.aetherius.app"
        assert "BiometricAuth" in config["plugins"]


class TestIntegrationWorkflows:
    """Integration tests for v2.0 workflows."""
    
    def test_rbac_with_plugin_permission(self):
        """Test RBAC enforces plugin permissions."""
        from jarvis.classes.auth import RBACManager, Role
        from jarvis.classes.plugin_manager import PluginManager
        
        rbac = RBACManager()
        rbac.create_user("plugin-admin", Role.ADMIN)
        rbac.create_user("regular-user", Role.USER)
        
        assert rbac.check_permission("plugin-admin", "plugins") is True
        assert rbac.check_permission("regular-user", "plugins") is False
    
    def test_voice_with_analytics(self):
        """Test voice events are logged to analytics."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        from jarvis.classes.analytics import AnalyticsModule
        
        with tempfile.TemporaryDirectory() as tmpdir:
            analytics_file = os.path.join(tmpdir, "test_analytics.json")
            analytics = AnalyticsModule(analytics_file)
            handler = WebRTCVoiceHandler()
            
            handler.register_callback("on_listen_start", 
                lambda: analytics.log_event("voice_start"))
            handler.start_listening()
            
            assert any(e["type"] == "voice_start" for e in analytics.events)
