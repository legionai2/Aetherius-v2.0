"""
Tasks Blueprint - Task management routes.
"""
from flask import Blueprint, request, jsonify, session
import bleach

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')

task_manager = None


def init_tasks(manager):
    """Initialize with task manager instance."""
    global task_manager
    task_manager = manager


def require_auth(f):
    """Decorator to require authentication."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated


@tasks_bp.route('', methods=['GET'])
@require_auth
def get_tasks():
    """Get all tasks."""
    return jsonify({'tasks': task_manager.tasks if task_manager else [], 'success': True})


@tasks_bp.route('', methods=['POST'])
@require_auth
def add_task():
    """Add a new task."""
    data = request.get_json() or {}
    title = bleach.clean(data.get('title', ''))
    priority = data.get('priority', 'medium')
    
    if not title:
        return jsonify({'error': 'Title required'}), 400
    
    task = task_manager.add_task(title, priority=priority)
    return jsonify({'task': task, 'success': True})


@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@require_auth
def delete_task(task_id):
    """Delete a task."""
    result = task_manager.remove_task(task_id)
    return jsonify({'success': result})


@tasks_bp.route('/<int:task_id>/complete', methods=['POST'])
@require_auth
def complete_task(task_id):
    """Mark task as complete."""
    result = task_manager.complete_task(task_id)
    return jsonify({'success': result})
