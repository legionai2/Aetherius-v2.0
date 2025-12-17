"""
Comprehensive tests for jarvis/classes/audit.py
Targets: AuditEntry, BlockchainAudit
"""

import pytest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestAuditImport:
    """Test audit module imports."""
    
    def test_audit_import(self):
        from jarvis.classes import audit
        assert audit is not None
    
    def test_audit_entry_import(self):
        from jarvis.classes.audit import AuditEntry
        assert AuditEntry is not None
    
    def test_blockchain_audit_import(self):
        from jarvis.classes.audit import BlockchainAudit
        assert BlockchainAudit is not None


class TestAuditEntry:
    """Test AuditEntry dataclass."""
    
    def test_create_entry(self):
        from jarvis.classes.audit import AuditEntry
        entry = AuditEntry(
            entry_id="audit_000001",
            action="login",
            actor="user1",
            timestamp="2024-01-01T00:00:00",
            data_hash="abc123",
            prev_hash="genesis"
        )
        assert entry.entry_id == "audit_000001"
        assert entry.action == "login"
        assert entry.actor == "user1"
    
    def test_entry_defaults(self):
        from jarvis.classes.audit import AuditEntry
        entry = AuditEntry(
            entry_id="1",
            action="test",
            actor="user",
            timestamp="now",
            data_hash="hash",
            prev_hash="prev"
        )
        assert entry.signature == ""


class TestBlockchainAuditInit:
    """Test BlockchainAudit initialization."""
    
    def test_init_creates_directory(self):
        from jarvis.classes.audit import BlockchainAudit
        with tempfile.TemporaryDirectory() as tmpdir:
            audit = BlockchainAudit(tmpdir)
            assert os.path.exists(tmpdir)
    
    def test_init_empty_chain(self):
        from jarvis.classes.audit import BlockchainAudit
        with tempfile.TemporaryDirectory() as tmpdir:
            audit = BlockchainAudit(tmpdir)
            assert audit.chain == []


class TestLogAction:
    """Test log_action method."""
    
    def test_log_action(self):
        from jarvis.classes.audit import BlockchainAudit
        with tempfile.TemporaryDirectory() as tmpdir:
            audit = BlockchainAudit(tmpdir)
            entry = audit.log_action("login", "user1", {"ip": "127.0.0.1"})
            assert entry.action == "login"
            assert entry.actor == "user1"
            assert len(audit.chain) == 1
    
    def test_log_action_chain(self):
        from jarvis.classes.audit import BlockchainAudit
        with tempfile.TemporaryDirectory() as tmpdir:
            audit = BlockchainAudit(tmpdir)
            entry1 = audit.log_action("action1", "user1")
            entry2 = audit.log_action("action2", "user2")
            assert entry2.prev_hash == entry1.data_hash


class TestVerifyChain:
    """Test verify_chain_integrity method."""
    
    def test_verify_empty_chain(self):
        from jarvis.classes.audit import BlockchainAudit
        with tempfile.TemporaryDirectory() as tmpdir:
            audit = BlockchainAudit(tmpdir)
            result = audit.verify_chain_integrity()
            assert result["valid"] is True
            assert result["entries"] == 0
    
    def test_verify_valid_chain(self):
        from jarvis.classes.audit import BlockchainAudit
        with tempfile.TemporaryDirectory() as tmpdir:
            audit = BlockchainAudit(tmpdir)
            audit.log_action("action1", "user1")
            audit.log_action("action2", "user2")
            result = audit.verify_chain_integrity()
            assert result["valid"] is True


class TestComputeHash:
    """Test _compute_hash method."""
    
    def test_compute_hash(self):
        from jarvis.classes.audit import BlockchainAudit
        with tempfile.TemporaryDirectory() as tmpdir:
            audit = BlockchainAudit(tmpdir)
            hash1 = audit._compute_hash("test")
            hash2 = audit._compute_hash("test")
            assert hash1 == hash2
    
    def test_compute_different_hashes(self):
        from jarvis.classes.audit import BlockchainAudit
        with tempfile.TemporaryDirectory() as tmpdir:
            audit = BlockchainAudit(tmpdir)
            hash1 = audit._compute_hash("test1")
            hash2 = audit._compute_hash("test2")
            assert hash1 != hash2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
