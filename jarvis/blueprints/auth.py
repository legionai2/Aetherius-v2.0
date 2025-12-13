"""
Authentication Blueprint - JWT, TOTP 2FA, and session management.
Security-first: Supports feature flags for gradual rollout.
"""
from flask import Blueprint, request, jsonify, session, current_app
import bcrypt
import os
import secrets
import time
from datetime import datetime, timedelta
from functools import wraps
from typing import Optional, Dict, List
import warnings

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

EXPECTED_USERNAME = None
EXPECTED_PASSWORD = None

JWT_ENABLED = os.getenv("AETHERIUS_USE_JWT", "false").lower() == "true"
JWT_ACCESS_EXPIRY = int(os.getenv("AETHERIUS_JWT_ACCESS_EXPIRY", "900"))
JWT_REFRESH_EXPIRY = int(os.getenv("AETHERIUS_JWT_REFRESH_EXPIRY", "604800"))

_token_blacklist: set = set()
_totp_secrets: Dict[str, str] = {}
_backup_codes: Dict[str, List[str]] = {}
_temp_tokens: Dict[str, dict] = {}
_pending_2fa: Dict[str, dict] = {}


def init_auth(username: str, password_hash: bytes):
    """Initialize auth with credentials."""
    global EXPECTED_USERNAME, EXPECTED_PASSWORD
    EXPECTED_USERNAME = username
    EXPECTED_PASSWORD = password_hash


def _get_jwt_secret() -> str:
    """Get JWT signing secret from Flask config."""
    return os.environ.get('FLASK_SECRET_KEY', 'fallback-secret-key')


def _create_jwt_token(payload: dict, expiry_seconds: int) -> str:
    """Create a JWT token."""
    try:
        import jwt
        payload['exp'] = datetime.utcnow() + timedelta(seconds=expiry_seconds)
        payload['iat'] = datetime.utcnow()
        payload['jti'] = secrets.token_hex(16)
        return jwt.encode(payload, _get_jwt_secret(), algorithm='HS256')
    except ImportError:
        return ""


def _verify_jwt_token(token: str) -> Optional[dict]:
    """Verify and decode a JWT token."""
    try:
        import jwt
        if token in _token_blacklist:
            return None
        payload = jwt.decode(token, _get_jwt_secret(), algorithms=['HS256'])
        return payload
    except Exception:
        return None


def _generate_backup_codes(count: int = 10) -> List[str]:
    """Generate single-use backup codes."""
    return [secrets.token_hex(4).upper() for _ in range(count)]


def _hash_backup_codes(codes: List[str]) -> List[bytes]:
    """Hash backup codes for secure storage."""
    return [bcrypt.hashpw(code.encode(), bcrypt.gensalt()) for code in codes]


def _verify_backup_code(username: str, code: str) -> bool:
    """Verify a backup code (consumes it on success)."""
    if username not in _backup_codes:
        return False
    
    hashed_codes = _backup_codes[username]
    for i, hashed in enumerate(hashed_codes):
        if bcrypt.checkpw(code.upper().encode(), hashed):
            _backup_codes[username].pop(i)
            return True
    return False


def require_jwt(f):
    """Decorator to require JWT authentication."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not JWT_ENABLED:
            if not session.get('authenticated'):
                return jsonify({"error": "Authentication required"}), 401
            return f(*args, **kwargs)
        
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401
        
        token = auth_header[7:]
        payload = _verify_jwt_token(token)
        if not payload:
            return jsonify({"error": "Invalid or expired token"}), 401
        
        request.jwt_payload = payload
        return f(*args, **kwargs)
    return decorated


@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and create session or JWT."""
    data = request.get_json() or {}
    username = data.get('username', '')
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'success': False, 'message': 'Username and password required'}), 400
    
    if username != EXPECTED_USERNAME or not bcrypt.checkpw(password.encode(), EXPECTED_PASSWORD):
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    if username in _totp_secrets:
        temp_token = secrets.token_hex(32)
        _pending_2fa[temp_token] = {
            'username': username,
            'created': time.time(),
            'expires': time.time() + 300
        }
        return jsonify({
            'success': True,
            'requires_2fa': True,
            'temp_token': temp_token,
            'message': 'Please provide 2FA code'
        })
    
    return _complete_login(username)


