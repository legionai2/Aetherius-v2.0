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


orchestration_engine = None


def get_orchestration_engine():
    """Lazy load OrchestrationEngine singleton."""
    global orchestration_engine
    if orchestration_engine is None:
        from jarvis.classes.workflow import OrchestrationEngine, WORKFLOW_CONFIG
        orchestration_engine = OrchestrationEngine()
    return orchestration_engine


@settings_bp.route('/workflow/config', methods=['GET', 'POST'])
@require_auth
def workflow_config():
    """Get or update workflow orchestration configuration."""
    from jarvis.classes.workflow import WORKFLOW_CONFIG
    
    if request.method == 'GET':
        return jsonify({
            'success': True,
            'config': WORKFLOW_CONFIG
        })
    
    data = request.get_json() or {}
    
    if 'enable_chaining' in data:
        WORKFLOW_CONFIG['enable_chaining'] = bool(data['enable_chaining'])
    if 'max_chain_length' in data:
        WORKFLOW_CONFIG['max_chain_length'] = max(3, min(20, int(data['max_chain_length'])))
    if 'escalation_timeout' in data:
        WORKFLOW_CONFIG['escalation_timeout'] = max(60, min(600, int(data['escalation_timeout'])))
    if 'retry_backoff_factor' in data:
        WORKFLOW_CONFIG['retry_backoff_factor'] = max(1.0, min(5.0, float(data['retry_backoff_factor'])))
    if 'max_retries_per_node' in data:
        WORKFLOW_CONFIG['max_retries_per_node'] = max(1, min(10, int(data['max_retries_per_node'])))
    
    if config_manager:
        config_manager.set('workflow', WORKFLOW_CONFIG)
    
    return jsonify({
        'success': True,
        'config': WORKFLOW_CONFIG
    })


@settings_bp.route('/workflow/chains', methods=['GET'])
@require_auth
def list_workflow_chains():
    """List available workflow chains."""
    engine = get_orchestration_engine()
    return jsonify({
        'success': True,
        'chains': engine.list_available_chains(),
        'active': list(engine.chains.keys())
    })


@settings_bp.route('/workflow/run', methods=['POST'])
@require_auth
def run_workflow():
    """Execute a workflow chain."""
    import asyncio
    
    engine = get_orchestration_engine()
    data = request.get_json() or {}
    
    chain_name = bleach.clean(str(data.get('chain', '')))
    input_data = data.get('input')
    
    if not chain_name:
        return jsonify({'error': 'chain name required'}), 400
    if input_data is None:
        return jsonify({'error': 'input data required'}), 400
    
    async def escalation_callback(node, error, chain, history):
        escalation_id = engine.add_to_escalation_queue({
            'node': node,
            'error': error,
            'chain': chain,
            'history': history
        })
        return {'approved': False, 'escalation_id': escalation_id}
    
    try:
        result = asyncio.run(engine.run_chain(chain_name, input_data, escalation_callback))
        return jsonify({
            'success': result.get('success', False),
            'result': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@settings_bp.route('/workflow/status/<chain_name>', methods=['GET'])
@require_auth
def workflow_chain_status(chain_name):
    """Get status of a specific workflow chain."""
    engine = get_orchestration_engine()
    chain_name = bleach.clean(str(chain_name))
    status = engine.get_chain_status(chain_name)
    return jsonify({
        'success': True,
        'status': status
    })


@settings_bp.route('/workflow/escalations', methods=['GET'])
@require_auth
def get_escalations():
    """Get pending escalations for user approval."""
    engine = get_orchestration_engine()
    pending = engine.get_pending_escalations()
    return jsonify({
        'success': True,
        'escalations': pending,
        'count': len(pending)
    })


@settings_bp.route('/workflow/escalations/<escalation_id>/approve', methods=['POST'])
@require_auth
def approve_escalation(escalation_id):
    """User approves an escalation."""
    engine = get_orchestration_engine()
    escalation_id = bleach.clean(str(escalation_id))
    data = request.get_json() or {}
    
    user_input = data.get('input')
    result = engine.resolve_escalation(escalation_id, approved=True, user_input=user_input)
    
    if not result.get('success'):
        return jsonify(result), 404
    
    return jsonify({
        'success': True,
        'message': 'Escalation approved'
    })


@settings_bp.route('/workflow/escalations/<escalation_id>/deny', methods=['POST'])
@require_auth
def deny_escalation(escalation_id):
    """User denies an escalation."""
    engine = get_orchestration_engine()
    escalation_id = bleach.clean(str(escalation_id))
    data = request.get_json() or {}
    
    reason = bleach.clean(str(data.get('reason', 'User denied')))
    result = engine.resolve_escalation(escalation_id, approved=False, reason=reason)
    
    if not result.get('success'):
        return jsonify(result), 404
    
    return jsonify({
        'success': True,
        'message': 'Escalation denied'
    })


