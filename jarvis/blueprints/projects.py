"""
Projects Blueprint - Project management routes.
"""
from flask import Blueprint, request, jsonify, session
import bleach

projects_bp = Blueprint('projects', __name__, url_prefix='/api/projects')

project_manager = None


def init_projects(manager):
    """Initialize with project manager instance."""
    global project_manager
    project_manager = manager


def require_auth(f):
    """Decorator to require authentication."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated


@projects_bp.route('', methods=['GET'])
@require_auth
def get_projects():
    """Get all projects."""
    if not project_manager:
        return jsonify({'projects': [], 'success': True})
    return jsonify({'projects': project_manager.list_projects(), 'success': True})


@projects_bp.route('', methods=['POST'])
@require_auth
def create_project():
    """Create a new project."""
    data = request.get_json() or {}
    name = bleach.clean(data.get('name', ''))
    description = bleach.clean(data.get('description', ''))
    
    if not name:
        return jsonify({'error': 'Name required'}), 400
    
    project = project_manager.create_project(name, description=description)
    return jsonify({'project': project, 'success': True})


@projects_bp.route('/<project_id>', methods=['GET'])
@require_auth
def get_project(project_id):
    """Get project details."""
    project = project_manager.get_project(project_id)
    if not project:
        return jsonify({'error': 'Project not found'}), 404
    return jsonify({'project': project, 'success': True})


@projects_bp.route('/<project_id>', methods=['DELETE'])
@require_auth
def delete_project(project_id):
    """Delete a project."""
    result = project_manager.delete_project(project_id)
    return jsonify({'success': result})
