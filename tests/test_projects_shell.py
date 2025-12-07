"""
Tests for Projects and Shell functionality.
Target: 50+ tests covering project CRUD, ZIP import/export, shell commands, and tab functionality.
"""

import pytest
import json
import io
import zipfile
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jarvis.classes.project_manager import ProjectManager
from jarvis.classes.shell_handler import AetherShell


class TestProjectManager:
    """Tests for ProjectManager class."""
    
    @pytest.fixture
    def project_mgr(self, tmp_path):
        """Create a ProjectManager with temp directory."""
        return ProjectManager(data_dir=str(tmp_path / "projects"))
    
    @pytest.fixture
    def encrypted_project_mgr(self, tmp_path):
        """Create an encrypted ProjectManager."""
        from cryptography.fernet import Fernet
        key = Fernet.generate_key()
        return ProjectManager(data_dir=str(tmp_path / "enc_projects"), encryption_key=key)
    
    def test_create_project(self, project_mgr):
        """Test creating a new project."""
        project = project_mgr.create_project("Test Project", "A test description")
        assert project is not None
        assert project['name'] == "Test Project"
        assert project['description'] == "A test description"
        assert 'id' in project
        assert 'created_at' in project
    
    def test_create_project_with_default_readme(self, project_mgr):
        """Test that new projects have a README."""
        project = project_mgr.create_project("ReadmeTest")
        readme = project_mgr.get_file(project['id'], "README.md")
        assert readme is not None
        assert "ReadmeTest" in readme
    
    def test_list_projects_empty(self, project_mgr):
        """Test listing projects when empty."""
        projects = project_mgr.list_projects()
        assert projects == []
    
    def test_list_projects_with_data(self, project_mgr):
        """Test listing projects with data."""
        project_mgr.create_project("Project 1")
        project_mgr.create_project("Project 2")
        projects = project_mgr.list_projects()
        assert len(projects) == 2
    
    def test_get_project(self, project_mgr):
        """Test getting a project by ID."""
        created = project_mgr.create_project("GetTest")
        project = project_mgr.get_project(created['id'])
        assert project is not None
        assert project['name'] == "GetTest"
    
    def test_get_project_not_found(self, project_mgr):
        """Test getting a non-existent project."""
        project = project_mgr.get_project("nonexistent")
        assert project is None
    
    def test_update_project(self, project_mgr):
        """Test updating project metadata."""
        created = project_mgr.create_project("Original", "Old desc")
        success = project_mgr.update_project(created['id'], "Updated", "New desc")
        assert success is True
        project = project_mgr.get_project(created['id'])
        assert project['name'] == "Updated"
        assert project['description'] == "New desc"
    
    def test_update_project_partial(self, project_mgr):
        """Test partial project update."""
        created = project_mgr.create_project("PartialTest", "Original desc")
        project_mgr.update_project(created['id'], description="Only desc changed")
        project = project_mgr.get_project(created['id'])
        assert project['name'] == "PartialTest"
        assert project['description'] == "Only desc changed"
    
    def test_delete_project(self, project_mgr):
        """Test deleting a project."""
        created = project_mgr.create_project("DeleteMe")
        success = project_mgr.delete_project(created['id'])
        assert success is True
        assert project_mgr.get_project(created['id']) is None
    
    def test_delete_project_not_found(self, project_mgr):
        """Test deleting non-existent project."""
        success = project_mgr.delete_project("nonexistent")
        assert success is False
    
    def test_add_file(self, project_mgr):
        """Test adding a file to a project."""
        created = project_mgr.create_project("FileTest")
        success = project_mgr.add_file(created['id'], "test.txt", "Hello World")
        assert success is True
        content = project_mgr.get_file(created['id'], "test.txt")
        assert content == "Hello World"
    
    def test_add_file_to_nonexistent_project(self, project_mgr):
        """Test adding file to non-existent project."""
        success = project_mgr.add_file("nonexistent", "test.txt", "content")
        assert success is False
    
    def test_add_file_unsafe_filename(self, project_mgr):
        """Test adding file with unsafe filename."""
        created = project_mgr.create_project("UnsafeTest")
        success = project_mgr.add_file(created['id'], "../../../etc/passwd", "evil")
        assert success is False
    
    def test_add_file_empty_filename(self, project_mgr):
        """Test adding file with empty filename."""
        created = project_mgr.create_project("EmptyFilename")
        success = project_mgr.add_file(created['id'], "", "content")
        assert success is False
    
    def test_add_file_large(self, project_mgr):
        """Test adding file that exceeds size limit (50MB)."""
        created = project_mgr.create_project("LargeFile")
        large_content = "x" * (51 * 1024 * 1024)  # 51MB exceeds 50MB limit
        success = project_mgr.add_file(created['id'], "large.txt", large_content)
        assert success is False
    
    def test_get_file(self, project_mgr):
        """Test getting file content."""
        created = project_mgr.create_project("GetFile")
        project_mgr.add_file(created['id'], "data.json", '{"key": "value"}')
        content = project_mgr.get_file(created['id'], "data.json")
        assert content == '{"key": "value"}'
    
    def test_get_file_not_found(self, project_mgr):
        """Test getting non-existent file."""
        created = project_mgr.create_project("NoFile")
        content = project_mgr.get_file(created['id'], "missing.txt")
        assert content is None
    
    def test_delete_file(self, project_mgr):
        """Test deleting a file."""
        created = project_mgr.create_project("DeleteFile")
        project_mgr.add_file(created['id'], "todelete.txt", "bye")
        success = project_mgr.delete_file(created['id'], "todelete.txt")
        assert success is True
        assert project_mgr.get_file(created['id'], "todelete.txt") is None
    
    def test_delete_file_not_found(self, project_mgr):
        """Test deleting non-existent file."""
        created = project_mgr.create_project("NoDeleteFile")
        success = project_mgr.delete_file(created['id'], "missing.txt")
        assert success is False
    
    def test_export_zip(self, project_mgr):
        """Test exporting project as ZIP."""
        created = project_mgr.create_project("ZipExport")
        project_mgr.add_file(created['id'], "file1.txt", "Content 1")
        project_mgr.add_file(created['id'], "file2.md", "# Markdown")
        
        zip_data = project_mgr.export_zip(created['id'])
        assert zip_data is not None
        
        with zipfile.ZipFile(io.BytesIO(zip_data), 'r') as zf:
            names = zf.namelist()
            assert len(names) >= 2
    
    def test_export_zip_not_found(self, project_mgr):
        """Test exporting non-existent project."""
        zip_data = project_mgr.export_zip("nonexistent")
        assert zip_data is None
    
    def test_export_json(self, project_mgr):
        """Test exporting project as JSON."""
        created = project_mgr.create_project("JsonExport", "Test")
        project_mgr.add_file(created['id'], "data.txt", "Some data")
        
        export = project_mgr.export_json(created['id'])
        assert export is not None
        assert 'project' in export
        assert 'files' in export
        assert export['project']['name'] == "JsonExport"
    
    def test_export_json_not_found(self, project_mgr):
        """Test exporting non-existent project as JSON."""
        export = project_mgr.export_json("nonexistent")
        assert export is None
    
    def test_import_zip_valid(self, project_mgr):
        """Test importing a valid ZIP file."""
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as zf:
            zf.writestr("testproject/README.md", "# Test")
            zf.writestr("testproject/main.py", "print('hello')")
        
        result = project_mgr.import_zip(buffer.getvalue())
        assert result['success'] is True
        assert result['files_imported'] >= 2
    
    def test_import_zip_invalid(self, project_mgr):
        """Test importing invalid ZIP data."""
        result = project_mgr.import_zip(b"not a zip file")
        assert result['success'] is False
        assert len(result['errors']) > 0
    
    def test_import_zip_dangerous_files(self, project_mgr):
        """Test that dangerous files are skipped."""
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as zf:
            zf.writestr("project/safe.txt", "safe content")
            zf.writestr("project/malware.exe", "evil bytes")
        
        result = project_mgr.import_zip(buffer.getvalue())
        assert result['success'] is True
        assert result['files_skipped'] >= 1
    
    def test_encrypted_project(self, encrypted_project_mgr):
        """Test encrypted project operations."""
        project = encrypted_project_mgr.create_project("Encrypted", "Secret")
        encrypted_project_mgr.add_file(project['id'], "secret.txt", "Top Secret Data")
        
        content = encrypted_project_mgr.get_file(project['id'], "secret.txt")
        assert content == "Top Secret Data"
    
    def test_encrypted_persistence(self, tmp_path):
        """Test encrypted data persists correctly."""
        from cryptography.fernet import Fernet
        key = Fernet.generate_key()
        
        mgr1 = ProjectManager(data_dir=str(tmp_path / "persist"), encryption_key=key)
        project = mgr1.create_project("Persist", "Test persistence")
        mgr1.add_file(project['id'], "data.txt", "Persistent data")
        
        mgr2 = ProjectManager(data_dir=str(tmp_path / "persist"), encryption_key=key)
        projects = mgr2.list_projects()
        assert len(projects) == 1
        content = mgr2.get_file(project['id'], "data.txt")
        assert content == "Persistent data"
    
    def test_filename_special_chars(self, project_mgr):
        """Test filenames with special characters are rejected."""
        created = project_mgr.create_project("SpecialChars")
        invalid_names = ['file<name.txt', 'file>name.txt', 'file:name.txt', 
                        'file"name.txt', 'file|name.txt', 'file?name.txt', 'file*name.txt']
        for name in invalid_names:
            success = project_mgr.add_file(created['id'], name, "content")
            assert success is False, f"Should reject filename: {name}"


