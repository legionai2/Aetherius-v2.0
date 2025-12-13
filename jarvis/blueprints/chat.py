"""
Chat Blueprint - Main chat and AI interaction routes.
"""
from flask import Blueprint, request, jsonify, session
import bleach
from functools import lru_cache

chat_bp = Blueprint('chat', __name__, url_prefix='/api')

ask_grok_fn = None
memory_store = None


def init_chat(ask_grok, memory):
    """Initialize chat with AI function and memory."""
    global ask_grok_fn, memory_store
    ask_grok_fn = ask_grok
    memory_store = memory


def require_auth(f):
    """Decorator to require authentication."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated


@chat_bp.route('/chat', methods=['POST'])
@require_auth
def chat():
    """Process chat message and return AI response."""
    data = request.get_json() or {}
    message = bleach.clean(data.get('message', ''))
    
    if not message:
        return jsonify({'error': 'Message required'}), 400
    
    try:
        response = ask_grok_fn(message, offline_mode=False) if ask_grok_fn else "AI not configured"
        return jsonify({'response': response, 'success': True})
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500


@chat_bp.route('/memory', methods=['GET'])
@require_auth
def get_memory():
    """Get conversation memory."""
    return jsonify({'memory': memory_store or [], 'success': True})
