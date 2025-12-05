"""Tests for jarvis/classes/session_manager.py - Persistent encrypted memory."""

import os
import pytest
import tempfile
from pathlib import Path


class TestSessionPersistence:
    """Tests for session save/load functionality."""
    
    def test_save_and_load_session(self, monkeypatch):
        from jarvis.encryption_lib import refresh_key
        refresh_key()
        with tempfile.TemporaryDirectory() as tmpdir:
            monkeypatch.setenv("AETHERIUS_SESSION_DIR", tmpdir)
            monkeypatch.setenv("AETHERIUS_PERSIST", "1")
            from jarvis.classes import session_manager
            session_manager.SESSION_DIR = Path(tmpdir)
            
            data = {"chat_history": ["hello", "world"], "project": "test"}
            assert session_manager.save_session(data, "test_session", force=True)
            
            loaded = session_manager.load_session("test_session")
            assert loaded is not None
            assert loaded["chat_history"] == ["hello", "world"]
            assert loaded["project"] == "test"
            assert "_saved_at" in loaded
    
    def test_load_nonexistent_session(self, monkeypatch):
        with tempfile.TemporaryDirectory() as tmpdir:
            monkeypatch.setenv("AETHERIUS_SESSION_DIR", tmpdir)
            from jarvis.classes import session_manager
            session_manager.SESSION_DIR = Path(tmpdir)
            
            result = session_manager.load_session("nonexistent")
            assert result is None
    
    def test_clear_session(self, monkeypatch):
        from jarvis.encryption_lib import refresh_key
        refresh_key()
        with tempfile.TemporaryDirectory() as tmpdir:
            monkeypatch.setenv("AETHERIUS_SESSION_DIR", tmpdir)
            from jarvis.classes import session_manager
            session_manager.SESSION_DIR = Path(tmpdir)
            
            session_manager.save_session({"data": "test"}, "to_delete", force=True)
            assert session_manager.clear_session("to_delete")
            assert session_manager.load_session("to_delete") is None
    
    def test_list_sessions(self, monkeypatch):
        from jarvis.encryption_lib import refresh_key
        refresh_key()
        with tempfile.TemporaryDirectory() as tmpdir:
            monkeypatch.setenv("AETHERIUS_SESSION_DIR", tmpdir)
            from jarvis.classes import session_manager
            session_manager.SESSION_DIR = Path(tmpdir)
            
            session_manager.save_session({"a": 1}, "session_a", force=True)
            session_manager.save_session({"b": 2}, "session_b", force=True)
            
            sessions = session_manager.list_sessions()
            assert "session_a" in sessions
            assert "session_b" in sessions
    
    def test_persist_disabled_skips_save(self, monkeypatch):
        with tempfile.TemporaryDirectory() as tmpdir:
            monkeypatch.setenv("AETHERIUS_SESSION_DIR", tmpdir)
            monkeypatch.setenv("AETHERIUS_PERSIST", "0")
            from jarvis.classes import session_manager
            session_manager.SESSION_DIR = Path(tmpdir)
            import importlib
            importlib.reload(session_manager)
            
            result = session_manager.save_session({"data": "test"}, "disabled")
            assert not result
    
    def test_encrypted_data_not_readable_raw(self, monkeypatch):
        from jarvis.encryption_lib import refresh_key
        refresh_key()
        with tempfile.TemporaryDirectory() as tmpdir:
            monkeypatch.setenv("AETHERIUS_SESSION_DIR", tmpdir)
            from jarvis.classes import session_manager
            session_manager.SESSION_DIR = Path(tmpdir)
            
            session_manager.save_session({"secret": "password123"}, "encrypted", force=True)
            raw_data = session_manager.get_session_path("encrypted").read_bytes()
            assert b"password123" not in raw_data
