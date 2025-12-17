"""
Comprehensive tests for jarvis/classes/project_manager.py
Targets: ProjectManager class
"""

import pytest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from pathlib import Path


class TestProjectManagerImport:
    """Test project_manager module imports."""
    
    def test_project_manager_import(self):
        from jarvis.classes import project_manager
        assert project_manager is not None
    
    def test_project_manager_class_import(self):
        from jarvis.classes.project_manager import ProjectManager
        assert ProjectManager is not None
    
    def test_crypto_available(self):
        from jarvis.classes.project_manager import CRYPTO_AVAILABLE
        assert isinstance(CRYPTO_AVAILABLE, bool)


class TestProjectManagerConstants:
    """Test ProjectManager constants."""
    
    def test_allowed_extensions(self):
        from jarvis.classes.project_manager import ProjectManager
        assert '.md' in ProjectManager.ALLOWED_EXTENSIONS
        assert '.py' in ProjectManager.ALLOWED_EXTENSIONS
        assert '.json' in ProjectManager.ALLOWED_EXTENSIONS
    
    def test_dangerous_extensions(self):
        from jarvis.classes.project_manager import ProjectManager
        assert '.exe' in ProjectManager.DANGEROUS_EXTENSIONS
        assert '.dll' in ProjectManager.DANGEROUS_EXTENSIONS
    
    def test_max_file_size(self):
        from jarvis.classes.project_manager import ProjectManager
        assert ProjectManager.MAX_FILE_SIZE > 0
    
    def test_max_project_size(self):
        from jarvis.classes.project_manager import ProjectManager
        assert ProjectManager.MAX_PROJECT_SIZE > 0


class TestProjectManagerInit:
    """Test ProjectManager initialization."""
    
    def test_init_creates_directory(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = os.path.join(tmpdir, "projects")
            pm = ProjectManager(data_dir)
            assert os.path.exists(data_dir)
    
    def test_init_without_encryption(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProjectManager(tmpdir)
            assert pm.cipher is None
    
    def test_init_with_encryption(self):
        from jarvis.classes.project_manager import ProjectManager, CRYPTO_AVAILABLE
        if CRYPTO_AVAILABLE:
            from cryptography.fernet import Fernet
            key = Fernet.generate_key()
            with tempfile.TemporaryDirectory() as tmpdir:
                pm = ProjectManager(tmpdir, encryption_key=key)
                assert pm.cipher is not None


class TestLoadSaveIndex:
    """Test index load/save operations."""
    
    @pytest.fixture
    def project_manager(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            yield ProjectManager(tmpdir)
    
    def test_load_empty_index(self, project_manager):
        assert project_manager.projects_index == {}
    
    def test_save_index(self, project_manager):
        project_manager.projects_index["test"] = {"name": "Test Project"}
        result = project_manager._save_index()
        assert result is True


class TestEncryptDecrypt:
    """Test encryption/decryption."""
    
    def test_encrypt_without_cipher(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProjectManager(tmpdir)
            content = "test content"
            encrypted = pm._encrypt_content(content)
            assert encrypted == content.encode('utf-8')
    
    def test_decrypt_without_cipher(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProjectManager(tmpdir)
            data = b"test content"
            decrypted = pm._decrypt_content(data)
            assert decrypted == "test content"
    
    def test_encrypt_with_cipher(self):
        from jarvis.classes.project_manager import ProjectManager, CRYPTO_AVAILABLE
        if CRYPTO_AVAILABLE:
            from cryptography.fernet import Fernet
            key = Fernet.generate_key()
            with tempfile.TemporaryDirectory() as tmpdir:
                pm = ProjectManager(tmpdir, encryption_key=key)
                content = "test content"
                encrypted = pm._encrypt_content(content)
                assert encrypted != content.encode('utf-8')


class TestSafeFilename:
    """Test filename safety checks."""
    
    def test_safe_filename(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProjectManager(tmpdir)
            assert pm._is_safe_filename("test.txt") is True
    
    def test_unsafe_filename_dotdot(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProjectManager(tmpdir)
            assert pm._is_safe_filename("../test.txt") is False
    
    def test_unsafe_filename_empty(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProjectManager(tmpdir)
            assert pm._is_safe_filename("") is False
    
    def test_unsafe_filename_absolute(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            pm = ProjectManager(tmpdir)
            assert pm._is_safe_filename("/etc/passwd") is False


class TestProjectCRUD:
    """Test project CRUD operations."""
    
    @pytest.fixture
    def project_manager(self):
        from jarvis.classes.project_manager import ProjectManager
        with tempfile.TemporaryDirectory() as tmpdir:
            yield ProjectManager(tmpdir)
    
    def test_create_project(self, project_manager):
        if hasattr(project_manager, 'create_project'):
            result = project_manager.create_project("Test Project", "A test")
            assert result is not None
    
    def test_list_projects(self, project_manager):
        if hasattr(project_manager, 'list_projects'):
            projects = project_manager.list_projects()
            assert isinstance(projects, (list, dict))
    
    def test_get_nonexistent_project(self, project_manager):
        if hasattr(project_manager, 'get_project'):
            result = project_manager.get_project("nonexistent-id")
            assert result is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