def _complete_login(username: str) -> tuple:
    """Complete login after optional 2FA verification."""
    if JWT_ENABLED:
        access_token = _create_jwt_token({'sub': username, 'type': 'access'}, JWT_ACCESS_EXPIRY)
        refresh_token = _create_jwt_token({'sub': username, 'type': 'refresh'}, JWT_REFRESH_EXPIRY)
        return jsonify({
            'success': True,
            'message': 'Logged in successfully',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'expires_in': JWT_ACCESS_EXPIRY
        })
    
    session['authenticated'] = True
    session['username'] = username
    session['last_activity'] = time.time()
    session.permanent = True
    return jsonify({'success': True, 'message': 'Logged in successfully'})


@auth_bp.route('/login/2fa', methods=['POST'])
def login_2fa():
    """Complete login with 2FA code."""
    data = request.get_json() or {}
    temp_token = data.get('temp_token', '')
    code = data.get('code', '')
    
    if not temp_token or not code:
        return jsonify({'success': False, 'message': 'Token and code required'}), 400
    
    pending = _pending_2fa.get(temp_token)
    if not pending or pending['expires'] < time.time():
        _pending_2fa.pop(temp_token, None)
        return jsonify({'success': False, 'message': 'Invalid or expired token'}), 401
    
    username = pending['username']
    
    if len(code) == 8 and _verify_backup_code(username, code):
        _pending_2fa.pop(temp_token)
        return _complete_login(username)
    
    try:
        import pyotp
        totp = pyotp.TOTP(_totp_secrets.get(username, ''))
        if totp.verify(code):
            _pending_2fa.pop(temp_token)
            return _complete_login(username)
    except ImportError:
        pass
    
    return jsonify({'success': False, 'message': 'Invalid 2FA code'}), 401


@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """Refresh access token using refresh token."""
    if not JWT_ENABLED:
        return jsonify({'success': False, 'message': 'JWT not enabled'}), 400
    
    data = request.get_json() or {}
    refresh = data.get('refresh_token', '')
    
    if not refresh:
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            refresh = auth_header[7:]
    
    payload = _verify_jwt_token(refresh)
    if not payload or payload.get('type') != 'refresh':
        return jsonify({'success': False, 'message': 'Invalid refresh token'}), 401
    
    username = payload.get('sub')
    access_token = _create_jwt_token({'sub': username, 'type': 'access'}, JWT_ACCESS_EXPIRY)
    
    return jsonify({
        'success': True,
        'access_token': access_token,
        'expires_in': JWT_ACCESS_EXPIRY
    })


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """End user session and blacklist tokens."""
    if JWT_ENABLED:
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
            _token_blacklist.add(token)
    
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})


@auth_bp.route('/status', methods=['GET'])
def status():
    """Check authentication status."""
    if JWT_ENABLED:
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            payload = _verify_jwt_token(auth_header[7:])
            if payload:
                return jsonify({
                    'authenticated': True,
                    'username': payload.get('sub'),
                    'jwt_enabled': True
                })
        return jsonify({'authenticated': False, 'jwt_enabled': True})
    
    return jsonify({
        'authenticated': session.get('authenticated', False),
        'username': session.get('username'),
        'jwt_enabled': False,
        'has_2fa': session.get('username') in _totp_secrets if session.get('username') else False
    })


