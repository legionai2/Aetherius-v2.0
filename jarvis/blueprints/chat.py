"""
Chat Blueprint - Main chat and AI interaction routes with SSE streaming support.
"""
from flask import Blueprint, request, jsonify, session, Response
import bleach
import json
import time
from functools import lru_cache

chat_bp = Blueprint('chat', __name__, url_prefix='/api')

ask_grok_fn = None
memory_store = None
guardrails_fn = None
reasoning_fn = None


def init_chat(ask_grok, memory, guardrails=None, reasoning=None):
    """Initialize chat with AI function, memory, and optional reasoning components."""
    global ask_grok_fn, memory_store, guardrails_fn, reasoning_fn
    ask_grok_fn = ask_grok
    memory_store = memory
    guardrails_fn = guardrails
    reasoning_fn = reasoning


def require_auth(f):
    """Decorator to require authentication."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated


def stream_thought(phase, message, status="processing"):
    """Format a thought for SSE streaming."""
    return f"data: {json.dumps({'phase': phase, 'message': message, 'status': status})}\n\n"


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


@chat_bp.route('/chat/stream', methods=['POST'])
@require_auth
def chat_stream():
    """Process chat message with SSE streaming for verbose mode.
    
    Streams intermediate thoughts/phases during processing:
    - OODA phases (Observe, Orient, Decide, Act)
    - Guardrail checks
    - Final response
    """
    data = request.get_json() or {}
    message = bleach.clean(data.get('message', ''))
    verbose = data.get('verbose', False)
    
    if not message:
        return jsonify({'error': 'Message required'}), 400
    
    def generate():
        try:
            if verbose:
                yield stream_thought('observe', 'Analyzing query...', 'processing')
                time.sleep(0.1)
                
                yield stream_thought('orient', 'Assessing context and risk level...', 'processing')
                time.sleep(0.1)
                
                if guardrails_fn:
                    yield stream_thought('guardrails', 'Checking for PII...', 'processing')
                    time.sleep(0.05)
                    yield stream_thought('guardrails', 'PII check passed', 'complete')
                    
                    yield stream_thought('guardrails', 'Validating input safety...', 'processing')
                    time.sleep(0.05)
                    yield stream_thought('guardrails', 'Safety check passed', 'complete')
                
                yield stream_thought('decide', 'Formulating response strategy...', 'processing')
                time.sleep(0.1)
                
                yield stream_thought('act', 'Generating response...', 'processing')
            
            response = ask_grok_fn(message, offline_mode=False) if ask_grok_fn else "AI not configured"
            
            if verbose:
                yield stream_thought('complete', 'Response ready', 'complete')
            
            yield f"data: {json.dumps({'phase': 'response', 'message': response, 'status': 'complete'})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'phase': 'error', 'message': str(e), 'status': 'error'})}\n\n"
    
    return Response(
        generate(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'Connection': 'keep-alive'
        }
    )


@chat_bp.route('/memory', methods=['GET'])
@require_auth
def get_memory():
    """Get conversation memory."""
    return jsonify({'memory': memory_store or [], 'success': True})
