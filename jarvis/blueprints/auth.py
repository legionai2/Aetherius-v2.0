"""
Authentication Blueprint - Login, logout, status routes.
"""
from flask import Blueprint, request, jsonify, session
import bcrypt
import os
import warnings

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

EXPECTED_USERNAME = None
EXPECTED_PASSWORD = None


def init_auth(username: str, password_hash: bytes):
    """Initialize auth with credentials."""
    global EXPECTED_USERNAME, EXPECTED_PASSWORD
    EXPECTED_USERNAME = username
    EXPECTED_PASSWORD = password_hash


@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and create session."""
    data = request.get_json() or {}
    username = data.get('username', '')
    password = data.get('password', '')
    
    if username == EXPECTED_USERNAME and bcrypt.checkpw(password.encode(), EXPECTED_PASSWORD):
        session['authenticated'] = True
        session['username'] = username
        session.permanent = True
        return jsonify({'success': True, 'message': 'Logged in successfully'})
    
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """End user session."""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})


@auth_bp.route('/status', methods=['GET'])
def status():
    """Check authentication status."""
    return jsonify({
        'authenticated': session.get('authenticated', False),
        'username': session.get('username')
    })