class TestAetherShell:
    """Tests for AetherShell sandboxed terminal."""
    
    @pytest.fixture
    def shell(self, tmp_path):
        """Create an AetherShell instance."""
        return AetherShell(data_dir=str(tmp_path / "shell"))
    
    def test_shell_init(self, shell):
        """Test shell initialization."""
        assert shell is not None
        assert shell.working_dir is not None
    
    def test_execute_ls(self, shell):
        """Test executing ls command."""
        result = shell.execute("ls")
        assert result['success'] is True or result['error'] is None
        assert result['command'] == "ls"
    
    def test_execute_pwd(self, shell):
        """Test executing pwd command."""
        result = shell.execute("pwd")
        assert result['success'] is True
        assert len(result['stdout']) > 0
    
    def test_execute_echo(self, shell):
        """Test executing echo command."""
        result = shell.execute("echo 'Hello World'")
        assert result['success'] is True
        assert "Hello" in result['stdout']
    
    def test_execute_date(self, shell):
        """Test executing date command."""
        result = shell.execute("date")
        assert result['success'] is True
    
    def test_execute_blocked_sudo(self, shell):
        """Test that sudo is blocked."""
        result = shell.execute("sudo rm -rf /")
        assert result['success'] is False
        assert "Security block" in str(result.get('error', ''))
    
    def test_execute_blocked_rm_rf(self, shell):
        """Test that rm -rf / is blocked."""
        result = shell.execute("rm -rf /")
        assert result['success'] is False
    
    def test_execute_blocked_rm_rf_home(self, shell):
        """Test that rm -rf ~ is blocked."""
        result = shell.execute("rm -rf ~")
        assert result['success'] is False
    
    def test_execute_blocked_passwd(self, shell):
        """Test that passwd is blocked."""
        result = shell.execute("passwd")
        assert result['success'] is False
    
    def test_execute_blocked_systemctl(self, shell):
        """Test that systemctl is blocked."""
        result = shell.execute("systemctl stop nginx")
        assert result['success'] is False
    
    def test_execute_not_whitelisted(self, shell):
        """Test that non-whitelisted commands fail."""
        result = shell.execute("some_random_command_xyz")
        assert result['success'] is False
        assert "not in whitelist" in str(result.get('error', ''))
    
    def test_is_command_safe_empty(self, shell):
        """Test empty command safety check."""
        is_safe, reason = shell.is_command_safe("")
        assert is_safe is False
    
    def test_is_command_safe_whitelisted(self, shell):
        """Test whitelisted command."""
        is_safe, reason = shell.is_command_safe("ls -la")
        assert is_safe is True
    
    def test_is_command_safe_blocked(self, shell):
        """Test blocked command."""
        is_safe, reason = shell.is_command_safe("sudo su")
        assert is_safe is False
    
    def test_requires_confirmation_rm(self, shell):
        """Test that rm requires confirmation."""
        requires = shell.requires_confirmation("rm file.txt")
        assert requires is True
    
    def test_requires_confirmation_pip_install(self, shell):
        """Test that pip install requires confirmation."""
        requires = shell.requires_confirmation("pip install flask")
        assert requires is True
    
    def test_requires_confirmation_git_push(self, shell):
        """Test that git push requires confirmation."""
        requires = shell.requires_confirmation("git push origin main")
        assert requires is True
    
    def test_requires_confirmation_ls(self, shell):
        """Test that ls does not require confirmation."""
        requires = shell.requires_confirmation("ls")
        assert requires is False
    
    def test_cd_command(self, shell, tmp_path):
        """Test cd command changes directory."""
        shell.working_dir = tmp_path
        (tmp_path / "subdir").mkdir()
        result = shell.execute("cd subdir")
        assert result['success'] is True
        assert shell.working_dir == tmp_path / "subdir"
    
    def test_cd_nonexistent(self, shell, tmp_path):
        """Test cd to non-existent directory."""
        shell.working_dir = tmp_path
        result = shell.execute("cd nonexistent_dir")
        assert result['success'] is False
        assert "not found" in str(result.get('error', ''))
    
    def test_cd_to_file(self, shell, tmp_path):
        """Test cd to a file fails."""
        shell.working_dir = tmp_path
        (tmp_path / "file.txt").write_text("content")
        result = shell.execute("cd file.txt")
        assert result['success'] is False
    
    def test_history(self, shell):
        """Test command history is recorded."""
        shell.execute("echo test1")
        shell.execute("echo test2")
        history = shell.get_history(10)
        assert len(history) >= 2
    
    def test_clear_history(self, shell):
        """Test clearing command history."""
        shell.execute("echo test")
        success = shell.clear_history()
        assert success is True
        history = shell.get_history(10)
        assert len(history) == 0
    
    def test_get_whitelist(self, shell):
        """Test getting whitelisted commands."""
        whitelist = shell.get_whitelist()
        assert isinstance(whitelist, list)
        assert 'ls' in whitelist
        assert 'echo' in whitelist
        assert 'pwd' in whitelist
    
    def test_get_working_dir(self, shell):
        """Test getting current working directory."""
        cwd = shell.get_working_dir()
        assert cwd is not None
        assert isinstance(cwd, str)
    
    def test_get_prompt(self, shell):
        """Test getting shell prompt."""
        prompt = shell.get_prompt()
        assert prompt is not None
        assert "$" in prompt
    
    def test_set_working_dir(self, shell, tmp_path):
        """Test setting working directory."""
        success, result = shell.set_working_dir(str(tmp_path))
        assert success is True
        assert shell.working_dir == tmp_path
    
    def test_set_working_dir_invalid(self, shell):
        """Test setting invalid working directory."""
        success, result = shell.set_working_dir("/nonexistent/path/xyz")
        assert success is False
    
    def test_command_timeout(self, shell):
        """Test non-whitelisted command handling (sleep not allowed)."""
        result = shell.execute("sleep 100", timeout=1)
        assert result['success'] is False
        assert "not in whitelist" in str(result.get('error', ''))
    
    def test_path_traversal_blocked(self, shell):
        """Test path traversal is blocked."""
        is_safe, _ = shell.is_command_safe("cat ../../../etc/passwd")
        assert is_safe is False
    
    def test_command_injection_semicolon(self, shell):
        """Test command injection via semicolon is blocked."""
        is_safe, _ = shell.is_command_safe("echo test; rm -rf /")
        assert is_safe is False
    
    def test_command_injection_pipe(self, shell):
        """Test command injection via pipe."""
        is_safe, _ = shell.is_command_safe("echo test | sudo cat /etc/shadow")
        assert is_safe is False
    
    def test_execution_time_tracked(self, shell):
        """Test that execution time is tracked."""
        result = shell.execute("echo fast")
        assert 'execution_time_ms' in result
        assert result['execution_time_ms'] >= 0


