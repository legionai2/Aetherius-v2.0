"""
Settings Blueprint - User settings, keybindings, and guardrails routes.
"""
from flask import Blueprint, request, jsonify, session
import bleach

settings_bp = Blueprint('settings', __name__, url_prefix='/api/settings')

config_manager = None
keybinds_manager = None
guardrails_manager = None


def init_settings(config_mgr, keybinds_mgr=None, guardrails_mgr=None):
    """Initialize with config, keybinds, and guardrails managers."""
    global config_manager, keybinds_manager, guardrails_manager
    config_manager = config_mgr
    keybinds_manager = keybinds_mgr
    guardrails_manager = guardrails_mgr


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


@settings_bp.route('/guardrails/config', methods=['GET', 'POST'])
@require_auth
def guardrails_config():
    """Get or update guardrails configuration."""
    global guardrails_manager
    if not guardrails_manager:
        from jarvis.classes.guardrails import GuardrailsManager
        guardrails_manager = GuardrailsManager()
    
    if request.method == 'GET':
        return jsonify({
            'success': True,
            'config': guardrails_manager.config
        })
    
    data = request.get_json() or {}
    
    if 'strict_mode' in data:
        if data['strict_mode']:
            guardrails_manager.enable_strict_mode()
        else:
            guardrails_manager.disable_strict_mode()
    else:
        if 'hate_speech' in data:
            severity = bleach.clean(str(data['hate_speech'].get('severity', 'high')))
            enabled = data['hate_speech'].get('enabled', True)
            guardrails_manager.config['hate_speech'] = {
                'enabled': enabled and severity != 'off',
                'severity': severity,
                'zero_tolerance': severity == 'zero_tolerance'
            }
        
        if 'pii_detection' in data:
            action = bleach.clean(str(data['pii_detection'].get('action', 'redact')))
            guardrails_manager.config['pii_detection'] = {
                'enabled': action != 'off',
                'action': action if action != 'off' else 'redact',
                'types': ['ssn', 'email', 'phone', 'credit_card']
            }
        
        if 'code_injection' in data:
            guardrails_manager.config['code_injection'] = {
                'enabled': bool(data['code_injection'].get('enabled', True)),
                'log_attempts': True
            }
        
        if 'profanity' in data:
            guardrails_manager.config['profanity'] = {
                'enabled': bool(data['profanity'].get('enabled', False)),
                'action': 'asterisk',
                'custom_words': []
            }
        
        if 'off_topic_threshold' in data:
            threshold = float(data['off_topic_threshold'])
            guardrails_manager.config['off_topic_threshold'] = max(0.0, min(1.0, threshold))
        
        if 'hallucination_threshold' in data:
            threshold = float(data['hallucination_threshold'])
            guardrails_manager.config['hallucination_threshold'] = max(0.0, min(1.0, threshold))
        
        if 'max_tokens' in data:
            max_tokens = int(data['max_tokens'])
            guardrails_manager.config['max_tokens'] = max(100, min(10000, max_tokens))
        
        if 'rate_limit' in data:
            max_queries = int(data['rate_limit'].get('max_queries_per_hour', 50))
            guardrails_manager.config['rate_limit'] = {
                'enabled': True,
                'max_queries_per_hour': max(10, min(1000, max_queries))
            }
    
    if config_manager:
        config_manager.set('guardrails', guardrails_manager.config)
    
    return jsonify({
        'success': True,
        'config': guardrails_manager.config
    })


@settings_bp.route('/guardrails/test', methods=['POST'])
@require_auth
def test_guardrails():
    """Test guardrails on sample text."""
    global guardrails_manager
    if not guardrails_manager:
        from jarvis.classes.guardrails import GuardrailsManager
        guardrails_manager = GuardrailsManager()
    
    data = request.get_json() or {}
    text = bleach.clean(str(data.get('text', '')))
    query = bleach.clean(str(data.get('query', '')))
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    result = guardrails_manager.check(text, query)
    
    return jsonify({
        'success': True,
        'passed': result.passed,
        'blocked': result.blocked,
        'flagged': result.flagged,
        'modified_response': result.modified_response,
        'processing_time_ms': result.processing_time_ms
    })


@settings_bp.route('/guardrails/stats', methods=['GET'])
@require_auth
def guardrails_stats():
    """Get guardrails usage statistics."""
    if not guardrails_manager:
        return jsonify({
            'success': True,
            'stats': {'blocked': 0, 'flagged': 0, 'total_checks': 0}
        })
    
    return jsonify({
        'success': True,
        'stats': guardrails_manager.get_stats()
    })


