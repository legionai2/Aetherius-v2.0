"""
Comprehensive tests for jarvis/classes/auth.py
Targets: Role, User, RBACManager
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestAuthImport:
    """Test auth module imports."""
    
    def test_auth_import(self):
        from jarvis.classes import auth
        assert auth is not None
    
    def test_role_import(self):
        from jarvis.classes.auth import Role
        assert Role is not None
    
    def test_user_import(self):
        from jarvis.classes.auth import User
        assert User is not None
    
    def test_rbac_manager_import(self):
        from jarvis.classes.auth import RBACManager
        assert RBACManager is not None


class TestRole:
    """Test Role enum."""
    
    def test_guest_role(self):
        from jarvis.classes.auth import Role
        assert Role.GUEST.value == 0
    
    def test_user_role(self):
        from jarvis.classes.auth import Role
        assert Role.USER.value == 1
    
    def test_admin_role(self):
        from jarvis.classes.auth import Role
        assert Role.ADMIN.value == 2


class TestUser:
    """Test User dataclass."""
    
    def test_create_user(self):
        from jarvis.classes.auth import User, Role
        user = User(
            username="testuser",
            role=Role.USER,
            workspace_id="ws_test"
        )
        assert user.username == "testuser"
        assert user.role == Role.USER
        assert user.workspace_id == "ws_test"
    
    def test_user_defaults(self):
        from jarvis.classes.auth import User, Role
        user = User(
            username="test",
            role=Role.GUEST,
            workspace_id="ws_1"
        )
        assert user.permissions == []


class TestRBACManager:
    """Test RBACManager class."""
    
    def test_init_without_storage(self):
        from jarvis.classes.auth import RBACManager
        rbac = RBACManager()
        assert rbac.users == {}
        assert rbac.sessions == {}
    
    def test_role_permissions(self):
        from jarvis.classes.auth import RBACManager, Role
        assert "read" in RBACManager.ROLE_PERMISSIONS[Role.GUEST]
        assert "admin" in RBACManager.ROLE_PERMISSIONS[Role.ADMIN]


class TestCreateUser:
    """Test create_user method."""
    
    def test_create_user(self):
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        user = rbac.create_user("testuser", Role.USER)
        assert user.username == "testuser"
        assert user.role == Role.USER
        assert "testuser" in rbac.users
    
    def test_create_admin(self):
        from jarvis.classes.auth import RBACManager, Role
        rbac = RBACManager()
        user = rbac.create_user("admin", Role.ADMIN)
        assert "admin" in user.permissions


class TestLoadSaveUsers:
    """Test user persistence."""
    
    def test_load_empty_storage(self):
        from jarvis.classes.auth import RBACManager
        rbac = RBACManager(storage=None)
        assert rbac.users == {}
    
    def test_save_users(self):
        from jarvis.classes.auth import RBACManager
        mock_storage = Mock()
        rbac = RBACManager(storage=mock_storage)
        rbac.create_user("test")
        rbac._save_users()
        assert mock_storage.set_preference.called


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
