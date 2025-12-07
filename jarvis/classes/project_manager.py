"""
Project Manager - Encrypted Project Storage for Aetherius
Provides CRUD operations, ZIP import/export, and encrypted file storage.
"""

import os
import json
import uuid
import zipfile
import io
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any

try:
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


class ProjectManager:
    """Manages encrypted project storage with docs system."""
    
    ALLOWED_EXTENSIONS = {
        '.md', '.txt', '.json', '.yaml', '.yml', '.py', '.js', '.ts',
        '.html', '.css', '.sh', '.sql', '.toml', '.cfg', '.ini', '.env',
        '.xml', '.csv', '.log', '.gitignore', '.dockerfile'
    }
    
    DANGEROUS_EXTENSIONS = {
        '.exe', '.dll', '.so', '.dylib', '.bin', '.bat', '.cmd', '.ps1',
        '.sh', '.jar', '.class', '.pyc', '.pyo'
    }
    
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB per file
    MAX_PROJECT_SIZE = 200 * 1024 * 1024  # 200MB per project (for batch alignment)
    
    def __init__(self, data_dir: str = "data/projects", encryption_key: Optional[bytes] = None):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.data_dir / "projects_index.enc"
        
        self.cipher = None
        if encryption_key and CRYPTO_AVAILABLE:
            try:
                self.cipher = Fernet(encryption_key)
            except Exception:
                self.cipher = None
        
        self.projects_index = self._load_index()
    
    def _load_index(self) -> Dict[str, Any]:
        """Load encrypted projects index."""
        if not self.index_file.exists():
            return {}
        
        try:
            with open(self.index_file, 'rb') as f:
                data = f.read()
            
            if self.cipher:
                data = self.cipher.decrypt(data)
            
            return json.loads(data.decode('utf-8'))
        except Exception:
            return {}
    
    def _save_index(self) -> bool:
        """Save encrypted projects index."""
        try:
            data = json.dumps(self.projects_index).encode('utf-8')
            
            if self.cipher:
                data = self.cipher.encrypt(data)
            
            with open(self.index_file, 'wb') as f:
                f.write(data)
            return True
        except Exception:
            return False
    
    def _get_project_dir(self, project_id: str) -> Path:
        """Get project directory path."""
        return self.data_dir / project_id
    
    def _encrypt_content(self, content: str) -> bytes:
        """Encrypt file content."""
        data = content.encode('utf-8')
        if self.cipher:
            return self.cipher.encrypt(data)
        return data
    
    def _decrypt_content(self, data: bytes) -> str:
        """Decrypt file content."""
        if self.cipher:
            data = self.cipher.decrypt(data)
        return data.decode('utf-8')
    
    def _is_safe_filename(self, filename: str) -> bool:
        """Check if filename is safe."""
        if not filename or len(filename) > 255:
            return False
        if '..' in filename or filename.startswith('/'):
            return False
        if any(c in filename for c in ['<', '>', ':', '"', '|', '?', '*', '\0']):
            return False
        return True
    
    def list_projects(self) -> List[Dict[str, Any]]:
        """List all projects."""
        projects = []
        for pid, info in self.projects_index.items():
            project_dir = self._get_project_dir(pid)
            files_count = len(list(project_dir.glob('*.enc'))) if project_dir.exists() else 0
            projects.append({
                'id': pid,
                'name': info.get('name', 'Untitled'),
                'description': info.get('description', ''),
                'created_at': info.get('created_at', ''),
                'updated_at': info.get('updated_at', ''),
                'files_count': files_count
            })
        return sorted(projects, key=lambda x: x.get('updated_at', ''), reverse=True)
    
    def create_project(self, name: str, description: str = '') -> Dict[str, Any]:
        """Create a new project."""
        project_id = str(uuid.uuid4())[:8]
        now = datetime.now().isoformat()
        
        project_dir = self._get_project_dir(project_id)
        project_dir.mkdir(parents=True, exist_ok=True)
        
        self.projects_index[project_id] = {
            'name': name,
            'description': description,
            'created_at': now,
            'updated_at': now
        }
        self._save_index()
        
        # Create default README
        self.add_file(project_id, 'README.md', f'# {name}\n\n{description}\n\nCreated: {now}')
        
        return self.get_project(project_id)
    
    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get project details with file list."""
        if project_id not in self.projects_index:
            return None
        
        info = self.projects_index[project_id]
        project_dir = self._get_project_dir(project_id)
        
        files = []
        if project_dir.exists():
            for f in project_dir.glob('*.enc'):
                filename = f.stem  # Remove .enc extension
                files.append({
                    'name': filename,
                    'size': f.stat().st_size,
                    'modified': datetime.fromtimestamp(f.stat().st_mtime).isoformat()
                })
        
        return {
            'id': project_id,
            'name': info.get('name', 'Untitled'),
            'description': info.get('description', ''),
            'created_at': info.get('created_at', ''),
            'updated_at': info.get('updated_at', ''),
            'files': sorted(files, key=lambda x: x['name'])
        }
    
    def update_project(self, project_id: str, name: str = None, description: str = None) -> bool:
        """Update project metadata."""
        if project_id not in self.projects_index:
            return False
        
        if name:
            self.projects_index[project_id]['name'] = name
        if description is not None:
            self.projects_index[project_id]['description'] = description
        self.projects_index[project_id]['updated_at'] = datetime.now().isoformat()
        
        return self._save_index()
    
    def delete_project(self, project_id: str) -> bool:
        """Delete a project and all its files."""
        if project_id not in self.projects_index:
            return False
        
        project_dir = self._get_project_dir(project_id)
        if project_dir.exists():
            shutil.rmtree(project_dir)
        
        del self.projects_index[project_id]
        return self._save_index()
    
    def add_file(self, project_id: str, filename: str, content: str) -> bool:
        """Add or update a file in a project."""
        if project_id not in self.projects_index:
            return False
        
        if not self._is_safe_filename(filename):
            return False
        
        if len(content) > self.MAX_FILE_SIZE:
            return False
        
        project_dir = self._get_project_dir(project_id)
        project_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = project_dir / f"{filename}.enc"
        
        try:
            encrypted = self._encrypt_content(content)
            with open(file_path, 'wb') as f:
                f.write(encrypted)
            
            self.projects_index[project_id]['updated_at'] = datetime.now().isoformat()
            self._save_index()
            return True
        except Exception:
            return False
    
    def get_file(self, project_id: str, filename: str) -> Optional[str]:
        """Get file content."""
        if project_id not in self.projects_index:
            return None
        
        project_dir = self._get_project_dir(project_id)
        file_path = project_dir / f"{filename}.enc"
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'rb') as f:
                encrypted = f.read()
            return self._decrypt_content(encrypted)
        except Exception:
            return None
    
    def delete_file(self, project_id: str, filename: str) -> bool:
        """Delete a file from a project."""
        if project_id not in self.projects_index:
            return False
        
        project_dir = self._get_project_dir(project_id)
        file_path = project_dir / f"{filename}.enc"
        
        if file_path.exists():
            file_path.unlink()
            return True
        return False
    
    def import_zip(self, zip_data: bytes, project_name: str = None) -> Dict[str, Any]:
        """Import a project from a ZIP file."""
        result = {
            'success': False,
            'project_id': None,
            'files_imported': 0,
            'files_skipped': 0,
            'errors': []
        }
        
        try:
            with zipfile.ZipFile(io.BytesIO(zip_data), 'r') as zf:
                # Security check
                total_size = sum(info.file_size for info in zf.infolist())
                if total_size > self.MAX_PROJECT_SIZE:
                    result['errors'].append(f'Project too large: {total_size} bytes (max {self.MAX_PROJECT_SIZE})')
                    return result
                
                # Detect project name from zip or use provided
                if not project_name:
                    names = zf.namelist()
                    if names and '/' in names[0]:
                        project_name = names[0].split('/')[0]
                    else:
                        project_name = 'Imported Project'
                
                # Create project
                project = self.create_project(project_name, 'Imported from ZIP')
                result['project_id'] = project['id']
                
                for info in zf.infolist():
                    if info.is_dir():
                        continue
                    
                    filename = info.filename
                    # Strip leading directory
                    if '/' in filename:
                        filename = '/'.join(filename.split('/')[1:])
                    
                    if not filename or not self._is_safe_filename(filename.replace('/', '_')):
                        result['files_skipped'] += 1
                        continue
                    
                    # Check extension
                    ext = Path(filename).suffix.lower()
                    if ext in self.DANGEROUS_EXTENSIONS:
                        result['files_skipped'] += 1
                        result['errors'].append(f'Skipped dangerous file: {filename}')
                        continue
                    
                    # Check size
                    if info.file_size > self.MAX_FILE_SIZE:
                        result['files_skipped'] += 1
                        continue
                    
                    try:
                        content = zf.read(info.filename)
                        # Try to decode as text
                        try:
                            text_content = content.decode('utf-8')
                        except UnicodeDecodeError:
                            result['files_skipped'] += 1
                            continue
                        
                        # Flatten path for storage
                        safe_filename = filename.replace('/', '_')
                        if self.add_file(result['project_id'], safe_filename, text_content):
                            result['files_imported'] += 1
                        else:
                            result['files_skipped'] += 1
                    except Exception as e:
                        result['errors'].append(str(e))
                        result['files_skipped'] += 1
                
                result['success'] = True
                
        except zipfile.BadZipFile:
            result['errors'].append('Invalid ZIP file')
        except Exception as e:
            result['errors'].append(str(e))
        
        return result
    
    def export_zip(self, project_id: str) -> Optional[bytes]:
        """Export a project as a ZIP file."""
        if project_id not in self.projects_index:
            return None
        
        project = self.get_project(project_id)
        if not project:
            return None
        
        buffer = io.BytesIO()
        
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            project_name = project['name'].replace(' ', '_')
            
            for file_info in project['files']:
                filename = file_info['name']
                content = self.get_file(project_id, filename)
                if content:
                    zf.writestr(f"{project_name}/{filename}", content)
        
        return buffer.getvalue()
    
    def export_json(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Export a project as JSON."""
        if project_id not in self.projects_index:
            return None
        
        project = self.get_project(project_id)
        if not project:
            return None
        
        export = {
            'project': project,
            'files': {}
        }
        
        for file_info in project['files']:
            filename = file_info['name']
            content = self.get_file(project_id, filename)
            if content:
                export['files'][filename] = content
        
        return export
    
    def get_all_content(self, project_id: str) -> Optional[Dict[str, str]]:
        """Get all file contents for RAG embedding."""
        if project_id not in self.projects_index:
            return None
        
        project = self.get_project(project_id)
        if not project:
            return None
        
        contents = {}
        for file_info in project['files']:
            filename = file_info['name']
            content = self.get_file(project_id, filename)
            if content:
                contents[filename] = content
        
        return contents
    
    def extract_docstrings(self, project_id: str) -> Dict[str, List[Dict[str, str]]]:
        """Extract docstrings from Python files using ast module."""
        import ast
        
        results = {}
        contents = self.get_all_content(project_id)
        
        if not contents:
            return results
        
        for filename, content in contents.items():
            if not filename.endswith('.py'):
                continue
            
            try:
                tree = ast.parse(content)
                docs = []
                
                module_doc = ast.get_docstring(tree)
                if module_doc:
                    docs.append({'type': 'module', 'name': filename, 'docstring': module_doc})
                
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        doc = ast.get_docstring(node)
                        if doc:
                            docs.append({'type': 'function', 'name': node.name, 'docstring': doc})
                    elif isinstance(node, ast.ClassDef):
                        doc = ast.get_docstring(node)
                        if doc:
                            docs.append({'type': 'class', 'name': node.name, 'docstring': doc})
                
                if docs:
                    results[filename] = docs
                    
            except SyntaxError:
                continue
        
        return results
    
    def generate_docs(self, project_id: str) -> Optional[str]:
        """Auto-generate markdown documentation from code docstrings."""
        docstrings = self.extract_docstrings(project_id)
        project = self.get_project(project_id)
        
        if not project:
            return None
        
        lines = [
            f"# {project['name']} - API Documentation",
            f"",
            f"*Auto-generated from source code*",
            f"",
        ]
        
        for filename, docs in sorted(docstrings.items()):
            lines.append(f"## {filename}")
            lines.append("")
            
            for doc in docs:
                if doc['type'] == 'module':
                    lines.append(f"### Module Documentation")
                    lines.append(f"```")
                    lines.append(doc['docstring'])
                    lines.append(f"```")
                elif doc['type'] == 'class':
                    lines.append(f"### Class: `{doc['name']}`")
                    lines.append(f"```")
                    lines.append(doc['docstring'])
                    lines.append(f"```")
                elif doc['type'] == 'function':
                    lines.append(f"#### Function: `{doc['name']}`")
                    lines.append(f"```")
                    lines.append(doc['docstring'])
                    lines.append(f"```")
                lines.append("")
        
        return "\n".join(lines)
    
    def search_files(self, project_id: str, query: str) -> List[Dict[str, Any]]:
        """Search files within a project by content or filename."""
        results = []
        contents = self.get_all_content(project_id)
        
        if not contents:
            return results
        
        query_lower = query.lower()
        
        for filename, content in contents.items():
            score = 0
            matches = []
            
            if query_lower in filename.lower():
                score += 10
            
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if query_lower in line.lower():
                    score += 1
                    matches.append({'line': i + 1, 'text': line.strip()[:100]})
            
            if score > 0:
                results.append({
                    'filename': filename,
                    'score': score,
                    'matches': matches[:5]
                })
        
        return sorted(results, key=lambda x: x['score'], reverse=True)
