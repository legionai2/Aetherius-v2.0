"""
Comprehensive tests for jarvis/classes/email_integration.py
Targets: Email, EmailIntegration
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from datetime import datetime


class TestEmailImport:
    """Test email_integration module imports."""
    
    def test_email_integration_import(self):
        from jarvis.classes import email_integration
        assert email_integration is not None
    
    def test_email_class_import(self):
        from jarvis.classes.email_integration import Email
        assert Email is not None
    
    def test_email_integration_class_import(self):
        from jarvis.classes.email_integration import EmailIntegration
        assert EmailIntegration is not None


class TestEmail:
    """Test Email dataclass."""
    
    def test_create_email(self):
        from jarvis.classes.email_integration import Email
        email = Email(
            id="1",
            sender="test@test.com",
            subject="Test",
            body="Body",
            timestamp=datetime.now()
        )
        assert email.id == "1"
        assert email.sender == "test@test.com"
        assert email.read is False
    
    def test_email_labels_default(self):
        from jarvis.classes.email_integration import Email
        email = Email("1", "sender", "subj", "body", datetime.now())
        assert email.labels == []


class TestEmailIntegrationInit:
    """Test EmailIntegration initialization."""
    
    def test_init(self):
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            ei = EmailIntegration(cache_dir=tmpdir)
            assert ei.connected is False
            assert ei.provider is None


class TestConnectOAuth:
    """Test connect_oauth method."""
    
    def test_connect_gmail(self):
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            ei = EmailIntegration(cache_dir=tmpdir)
            result = ei.connect_oauth("gmail", {"client_id": "test"})
            assert result is True
            assert ei.provider == "gmail"
    
    def test_connect_invalid_provider(self):
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            ei = EmailIntegration(cache_dir=tmpdir)
            result = ei.connect_oauth("invalid")
            assert result is False


class TestQueueEmail:
    """Test queue_email method."""
    
    def test_queue_email(self):
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            ei = EmailIntegration(cache_dir=tmpdir)
            email_id = ei.queue_email("to@test.com", "Subject", "Body")
            assert email_id.startswith("queued_")
            assert len(ei.offline_queue) > 0


class TestProcessQueue:
    """Test process_queue method."""
    
    def test_process_queue_offline(self):
        from jarvis.classes.email_integration import EmailIntegration
        with tempfile.TemporaryDirectory() as tmpdir:
            ei = EmailIntegration(cache_dir=tmpdir)
            ei.queue_email("to@test.com", "Test", "Body")
            result = ei.process_queue()
            assert result["pending"] >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