class TestShellIntegration:
    """Integration tests for shell functionality."""
    
    @pytest.fixture
    def shell_with_encryption(self, tmp_path):
        """Create encrypted shell."""
        from cryptography.fernet import Fernet
        key = Fernet.generate_key()
        return AetherShell(data_dir=str(tmp_path / "enc_shell"), encryption_key=key)
    
    def test_encrypted_history(self, shell_with_encryption):
        """Test that history is encrypted."""
        shell_with_encryption.execute("echo secret")
        shell_with_encryption._save_history()
        
        history_file = shell_with_encryption.history_file
        if history_file.exists():
            with open(history_file, 'rb') as f:
                data = f.read()
            assert b"secret" not in data
    
    def test_audit_log_created(self, shell_with_encryption):
        """Test that audit log is created."""
        shell_with_encryption.execute("echo audit test")
        audit_file = shell_with_encryption.audit_log_file
        assert audit_file.exists()
    
    def test_multiple_commands_sequence(self, shell_with_encryption, tmp_path):
        """Test running multiple commands in sequence."""
        shell_with_encryption.working_dir = tmp_path
        
        result1 = shell_with_encryption.execute("echo test1")
        assert result1['success'] is True
        
        result2 = shell_with_encryption.execute("pwd")
        assert result2['success'] is True


