"""
Settings Blueprint - User settings and keybindings routes.
"""
from flask import Blueprint, request, jsonify, session
import bleach

settings_bp = Blueprint('settings', __name__, url_prefix='/api/settings')

config_manager = None
keybinds_manager = None


def init_settings(config_mgr, keybinds_mgr=None):
    """Initialize with config and keybinds managers."""
    global config_manager, keybinds_manager
    config_manager = config_mgr
    keybinds_manager = keybinds_mgr


def require_auth(f):
    """Decorator to require authentication."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated


@settings_bp.route('', methods=['GET'])
@require_auth
def get_settings():
    """Get all user settings."""
    if not config_manager:
        return jsonify({'settings': {}, 'success': True})
    settings = getattr(config_manager, 'settings', {})
    return jsonify({'settings': settings, 'success': True})


@settings_bp.route('', methods=['POST'])
@require_auth
def update_settings():
    """Update user settings."""
    data = request.get_json() or {}
    
    if config_manager:
        for key, value in data.items():
            key = bleach.clean(str(key))
            if isinstance(value, str):
                value = bleach.clean(value)
            if hasattr(config_manager, 'settings'):
                config_manager.settings[key] = value
    
    return jsonify({'success': True})


@settings_bp.route('/keybinds', methods=['GET'])
@require_auth
def get_keybinds():
    """Get keybindings."""
    if not keybinds_manager:
        return jsonify({'keybinds': {}, 'success': True})
    return jsonify({'keybinds': keybinds_manager.get_all_bindings(), 'success': True})


@settings_bp.route('/keybinds', methods=['POST'])
@require_auth
def update_keybinds():
    """Update keybindings."""
    data = request.get_json() or {}
    
    if keybinds_manager:
        for action, keys in data.items():
            keybinds_manager.set_binding(action, keys)
    
    return jsonify({'success': True})
