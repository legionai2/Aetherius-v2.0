"""Comprehensive tests for session_manager.py - Target 90%+ coverage."""

import json
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


class TestGetSessionPath:
    """Test session path resolution."""

    def test_get_session_path_default(self, tmp_path):
        with patch("jarvis.classes.session_manager.SESSION_DIR", tmp_path):
            from jarvis.classes.session_manager import get_session_path

            path = get_session_path()
            assert path.suffix == ".enc"
            assert "default" in path.name

    def test_get_session_path_custom_id(self, tmp_path):
        with patch("jarvis.classes.session_manager.SESSION_DIR", tmp_path):
            from jarvis.classes.session_manager import get_session_path

            path = get_session_path("custom_session")
            assert "custom_session" in path.name

    def test_get_session_path_creates_dir(self, tmp_path):
        session_dir = tmp_path / "sessions"
        with patch("jarvis.classes.session_manager.SESSION_DIR", session_dir):
            from jarvis.classes.session_manager import get_session_path

            get_session_path("test")
            assert session_dir.exists()


class TestSaveSession:
    """Test session saving."""

    @pytest.fixture
    def session_setup(self, tmp_path):
        session_dir = tmp_path / "sessions"
        with (
            patch("jarvis.classes.session_manager.SESSION_DIR", session_dir),
            patch("jarvis.classes.session_manager.PERSIST_ENABLED", True),
        ):
            yield session_dir

    def test_save_session_success(self, session_setup):
        from jarvis.classes.session_manager import get_session_path, save_session

        with (
            patch("jarvis.classes.session_manager.refresh_key"),
            patch("jarvis.classes.session_manager.encrypt", return_value=b"encrypted"),
        ):
            result = save_session({"key": "value"}, "test_session", force=True)
            assert result == True

    def test_save_session_disabled(self, tmp_path):
        with (
            patch("jarvis.classes.session_manager.SESSION_DIR", tmp_path),
            patch("jarvis.classes.session_manager.PERSIST_ENABLED", False),
        ):
            from jarvis.classes.session_manager import save_session

            result = save_session({"key": "value"})
            assert result == False

    def test_save_session_force_when_disabled(self, tmp_path):
        with (
            patch("jarvis.classes.session_manager.SESSION_DIR", tmp_path),
            patch("jarvis.classes.session_manager.PERSIST_ENABLED", False),
            patch("jarvis.classes.session_manager.refresh_key"),
            patch("jarvis.classes.session_manager.encrypt", return_value=b"encrypted"),
        ):
            from jarvis.classes.session_manager import save_session

            result = save_session({"key": "value"}, force=True)
            assert result == True

    def test_save_session_adds_timestamp(self, session_setup):
        from jarvis.classes.session_manager import save_session

        captured_data = {}

        def mock_encrypt(data):
            captured_data["json"] = data
            return b"encrypted"

        with (
            patch("jarvis.classes.session_manager.refresh_key"),
            patch("jarvis.classes.session_manager.encrypt", side_effect=mock_encrypt),
        ):
            save_session({"key": "value"}, force=True)
            parsed = json.loads(captured_data["json"].decode())
            assert "_saved_at" in parsed

    def test_save_session_exception(self, session_setup):
        from jarvis.classes.session_manager import save_session

        with patch("jarvis.classes.session_manager.refresh_key", side_effect=Exception("Key error")):
            result = save_session({"key": "value"}, force=True)
            assert result == False


class TestLoadSession:
    """Test session loading."""

    @pytest.fixture
    def session_setup(self, tmp_path):
        session_dir = tmp_path / "sessions"
        session_dir.mkdir(parents=True, exist_ok=True)
        with patch("jarvis.classes.session_manager.SESSION_DIR", session_dir):
            yield session_dir

    def test_load_session_not_found(self, session_setup):
        from jarvis.classes.session_manager import load_session

        result = load_session("nonexistent")
        assert result is None

    def test_load_session_success(self, session_setup):
        from jarvis.classes.session_manager import get_session_path, load_session

        session_file = session_setup / "test.enc"
        session_file.write_bytes(b"encrypted_data")

        decrypted_json = json.dumps({"key": "value"}).encode()
        with (
            patch("jarvis.classes.session_manager.refresh_key"),
            patch("jarvis.classes.session_manager.decrypt", return_value=decrypted_json),
        ):
            result = load_session("test")
            assert result == {"key": "value"}

    def test_load_session_decrypt_error(self, session_setup):
        from jarvis.classes.session_manager import load_session

        session_file = session_setup / "bad.enc"
        session_file.write_bytes(b"corrupted")

        with (
            patch("jarvis.classes.session_manager.refresh_key"),
            patch("jarvis.classes.session_manager.decrypt", side_effect=Exception("Decrypt failed")),
        ):
            result = load_session("bad")
            assert result is None


class TestClearSession:
    """Test session clearing."""

    def test_clear_session_exists(self, tmp_path):
        session_dir = tmp_path / "sessions"
        session_dir.mkdir(parents=True, exist_ok=True)
        session_file = session_dir / "to_delete.enc"
        session_file.write_text("data")

        with patch("jarvis.classes.session_manager.SESSION_DIR", session_dir):
            from jarvis.classes.session_manager import clear_session

            result = clear_session("to_delete")
            assert result == True
            assert not session_file.exists()

    def test_clear_session_not_exists(self, tmp_path):
        with patch("jarvis.classes.session_manager.SESSION_DIR", tmp_path):
            from jarvis.classes.session_manager import clear_session

            result = clear_session("nonexistent")
            assert result == False


class TestListSessions:
    """Test session listing."""

    def test_list_sessions_empty(self, tmp_path):
        session_dir = tmp_path / "sessions"
        with patch("jarvis.classes.session_manager.SESSION_DIR", session_dir):
            from jarvis.classes.session_manager import list_sessions

            result = list_sessions()
            assert result == []

    def test_list_sessions_with_files(self, tmp_path):
        session_dir = tmp_path / "sessions"
        session_dir.mkdir(parents=True, exist_ok=True)
        (session_dir / "session1.enc").write_text("data")
        (session_dir / "session2.enc").write_text("data")
        (session_dir / "other.txt").write_text("data")

        with patch("jarvis.classes.session_manager.SESSION_DIR", session_dir):
            from jarvis.classes.session_manager import list_sessions

            result = list_sessions()
            assert "session1" in result
            assert "session2" in result
            assert "other" not in result


class TestPersistEnabled:
    """Test persistence flag."""

    def test_persist_enabled_default(self):
        from jarvis.classes.session_manager import PERSIST_ENABLED

        assert isinstance(PERSIST_ENABLED, bool)
