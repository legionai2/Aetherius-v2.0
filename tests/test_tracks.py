"""Tests for Personal vs Enterprise track functionality."""
import os
import pytest
from unittest.mock import patch


class TestTrackSelection:
    """Tests for AETHERIUS_TRACK flag behavior."""
    
    def test_default_track_is_personal(self):
        """Default track should be personal when no env var set."""
        with patch.dict(os.environ, {}, clear=True):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.get_track() == "personal"
    
    def test_personal_track_explicit(self):
        """Personal track when explicitly set."""
        with patch.dict(os.environ, {'AETHERIUS_TRACK': 'personal'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.get_track() == "personal"
            assert compat.is_personal() is True
            assert compat.is_enterprise() is False
    
    def test_enterprise_track(self):
        """Enterprise track when set."""
        with patch.dict(os.environ, {'AETHERIUS_TRACK': 'enterprise'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.get_track() == "enterprise"
            assert compat.is_enterprise() is True
            assert compat.is_personal() is False
    
    def test_invalid_track_defaults_to_personal(self):
        """Invalid track value defaults to personal."""
        with patch.dict(os.environ, {'AETHERIUS_TRACK': 'invalid'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            assert compat.get_track() == "personal"


class TestTrackFeatures:
    """Tests for track-specific feature flags."""
    
    def test_personal_track_features(self):
        """Personal track has single_user, audit_basic."""
        with patch.dict(os.environ, {'AETHERIUS_TRACK': 'personal'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            features = compat.get_track_features()
            assert features["encryption"] is True
            assert features["single_user"] is True
            assert features["audit_basic"] is True
            assert "rbac" not in features
    
    def test_enterprise_track_features(self):
        """Enterprise track has rbac, audit_full, saas, teams."""
        with patch.dict(os.environ, {'AETHERIUS_TRACK': 'enterprise'}):
            import importlib
            import jarvis.compat as compat
            importlib.reload(compat)
            features = compat.get_track_features()
            assert features["encryption"] is True
            assert features["rbac"] is True
            assert features["audit_full"] is True
            assert features["saas"] is True
            assert features["teams"] is True
