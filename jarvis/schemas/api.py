"""
Pydantic models for API input validation.
Security-first: Strict validation for all endpoints.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal, List, Dict, Any
import re


class LoginRequest(BaseModel):
    """Login endpoint validation."""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8, max_length=128)
    
    @field_validator('username')
    @classmethod
    def username_alphanumeric(cls, v):
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('Username must be alphanumeric (with _ or - allowed)')
        return v


class RefreshTokenRequest(BaseModel):
    """Refresh token endpoint validation."""
    refresh_token: Optional[str] = None


class TOTPRequest(BaseModel):
    """TOTP verification endpoint validation."""
    code: str = Field(..., min_length=6, max_length=6)
    
    @field_validator('code')
    @classmethod
    def code_numeric(cls, v):
        if not v.isdigit():
            raise ValueError('TOTP code must be 6 digits')
        return v


class TOTPSetupRequest(BaseModel):
    """TOTP setup verification."""
    code: str = Field(..., min_length=6, max_length=6)
    
    @field_validator('code')
    @classmethod
    def code_numeric(cls, v):
        if not v.isdigit():
            raise ValueError('TOTP code must be 6 digits')
        return v


class TOTPDisableRequest(BaseModel):
    """TOTP disable validation."""
    password: str = Field(..., min_length=8, max_length=128)
    code: str = Field(..., min_length=6, max_length=6)


class TwoFactorLoginRequest(BaseModel):
    """Second-step 2FA login."""
    temp_token: str = Field(..., min_length=10)
    code: str = Field(..., min_length=6, max_length=8)


class ChatRequest(BaseModel):
    """Chat endpoint validation."""
    message: str = Field(..., min_length=1, max_length=4000)
    context: Optional[Dict[str, Any]] = None
    offline_mode: Optional[bool] = False


class ChatHistoryRequest(BaseModel):
    """Chat history retrieval."""
    limit: int = Field(default=50, ge=1, le=200)
    offset: int = Field(default=0, ge=0)


class TaskRequest(BaseModel):
    """Task creation validation."""
    task: str = Field(..., min_length=1, max_length=500)
    priority: Literal['low', 'medium', 'high'] = 'medium'
    due_date: Optional[str] = None
    recurrence: Optional[str] = None


class TaskUpdateRequest(BaseModel):
    """Task update validation."""
    task: Optional[str] = Field(None, min_length=1, max_length=500)
    priority: Optional[Literal['low', 'medium', 'high']] = None
    completed: Optional[bool] = None
    due_date: Optional[str] = None


class TaskDeleteRequest(BaseModel):
    """Task deletion validation."""
    task_id: str = Field(..., min_length=1, max_length=100)


class NoteRequest(BaseModel):
    """Note creation validation."""
    content: str = Field(..., min_length=1, max_length=10000)
    tags: Optional[str] = Field(None, max_length=500)


class NoteUpdateRequest(BaseModel):
    """Note update validation."""
    content: Optional[str] = Field(None, min_length=1, max_length=10000)
    tags: Optional[str] = Field(None, max_length=500)


class ProjectCreateRequest(BaseModel):
    """Project creation validation."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    
    @field_validator('name')
    @classmethod
    def safe_project_name(cls, v):
        forbidden = ['/', '\\', '..', '<', '>', ':', '"', '|', '?', '*']
        if any(c in v for c in forbidden):
            raise ValueError('Invalid characters in project name')
        return v


class ProjectSearchRequest(BaseModel):
    """Project search validation."""
    query: str = Field(..., min_length=1, max_length=200)
    limit: int = Field(default=20, ge=1, le=100)


class FileUploadRequest(BaseModel):
    """File upload validation."""
    project_id: str = Field(..., min_length=1, max_length=100)
    filename: str = Field(..., min_length=1, max_length=255)
    
    @field_validator('filename')
    @classmethod
    def safe_filename(cls, v):
        forbidden = ['/', '\\', '..', '<', '>', ':', '"', '|', '?', '*', '\x00']
        if any(c in v for c in forbidden):
            raise ValueError('Invalid characters in filename')
        return v


class SettingsUpdateRequest(BaseModel):
    """Settings update validation."""
    key: str = Field(..., min_length=1, max_length=100)
    value: str = Field(..., max_length=5000)
    
    @field_validator('key')
    @classmethod
    def safe_key(cls, v):
        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', v):
            raise ValueError('Invalid settings key format')
        return v


class KeybindingRequest(BaseModel):
    """Keybinding update validation."""
    action: str = Field(..., min_length=1, max_length=50)
    keys: str = Field(..., min_length=1, max_length=50)
    
    @field_validator('keys')
    @classmethod
    def valid_keys(cls, v):
        valid_pattern = r'^(ctrl|alt|shift|meta|\+|[a-z0-9])+$'
        if not re.match(valid_pattern, v.lower()):
            raise ValueError('Invalid key combination format')
        return v


class ShellCommandRequest(BaseModel):
    """Shell command validation."""
    command: str = Field(..., min_length=1, max_length=1000)
    timeout: int = Field(default=30, ge=1, le=300)
    
    @field_validator('command')
    @classmethod
    def block_dangerous_commands(cls, v):
        dangerous = ['rm -rf /', 'mkfs', 'dd if=', ':(){:|:&};:', 'fork bomb']
        v_lower = v.lower()
        for cmd in dangerous:
            if cmd in v_lower:
                raise ValueError('Dangerous command blocked')
        return v


class HabitRequest(BaseModel):
    """Habit creation validation."""
    name: str = Field(..., min_length=1, max_length=100)
    frequency: Optional[Literal['daily', 'weekly', 'monthly']] = 'daily'


class HabitLogRequest(BaseModel):
    """Habit logging validation."""
    habit_name: str = Field(..., min_length=1, max_length=100)


class WeatherRequest(BaseModel):
    """Weather lookup validation."""
    location: str = Field(..., min_length=1, max_length=100)


class WorkflowRunRequest(BaseModel):
    """Workflow execution validation."""
    chain_name: str = Field(..., min_length=1, max_length=100)
    input_data: Optional[Dict[str, Any]] = None


class EscalationApprovalRequest(BaseModel):
    """Escalation approval validation."""
    escalation_id: str = Field(..., min_length=1, max_length=100)
    approved: bool
    reason: Optional[str] = Field(None, max_length=500)
    override_input: Optional[Dict[str, Any]] = None


def validate_request(model_class, data: dict):
    """Validate request data against Pydantic model."""
    try:
        return model_class(**data), None
    except Exception as e:
        return None, str(e)
