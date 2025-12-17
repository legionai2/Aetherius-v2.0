"""
Comprehensive tests for jarvis/schemas/api.py
Targets: Pydantic models for API validation
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pydantic import ValidationError


class TestApiSchemasImport:
    """Test API schema imports."""
    
    def test_api_import(self):
        from jarvis.schemas import api
        assert api is not None
    
    def test_login_request_import(self):
        from jarvis.schemas.api import LoginRequest
        assert LoginRequest is not None
    
    def test_chat_request_import(self):
        from jarvis.schemas.api import ChatRequest
        assert ChatRequest is not None
    
    def test_task_request_import(self):
        from jarvis.schemas.api import TaskRequest
        assert TaskRequest is not None


class TestLoginRequest:
    """Test LoginRequest model."""
    
    def test_valid_login(self):
        from jarvis.schemas.api import LoginRequest
        req = LoginRequest(username="testuser", password="password123")
        assert req.username == "testuser"
    
    def test_username_too_short(self):
        from jarvis.schemas.api import LoginRequest
        with pytest.raises(ValidationError):
            LoginRequest(username="ab", password="password123")
    
    def test_password_too_short(self):
        from jarvis.schemas.api import LoginRequest
        with pytest.raises(ValidationError):
            LoginRequest(username="testuser", password="short")
    
    def test_username_with_underscore(self):
        from jarvis.schemas.api import LoginRequest
        req = LoginRequest(username="test_user", password="password123")
        assert req.username == "test_user"
    
    def test_username_with_dash(self):
        from jarvis.schemas.api import LoginRequest
        req = LoginRequest(username="test-user", password="password123")
        assert req.username == "test-user"
    
    def test_username_invalid_chars(self):
        from jarvis.schemas.api import LoginRequest
        with pytest.raises(ValidationError):
            LoginRequest(username="test@user", password="password123")


class TestTOTPRequest:
    """Test TOTP-related models."""
    
    def test_valid_totp(self):
        from jarvis.schemas.api import TOTPRequest
        req = TOTPRequest(code="123456")
        assert req.code == "123456"
    
    def test_totp_non_numeric(self):
        from jarvis.schemas.api import TOTPRequest
        with pytest.raises(ValidationError):
            TOTPRequest(code="abcdef")
    
    def test_totp_too_short(self):
        from jarvis.schemas.api import TOTPRequest
        with pytest.raises(ValidationError):
            TOTPRequest(code="12345")
    
    def test_totp_too_long(self):
        from jarvis.schemas.api import TOTPRequest
        with pytest.raises(ValidationError):
            TOTPRequest(code="1234567")


class TestTOTPSetupRequest:
    """Test TOTP setup model."""
    
    def test_valid_setup(self):
        from jarvis.schemas.api import TOTPSetupRequest
        req = TOTPSetupRequest(code="654321")
        assert req.code == "654321"
    
    def test_setup_non_numeric(self):
        from jarvis.schemas.api import TOTPSetupRequest
        with pytest.raises(ValidationError):
            TOTPSetupRequest(code="abc123")


class TestChatRequest:
    """Test ChatRequest model."""
    
    def test_valid_chat(self):
        from jarvis.schemas.api import ChatRequest
        req = ChatRequest(message="Hello, how are you?")
        assert req.message == "Hello, how are you?"
    
    def test_empty_message(self):
        from jarvis.schemas.api import ChatRequest
        with pytest.raises(ValidationError):
            ChatRequest(message="")
    
    def test_with_context(self):
        from jarvis.schemas.api import ChatRequest
        req = ChatRequest(message="Test", context={"key": "value"})
        assert req.context == {"key": "value"}
    
    def test_offline_mode(self):
        from jarvis.schemas.api import ChatRequest
        req = ChatRequest(message="Test", offline_mode=True)
        assert req.offline_mode is True


class TestChatHistoryRequest:
    """Test ChatHistoryRequest model."""
    
    def test_default_values(self):
        from jarvis.schemas.api import ChatHistoryRequest
        req = ChatHistoryRequest()
        assert req.limit == 50
        assert req.offset == 0
    
    def test_custom_limit(self):
        from jarvis.schemas.api import ChatHistoryRequest
        req = ChatHistoryRequest(limit=100, offset=10)
        assert req.limit == 100
        assert req.offset == 10
    
    def test_limit_too_high(self):
        from jarvis.schemas.api import ChatHistoryRequest
        with pytest.raises(ValidationError):
            ChatHistoryRequest(limit=500)
    
    def test_negative_offset(self):
        from jarvis.schemas.api import ChatHistoryRequest
        with pytest.raises(ValidationError):
            ChatHistoryRequest(offset=-1)


class TestTaskRequest:
    """Test TaskRequest model."""
    
    def test_valid_task(self):
        from jarvis.schemas.api import TaskRequest
        req = TaskRequest(task="Complete the project")
        assert req.task == "Complete the project"
        assert req.priority == "medium"
    
    def test_task_with_priority(self):
        from jarvis.schemas.api import TaskRequest
        req = TaskRequest(task="Urgent task", priority="high")
        assert req.priority == "high"
    
    def test_task_invalid_priority(self):
        from jarvis.schemas.api import TaskRequest
        with pytest.raises(ValidationError):
            TaskRequest(task="Test", priority="critical")
    
    def test_empty_task(self):
        from jarvis.schemas.api import TaskRequest
        with pytest.raises(ValidationError):
            TaskRequest(task="")


class TestTaskUpdateRequest:
    """Test TaskUpdateRequest model."""
    
    def test_update_task_text(self):
        from jarvis.schemas.api import TaskUpdateRequest
        req = TaskUpdateRequest(task="Updated task")
        assert req.task == "Updated task"
    
    def test_update_completed(self):
        from jarvis.schemas.api import TaskUpdateRequest
        req = TaskUpdateRequest(completed=True)
        assert req.completed is True
    
    def test_update_empty(self):
        from jarvis.schemas.api import TaskUpdateRequest
        req = TaskUpdateRequest()
        assert req.task is None


class TestNoteRequest:
    """Test NoteRequest model."""
    
    def test_valid_note(self):
        from jarvis.schemas.api import NoteRequest
        req = NoteRequest(content="This is a note")
        assert req.content == "This is a note"
    
    def test_note_with_tags(self):
        from jarvis.schemas.api import NoteRequest
        req = NoteRequest(content="Note content", tags="tag1, tag2")
        assert req.tags == "tag1, tag2"
    
    def test_empty_note(self):
        from jarvis.schemas.api import NoteRequest
        with pytest.raises(ValidationError):
            NoteRequest(content="")


class TestProjectCreateRequest:
    """Test ProjectCreateRequest model."""
    
    def test_valid_project(self):
        from jarvis.schemas.api import ProjectCreateRequest
        req = ProjectCreateRequest(name="My Project")
        assert req.name == "My Project"
    
    def test_project_with_description(self):
        from jarvis.schemas.api import ProjectCreateRequest
        req = ProjectCreateRequest(name="Project", description="A description")
        assert req.description == "A description"
    
    def test_project_empty_name(self):
        from jarvis.schemas.api import ProjectCreateRequest
        with pytest.raises(ValidationError):
            ProjectCreateRequest(name="")
    
    def test_project_invalid_chars(self):
        from jarvis.schemas.api import ProjectCreateRequest
        with pytest.raises(ValidationError):
            ProjectCreateRequest(name="project/subdir")
    
    def test_project_path_traversal(self):
        from jarvis.schemas.api import ProjectCreateRequest
        with pytest.raises(ValidationError):
            ProjectCreateRequest(name="project..name")


class TestRefreshTokenRequest:
    """Test RefreshTokenRequest model."""
    
    def test_refresh_token_optional(self):
        from jarvis.schemas.api import RefreshTokenRequest
        req = RefreshTokenRequest()
        assert req.refresh_token is None
    
    def test_refresh_token_provided(self):
        from jarvis.schemas.api import RefreshTokenRequest
        req = RefreshTokenRequest(refresh_token="token123")
        assert req.refresh_token == "token123"


class TestTwoFactorLoginRequest:
    """Test TwoFactorLoginRequest model."""
    
    def test_valid_2fa_login(self):
        from jarvis.schemas.api import TwoFactorLoginRequest
        req = TwoFactorLoginRequest(temp_token="abcdefghijk", code="123456")
        assert req.temp_token == "abcdefghijk"
        assert req.code == "123456"
    
    def test_short_temp_token(self):
        from jarvis.schemas.api import TwoFactorLoginRequest
        with pytest.raises(ValidationError):
            TwoFactorLoginRequest(temp_token="short", code="123456")


class TestProjectSearchRequest:
    """Test ProjectSearchRequest model."""
    
    def test_project_search_import(self):
        from jarvis.schemas.api import ProjectSearchRequest
        req = ProjectSearchRequest(query="test")
        assert req.query == "test"


class TestTOTPDisableRequest:
    """Test TOTPDisableRequest model."""
    
    def test_valid_disable(self):
        from jarvis.schemas.api import TOTPDisableRequest
        req = TOTPDisableRequest(password="password123", code="123456")
        assert req.password == "password123"
        assert req.code == "123456"


class TestTaskDeleteRequest:
    """Test TaskDeleteRequest model."""
    
    def test_valid_delete(self):
        from jarvis.schemas.api import TaskDeleteRequest
        req = TaskDeleteRequest(task_id="task_123")
        assert req.task_id == "task_123"
    
    def test_empty_task_id(self):
        from jarvis.schemas.api import TaskDeleteRequest
        with pytest.raises(ValidationError):
            TaskDeleteRequest(task_id="")


class TestNoteUpdateRequest:
    """Test NoteUpdateRequest model."""
    
    def test_update_content(self):
        from jarvis.schemas.api import NoteUpdateRequest
        req = NoteUpdateRequest(content="Updated content")
        assert req.content == "Updated content"
    
    def test_update_tags(self):
        from jarvis.schemas.api import NoteUpdateRequest
        req = NoteUpdateRequest(tags="new, tags")
        assert req.tags == "new, tags"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