@auth_bp.route('/2fa/enable', methods=['POST'])
def enable_2fa():
    """Enable 2FA for the current user."""
    if not session.get('authenticated'):
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
    
    username = session.get('username')
    
    try:
        import pyotp
        secret = pyotp.random_base32()
        _temp_tokens[username] = {'secret': secret, 'expires': time.time() + 300}
        
        totp = pyotp.TOTP(secret)
        provisioning_uri = totp.provisioning_uri(name=username, issuer_name='Aetherius')
        
        return jsonify({
            'success': True,
            'secret': secret,
            'provisioning_uri': provisioning_uri,
            'message': 'Scan QR code and verify with a code to enable 2FA'
        })
    except ImportError:
        return jsonify({'success': False, 'message': 'pyotp not installed'}), 500


@auth_bp.route('/2fa/verify', methods=['POST'])
def verify_2fa():
    """Verify 2FA setup with a code."""
    if not session.get('authenticated'):
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
    
    username = session.get('username')
    data = request.get_json() or {}
    code = data.get('code', '')
    
    if not code or len(code) != 6:
        return jsonify({'success': False, 'message': 'Valid 6-digit code required'}), 400
    
    temp = _temp_tokens.get(username)
    if not temp or temp['expires'] < time.time():
        _temp_tokens.pop(username, None)
        return jsonify({'success': False, 'message': 'Setup expired, please start again'}), 400
    
    try:
        import pyotp
        totp = pyotp.TOTP(temp['secret'])
        if totp.verify(code):
            _totp_secrets[username] = temp['secret']
            _temp_tokens.pop(username)
            
            backup_codes = _generate_backup_codes(10)
            _backup_codes[username] = _hash_backup_codes(backup_codes)
            
            return jsonify({
                'success': True,
                'message': '2FA enabled successfully',
                'backup_codes': backup_codes
            })
        return jsonify({'success': False, 'message': 'Invalid code'}), 400
    except ImportError:
        return jsonify({'success': False, 'message': 'pyotp not installed'}), 500


@auth_bp.route('/2fa/disable', methods=['POST'])
def disable_2fa():
    """Disable 2FA for the current user."""
    if not session.get('authenticated'):
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
    
    username = session.get('username')
    data = request.get_json() or {}
    password = data.get('password', '')
    code = data.get('code', '')
    
    if not password or not code:
        return jsonify({'success': False, 'message': 'Password and 2FA code required'}), 400
    
    if not bcrypt.checkpw(password.encode(), EXPECTED_PASSWORD):
        return jsonify({'success': False, 'message': 'Invalid password'}), 401
    
    if username not in _totp_secrets:
        return jsonify({'success': False, 'message': '2FA not enabled'}), 400
    
    try:
        import pyotp
        totp = pyotp.TOTP(_totp_secrets[username])
        if not totp.verify(code):
            return jsonify({'success': False, 'message': 'Invalid 2FA code'}), 400
        
        _totp_secrets.pop(username)
        _backup_codes.pop(username, None)
        
        return jsonify({'success': True, 'message': '2FA disabled successfully'})
    except ImportError:
        return jsonify({'success': False, 'message': 'pyotp not installed'}), 500


@auth_bp.route('/2fa/backup-codes', methods=['POST'])
def regenerate_backup_codes():
    """Regenerate backup codes (invalidates old ones)."""
    if not session.get('authenticated'):
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
    
    username = session.get('username')
    data = request.get_json() or {}
    code = data.get('code', '')
    
    if username not in _totp_secrets:
        return jsonify({'success': False, 'message': '2FA not enabled'}), 400
    
    try:
        import pyotp
        totp = pyotp.TOTP(_totp_secrets[username])
        if not totp.verify(code):
            return jsonify({'success': False, 'message': 'Invalid 2FA code'}), 400
        
        backup_codes = _generate_backup_codes(10)
        _backup_codes[username] = _hash_backup_codes(backup_codes)
        
        return jsonify({
            'success': True,
            'message': 'Backup codes regenerated',
            'backup_codes': backup_codes
        })
    except ImportError:
        return jsonify({'success': False, 'message': 'pyotp not installed'}), 500
