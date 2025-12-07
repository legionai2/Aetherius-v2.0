"""
Role-Based Access Control (RBAC) for multi-user support.
Supports admin/user/guest tiers with workspace isolation.
"""

import hashlib
import os
from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime


class Role(Enum):
    """User role tiers with permission levels."""
    GUEST = 0
    USER = 1
    ADMIN = 2


@dataclass
class User:
    """User model with role and workspace."""
    username: str
    role: Role
    workspace_id: str
    created_at: datetime = field(default_factory=datetime.now)
    permissions: List[str] = field(default_factory=list)


class RBACManager:
    """
    Role-Based Access Control manager.
    Handles user authentication, authorization, and workspace isolation.
    """
    
    ROLE_PERMISSIONS = {
        Role.GUEST: ["read", "chat"],
        Role.USER: ["read", "write", "chat", "tools", "export"],
        Role.ADMIN: ["read", "write", "chat", "tools", "export", "admin", "users", "plugins"]
    }
    
    def __init__(self, storage=None):
        self.storage = storage
        self.users: Dict[str, User] = {}
        self.sessions: Dict[str, str] = {}  # token -> username
        self._load_users()
    
    def _load_users(self) -> None:
        """Load users from storage or initialize defaults."""
        if self.storage:
            try:
                data = self.storage.get_preference("rbac_users")
                if data:
                    for username, info in data.items():
                        self.users[username] = User(
                            username=username,
                            role=Role[info["role"]],
                            workspace_id=info["workspace_id"],
                            permissions=info.get("permissions", [])
                        )
            except Exception as e:
                import logging
                logging.getLogger(__name__).debug(f"RBAC data not found (fresh install): {e}")
    
    def _save_users(self) -> None:
        """Persist users to storage."""
        if self.storage:
            data = {
                u.username: {
                    "role": u.role.name,
                    "workspace_id": u.workspace_id,
                    "permissions": u.permissions
                }
                for u in self.users.values()
            }
            self.storage.set_preference("rbac_users", data)
    
    def create_user(self, username: str, role: Role = Role.USER, 
                   workspace_id: str = None) -> User:
        """Create a new user with specified role."""
        workspace_id = workspace_id or f"ws_{username}_{os.urandom(4).hex()}"
        user = User(username=username, role=role, workspace_id=workspace_id)
        user.permissions = self.ROLE_PERMISSIONS.get(role, [])
        self.users[username] = user
        self._save_users()
        return user
    
    def get_user(self, username: str) -> Optional[User]:
        """Retrieve user by username."""
        return self.users.get(username)
    
    def check_permission(self, username: str, permission: str) -> bool:
        """Check if user has specified permission."""
        user = self.users.get(username)
        if not user:
            return False
        role_perms = self.ROLE_PERMISSIONS.get(user.role, [])
        return permission in role_perms or permission in user.permissions
    
    def promote_user(self, username: str, new_role: Role) -> bool:
        """Promote/demote user to new role."""
        if username in self.users:
            self.users[username].role = new_role
            self.users[username].permissions = self.ROLE_PERMISSIONS.get(new_role, [])
            self._save_users()
            return True
        return False
    
    def create_session(self, username: str) -> Optional[str]:
        """Create session token for user."""
        if username in self.users:
            token = hashlib.sha256(os.urandom(32)).hexdigest()[:32]
            self.sessions[token] = username
            return token
        return None
    
    def validate_session(self, token: str) -> Optional[User]:
        """Validate session token and return user."""
        username = self.sessions.get(token)
        return self.users.get(username) if username else None
    
    def revoke_session(self, token: str) -> bool:
        """Revoke a session token."""
        if token in self.sessions:
            del self.sessions[token]
            return True
        return False
    
    def list_users(self, role: Role = None) -> List[User]:
        """List users, optionally filtered by role."""
        users = list(self.users.values())
        if role:
            users = [u for u in users if u.role == role]
        return users