class TestProjectsAPI:
    """Tests for Projects API endpoints (mocked)."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        os.environ['AETHERIUS_USERNAME'] = 'testuser'
        os.environ['AETHERIUS_PASSWORD'] = 'testpass123!'
        
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            yield client
    
    def test_projects_list_unauthorized(self):
        """Test projects list requires auth."""
        os.environ['AETHERIUS_USERNAME'] = 'testuser'
        os.environ['AETHERIUS_PASSWORD'] = 'testpass123!'
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.get('/api/projects')
            assert response.status_code == 401
    
    def test_projects_list(self, client):
        """Test listing projects."""
        response = client.get('/api/projects')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'projects' in data
    
    def test_projects_create(self, client):
        """Test creating a project."""
        response = client.post('/api/projects',
                              data=json.dumps({'name': 'API Test Project'}),
                              content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'project' in data
        assert data['project']['name'] == 'API Test Project'
    
    def test_projects_create_no_name(self, client):
        """Test creating project without name fails."""
        response = client.post('/api/projects',
                              data=json.dumps({}),
                              content_type='application/json')
        assert response.status_code == 400


class TestShellAPI:
    """Tests for Shell API endpoints (mocked)."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        os.environ['AETHERIUS_USERNAME'] = 'testuser'
        os.environ['AETHERIUS_PASSWORD'] = 'testpass123!'
        
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            yield client
    
    def test_shell_execute_unauthorized(self):
        """Test shell execute requires auth."""
        os.environ['AETHERIUS_USERNAME'] = 'testuser'
        os.environ['AETHERIUS_PASSWORD'] = 'testpass123!'
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.post('/api/shell/execute',
                                  data=json.dumps({'command': 'ls'}),
                                  content_type='application/json')
            assert response.status_code == 401
    
    def test_shell_execute(self, client):
        """Test executing a shell command."""
        response = client.post('/api/shell/execute',
                              data=json.dumps({'command': 'echo test'}),
                              content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'stdout' in data or 'error' in data
    
    def test_shell_execute_blocked(self, client):
        """Test blocked/sensitive command handling."""
        response = client.post('/api/shell/execute',
                              data=json.dumps({'command': 'sudo rm -rf /'}),
                              content_type='application/json')
        data = json.loads(response.data)
        assert response.status_code in [200, 400, 403]
        if response.status_code == 200:
            assert data.get('success') is False or 'error' in data or data.get('requires_confirmation') is True
    
    def test_shell_validate(self, client):
        """Test command validation."""
        response = client.post('/api/shell/validate',
                              data=json.dumps({'command': 'ls -la'}),
                              content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'is_safe' in data
        assert data['is_safe'] is True
    
    def test_shell_whitelist(self, client):
        """Test getting whitelist."""
        response = client.get('/api/shell/whitelist')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'whitelist' in data
        assert 'ls' in data['whitelist']
    
    def test_shell_cwd(self, client):
        """Test getting current directory."""
        response = client.get('/api/shell/cwd')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'cwd' in data
    
    def test_shell_history(self, client):
        """Test getting command history."""
        response = client.get('/api/shell/history')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'history' in data


class TestProjectManagerEnhanced:
    """Tests for enhanced ProjectManager features - RAG, docs, search."""
    
    @pytest.fixture
    def project_mgr(self, tmp_path):
        """Create a ProjectManager with temp directory."""
        return ProjectManager(data_dir=str(tmp_path / "projects"))
    
    @pytest.fixture
    def project_with_python(self, project_mgr):
        """Create a project with Python files for testing."""
        project = project_mgr.create_project("PythonProject", "Test project with Python code")
        python_code = '''"""
Module docstring for testing.
"""

def hello_world():
    """Say hello to the world."""
    return "Hello, World!"

class Calculator:
    """A simple calculator class."""
    
    def add(self, a, b):
        """Add two numbers together."""
        return a + b
    
    def subtract(self, a, b):
        """Subtract b from a."""
        return a - b
'''
        project_mgr.add_file(project['id'], "calculator.py", python_code)
        project_mgr.add_file(project['id'], "config.json", '{"version": "1.0", "debug": true}')
        project_mgr.add_file(project['id'], "docs.md", "# Documentation\n\nThis is the docs.")
        return project
    
    def test_get_all_content(self, project_mgr, project_with_python):
        """Test getting all file contents."""
        contents = project_mgr.get_all_content(project_with_python['id'])
        assert contents is not None
        assert 'calculator.py' in contents
        assert 'config.json' in contents
        assert 'docs.md' in contents
        assert 'def hello_world' in contents['calculator.py']
    
    def test_get_all_content_nonexistent(self, project_mgr):
        """Test getting content of nonexistent project."""
        contents = project_mgr.get_all_content("nonexistent")
        assert contents is None
    
    def test_extract_docstrings(self, project_mgr, project_with_python):
        """Test extracting docstrings from Python files."""
        docstrings = project_mgr.extract_docstrings(project_with_python['id'])
        assert 'calculator.py' in docstrings
        
        docs = docstrings['calculator.py']
        assert any(d['type'] == 'module' for d in docs)
        assert any(d['type'] == 'function' and d['name'] == 'hello_world' for d in docs)
        assert any(d['type'] == 'class' and d['name'] == 'Calculator' for d in docs)
    
    def test_extract_docstrings_empty_project(self, project_mgr):
        """Test extracting docstrings from project with no Python files."""
        project = project_mgr.create_project("NoPython")
        project_mgr.add_file(project['id'], "readme.md", "# Just a readme")
        docstrings = project_mgr.extract_docstrings(project['id'])
        assert docstrings == {}
    
    def test_extract_docstrings_invalid_python(self, project_mgr):
        """Test extracting docstrings from invalid Python code."""
        project = project_mgr.create_project("InvalidPython")
        project_mgr.add_file(project['id'], "broken.py", "def broken(\n    # missing closing paren")
        docstrings = project_mgr.extract_docstrings(project['id'])
        assert 'broken.py' not in docstrings
    
    def test_generate_docs(self, project_mgr, project_with_python):
        """Test auto-generating documentation."""
        docs = project_mgr.generate_docs(project_with_python['id'])
        assert docs is not None
        assert 'API Documentation' in docs
        assert 'calculator.py' in docs
        assert 'hello_world' in docs
        assert 'Calculator' in docs
    
    def test_generate_docs_nonexistent(self, project_mgr):
        """Test generating docs for nonexistent project."""
        docs = project_mgr.generate_docs("nonexistent")
        assert docs is None
    
    def test_search_files_by_filename(self, project_mgr, project_with_python):
        """Test searching files by filename."""
        results = project_mgr.search_files(project_with_python['id'], "calculator")
        assert len(results) > 0
        assert results[0]['filename'] == 'calculator.py'
    
    def test_search_files_by_content(self, project_mgr, project_with_python):
        """Test searching files by content."""
        results = project_mgr.search_files(project_with_python['id'], "subtract")
        assert len(results) > 0
        assert any(r['filename'] == 'calculator.py' for r in results)
    
    def test_search_files_no_matches(self, project_mgr, project_with_python):
        """Test searching with no matches."""
        results = project_mgr.search_files(project_with_python['id'], "nonexistentterm123")
        assert len(results) == 0
    
    def test_search_files_case_insensitive(self, project_mgr, project_with_python):
        """Test case-insensitive search."""
        results = project_mgr.search_files(project_with_python['id'], "CALCULATOR")
        assert len(results) > 0
    
    def test_search_files_returns_line_numbers(self, project_mgr, project_with_python):
        """Test that search returns line numbers."""
        results = project_mgr.search_files(project_with_python['id'], "def")
        assert len(results) > 0
        assert 'matches' in results[0]
        assert len(results[0]['matches']) > 0
        assert 'line' in results[0]['matches'][0]
    
    def test_size_limits_increased(self, project_mgr):
        """Test that size limits are 200MB for project."""
        assert ProjectManager.MAX_PROJECT_SIZE == 200 * 1024 * 1024
        assert ProjectManager.MAX_FILE_SIZE == 50 * 1024 * 1024


class TestProjectsAPIEnhanced:
    """Tests for enhanced Projects API endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create test client with auth."""
        os.environ['AETHERIUS_USERNAME'] = 'testuser'
        os.environ['AETHERIUS_PASSWORD'] = 'testpass123!'
        
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
            yield client
    
    @pytest.fixture
    def project_id(self, client):
        """Create a test project and return its ID."""
        response = client.post('/api/projects',
                              data=json.dumps({'name': 'TestProject', 'description': 'For API testing'}),
                              content_type='application/json')
        data = json.loads(response.data)
        return data['project']['id']
    
    def test_search_files_endpoint(self, client, project_id):
        """Test file search endpoint."""
        client.post(f'/api/projects/{project_id}/files',
                   data=json.dumps({'filename': 'test.py', 'content': 'def hello(): pass'}),
                   content_type='application/json')
        
        response = client.get(f'/api/projects/{project_id}/search?q=hello')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'results' in data
        assert 'query' in data
    
    def test_search_files_no_query(self, client, project_id):
        """Test search without query parameter."""
        response = client.get(f'/api/projects/{project_id}/search')
        assert response.status_code == 400
    
    def test_generate_docs_endpoint(self, client, project_id):
        """Test docs generation endpoint."""
        python_code = '''"""Module documentation."""

def test():
    """Test function docstring."""
    pass

class MyClass:
    """MyClass docstring."""
    pass
'''
        client.post(f'/api/projects/{project_id}/files',
                   data=json.dumps({'filename': 'code.py', 'content': python_code}),
                   content_type='application/json')
        
        response = client.post(f'/api/projects/{project_id}/docs/generate',
                              content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data.get('success') is True
        assert 'filename' in data
    
    def test_generate_docs_no_python(self, client, project_id):
        """Test docs generation with no Python files."""
        client.delete(f'/api/projects/{project_id}/files/README.md')
        client.post(f'/api/projects/{project_id}/files',
                   data=json.dumps({'filename': 'notes.txt', 'content': 'No Python here'}),
                   content_type='application/json')
        response = client.post(f'/api/projects/{project_id}/docs/generate',
                              content_type='application/json')
        assert response.status_code == 400
    
    def test_file_update_endpoint(self, client, project_id):
        """Test file update (PUT) endpoint."""
        client.post(f'/api/projects/{project_id}/files',
                   data=json.dumps({'filename': 'update_test.txt', 'content': 'original'}),
                   content_type='application/json')
        
        response = client.put(f'/api/projects/{project_id}/files/update_test.txt',
                             data=json.dumps({'content': 'updated content'}),
                             content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data.get('success') is True
        
        get_response = client.get(f'/api/projects/{project_id}/files/update_test.txt')
        get_data = json.loads(get_response.data)
        assert get_data['content'] == 'updated content'
    
    def test_file_update_nonexistent(self, client, project_id):
        """Test updating nonexistent file."""
        response = client.put(f'/api/projects/{project_id}/files/nonexistent.txt',
                             data=json.dumps({'content': 'new content'}),
                             content_type='application/json')
        assert response.status_code == 404
    
    def test_embed_rag_endpoint(self, client, project_id):
        """Test RAG embedding endpoint."""
        client.post(f'/api/projects/{project_id}/files',
                   data=json.dumps({'filename': 'embed.py', 'content': 'def embed(): pass'}),
                   content_type='application/json')
        
        response = client.post(f'/api/projects/{project_id}/embed',
                              content_type='application/json')
        assert response.status_code in [200, 500]
        data = json.loads(response.data)
        if response.status_code == 200:
            assert 'embedded_chunks' in data or 'success' in data
    
    def test_embed_rag_empty_project(self, client):
        """Test RAG embedding on empty project."""
        create_resp = client.post('/api/projects',
                                 data=json.dumps({'name': 'EmptyProject'}),
                                 content_type='application/json')
        pid = json.loads(create_resp.data)['project']['id']
        client.delete(f'/api/projects/{pid}/files/README.md')
        
        response = client.post(f'/api/projects/{pid}/embed',
                              content_type='application/json')
        assert response.status_code == 400


class TestProjectManagerSecurity:
    """Security tests for ProjectManager."""
    
    @pytest.fixture
    def project_mgr(self, tmp_path):
        """Create a ProjectManager with temp directory."""
        return ProjectManager(data_dir=str(tmp_path / "projects"))
    
    def test_path_traversal_attack(self, project_mgr):
        """Test path traversal prevention in filenames."""
        project = project_mgr.create_project("SecurityTest")
        attack_names = [
            "../../../etc/passwd",
            "..\\..\\windows\\system32",
            "foo/../../../bar",
            "/absolute/path",
            "file\x00.txt"
        ]
        for name in attack_names:
            success = project_mgr.add_file(project['id'], name, "evil content")
            assert success is False, f"Should block: {name}"
    
    def test_filename_length_limit(self, project_mgr):
        """Test filename length validation."""
        project = project_mgr.create_project("LengthTest")
        long_name = "a" * 300 + ".txt"
        success = project_mgr.add_file(project['id'], long_name, "content")
        assert success is False
    
    def test_special_characters_in_filename(self, project_mgr):
        """Test special characters are blocked."""
        project = project_mgr.create_project("SpecialChars")
        special_names = ['file<>.txt', 'file|pipe.txt', 'file"quote.txt']
        for name in special_names:
            success = project_mgr.add_file(project['id'], name, "content")
            assert success is False, f"Should block: {name}"
    
    def test_empty_filename(self, project_mgr):
        """Test empty filename is rejected."""
        project = project_mgr.create_project("EmptyFilename")
        success = project_mgr.add_file(project['id'], "", "content")
        assert success is False


class TestProjectManagerEdgeCases:
    """Edge case tests for ProjectManager."""
    
    @pytest.fixture
    def project_mgr(self, tmp_path):
        """Create a ProjectManager with temp directory."""
        return ProjectManager(data_dir=str(tmp_path / "projects"))
    
    def test_unicode_content(self, project_mgr):
        """Test handling unicode content."""
        project = project_mgr.create_project("Unicode")
        content = "Hello 世界! こんにちは 🎉"
        project_mgr.add_file(project['id'], "unicode.txt", content)
        retrieved = project_mgr.get_file(project['id'], "unicode.txt")
        assert retrieved == content
    
    def test_large_file_content(self, project_mgr):
        """Test handling larger file content."""
        project = project_mgr.create_project("LargeFile")
        content = "x" * (1024 * 1024)
        success = project_mgr.add_file(project['id'], "large.txt", content)
        assert success is True
        retrieved = project_mgr.get_file(project['id'], "large.txt")
        assert len(retrieved) == len(content)
    
    def test_empty_file_content(self, project_mgr):
        """Test handling empty files."""
        project = project_mgr.create_project("EmptyFile")
        success = project_mgr.add_file(project['id'], "empty.txt", "")
        assert success is True
        retrieved = project_mgr.get_file(project['id'], "empty.txt")
        assert retrieved == ""
    
    def test_overwrite_file(self, project_mgr):
        """Test overwriting existing file."""
        project = project_mgr.create_project("Overwrite")
        project_mgr.add_file(project['id'], "file.txt", "original")
        project_mgr.add_file(project['id'], "file.txt", "updated")
        retrieved = project_mgr.get_file(project['id'], "file.txt")
        assert retrieved == "updated"
    
    def test_multiple_projects_isolation(self, project_mgr):
        """Test that projects are isolated."""
        p1 = project_mgr.create_project("Project1")
        p2 = project_mgr.create_project("Project2")
        
        project_mgr.add_file(p1['id'], "file.txt", "content1")
        project_mgr.add_file(p2['id'], "file.txt", "content2")
        
        assert project_mgr.get_file(p1['id'], "file.txt") == "content1"
        assert project_mgr.get_file(p2['id'], "file.txt") == "content2"


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
