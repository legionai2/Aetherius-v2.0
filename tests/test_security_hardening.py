"""
Comprehensive tests for Aetherius v2.3 Security Hardening.
Tests JWT authentication, TOTP 2FA, PBKDF2 key derivation, session timeout, and logging.
"""
import pytest
import time
import os
import re
import logging
from unittest.mock import patch, MagicMock


class TestPBKDF2KeyDerivation:
    """Tests for PBKDF2 password-derived key functions."""
    
    def test_derive_key_from_password_returns_tuple(self):
        """Derive key returns (key, salt) tuple."""
        from jarvis.classes.key_manager import derive_key_from_password
        result = derive_key_from_password("test_password")
        assert isinstance(result, tuple)
        assert len(result) == 2
    
    def test_derive_key_produces_valid_fernet_key(self):
        """Derived key is valid for Fernet encryption."""
        from jarvis.classes.key_manager import derive_key_from_password
        from cryptography.fernet import Fernet
        key, salt = derive_key_from_password("test_password")
        fernet = Fernet(key)
        plaintext = b"Hello, World!"
        ciphertext = fernet.encrypt(plaintext)
        assert fernet.decrypt(ciphertext) == plaintext
    
    def test_derive_key_same_salt_same_key(self):
        """Same password and salt produce same key."""
        from jarvis.classes.key_manager import derive_key_from_password
        salt = os.urandom(32)
        key1, _ = derive_key_from_password("password123", salt)
        key2, _ = derive_key_from_password("password123", salt)
        assert key1 == key2
    
    def test_derive_key_different_salt_different_key(self):
        """Different salts produce different keys."""
        from jarvis.classes.key_manager import derive_key_from_password
        key1, salt1 = derive_key_from_password("password123")
        key2, salt2 = derive_key_from_password("password123")
        assert salt1 != salt2
        assert key1 != key2
    
    def test_encrypt_with_password(self):
        """Encrypt data with password-derived key."""
        from jarvis.classes.key_manager import encrypt_with_password
        plaintext = b"Secret message"
        encrypted = encrypt_with_password(plaintext, "mypassword")
        assert len(encrypted) >= 32
        assert encrypted != plaintext
    
    def test_decrypt_with_password(self):
        """Decrypt data encrypted with password."""
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password
        plaintext = b"Secret message"
        encrypted = encrypt_with_password(plaintext, "mypassword")
        decrypted = decrypt_with_password(encrypted, "mypassword")
        assert decrypted == plaintext
    
    def test_decrypt_with_wrong_password_fails(self):
        """Wrong password fails to decrypt."""
        from jarvis.classes.key_manager import encrypt_with_password, decrypt_with_password
        from cryptography.fernet import InvalidToken
        plaintext = b"Secret message"
        encrypted = encrypt_with_password(plaintext, "correctpassword")
        with pytest.raises(InvalidToken):
            decrypt_with_password(encrypted, "wrongpassword")
    
    def test_decrypt_short_data_fails(self):
        """Too short data raises ValueError."""
        from jarvis.classes.key_manager import decrypt_with_password
        with pytest.raises(ValueError, match="too short"):
            decrypt_with_password(b"short", "password")


class TestRedactingFormatter:
    """Tests for RedactingFormatter log redaction."""
    
    def test_redacts_password(self):
        """Password values are redacted."""
        from jarvis.logger import RedactingFormatter
        fmt = RedactingFormatter('%(message)s')
        record = logging.LogRecord('test', logging.INFO, '', 0, 'password=secret123', None, None)
        result = fmt.format(record)
        assert 'secret123' not in result
        assert '[REDACTED]' in result
    
    def test_redacts_api_key(self):
        """API key values are redacted."""
        from jarvis.logger import RedactingFormatter
        fmt = RedactingFormatter('%(message)s')
        record = logging.LogRecord('test', logging.INFO, '', 0, 'api_key=abc123xyz', None, None)
        result = fmt.format(record)
        assert 'abc123xyz' not in result
        assert '[REDACTED]' in result
    
    def test_redacts_bearer_token(self):
        """Bearer tokens are redacted."""
        from jarvis.logger import RedactingFormatter
        fmt = RedactingFormatter('%(message)s')
        record = logging.LogRecord('test', logging.INFO, '', 0, 'Authorization: Bearer eyJhbGc.xxx.yyy', None, None)
        result = fmt.format(record)
        assert 'eyJhbGc' not in result
        assert '[REDACTED]' in result
    
    def test_redacts_email(self):
        """Email addresses are redacted."""
        from jarvis.logger import RedactingFormatter
        fmt = RedactingFormatter('%(message)s')
        record = logging.LogRecord('test', logging.INFO, '', 0, 'User email: test@example.com', None, None)
        result = fmt.format(record)
        assert 'test@example.com' not in result
        assert '[REDACTED]' in result
    
    def test_redacts_phone_number(self):
        """Phone numbers are redacted."""
        from jarvis.logger import RedactingFormatter
        fmt = RedactingFormatter('%(message)s')
        record = logging.LogRecord('test', logging.INFO, '', 0, 'Phone: 555-123-4567', None, None)
        result = fmt.format(record)
        assert '555-123-4567' not in result
        assert '[REDACTED]' in result
    
    def test_redacts_xai_api_key(self):
        """xAI API keys are redacted."""
        from jarvis.logger import RedactingFormatter
        fmt = RedactingFormatter('%(message)s')
        record = logging.LogRecord('test', logging.INFO, '', 0, 'Key: xai-abcdefghij1234567890abcd', None, None)
        result = fmt.format(record)
        assert 'xai-abcdefghij1234567890abcd' not in result
        assert '[REDACTED]' in result
    
    def test_preserves_normal_text(self):
        """Non-sensitive text is preserved."""
        from jarvis.logger import RedactingFormatter
        fmt = RedactingFormatter('%(message)s')
        message = 'User logged in successfully'
        record = logging.LogRecord('test', logging.INFO, '', 0, message, None, None)
        result = fmt.format(record)
        assert 'User logged in successfully' in result


class TestJWTAuthentication:
    """Tests for JWT authentication in auth blueprint."""
    
    @pytest.fixture
    def app_client(self):
        """Create test client with JWT enabled."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_login_without_credentials_fails(self, app_client):
        """Login without credentials returns 400."""
        response = app_client.post('/api/auth/login', json={})
        assert response.status_code in [400, 401]
    
    def test_login_with_wrong_credentials_fails(self, app_client):
        """Login with wrong credentials returns 401."""
        response = app_client.post('/api/auth/login', json={
            'username': 'wronguser',
            'password': 'wrongpassword'
        })
        assert response.status_code == 401
    
    def test_status_unauthenticated(self, app_client):
        """Status shows unauthenticated for new session."""
        response = app_client.get('/api/auth/status')
        assert response.status_code == 200
        data = response.get_json()
        assert data['authenticated'] == False


class TestTOTP2FA:
    """Tests for TOTP 2FA functionality."""
    
    def test_enable_2fa_requires_auth(self):
        """2FA enable requires authentication."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.post('/api/auth/2fa/enable')
            assert response.status_code == 401
    
    def test_verify_2fa_requires_auth(self):
        """2FA verify requires authentication."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.post('/api/auth/2fa/verify', json={'code': '123456'})
            assert response.status_code == 401
    
    def test_disable_2fa_requires_auth(self):
        """2FA disable requires authentication."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.post('/api/auth/2fa/disable', json={
                'password': 'test',
                'code': '123456'
            })
            assert response.status_code == 401


class TestSessionTimeout:
    """Tests for session timeout middleware."""
    
    def test_session_timeout_clears_session(self):
        """Expired session is cleared."""
        from app import app, SESSION_TIMEOUT_SECONDS
        app.config['TESTING'] = True
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
                sess['username'] = 'testuser'
                sess['last_activity'] = time.time() - SESSION_TIMEOUT_SECONDS - 100
            
            response = client.get('/api/chat/history')
            assert response.status_code in [401, 403]
    
    def test_active_session_continues(self):
        """Active session is not expired."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['authenticated'] = True
                sess['username'] = 'testuser'
                sess['last_activity'] = time.time()
            
            response = client.get('/api/auth/status')
            assert response.status_code == 200


class TestSecurityHeaders:
    """Tests for security headers added to responses."""
    
    def test_x_content_type_options(self):
        """X-Content-Type-Options header is set."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.get('/api/health')
            assert response.headers.get('X-Content-Type-Options') == 'nosniff'
    
    def test_x_frame_options(self):
        """X-Frame-Options header is set."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.get('/api/health')
            assert response.headers.get('X-Frame-Options') == 'DENY'
    
    def test_x_xss_protection(self):
        """X-XSS-Protection header is set."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.get('/api/health')
            assert response.headers.get('X-XSS-Protection') == '1; mode=block'
    
    def test_referrer_policy(self):
        """Referrer-Policy header is set."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.get('/api/health')
            assert 'strict-origin' in response.headers.get('Referrer-Policy', '')
    
    def test_cache_control(self):
        """Cache-Control header disables caching."""
        from app import app
        app.config['TESTING'] = True
        with app.test_client() as client:
            response = client.get('/api/health')
            cache_control = response.headers.get('Cache-Control', '')
            assert 'no-store' in cache_control


class TestRateLimiting:
    """Tests for user-based rate limiting."""
    
    def test_rate_limit_key_unauthenticated(self):
        """Unauthenticated requests use IP-based limiting."""
        from app import app, get_rate_limit_key
        app.config['TESTING'] = True
        with app.test_request_context():
            key = get_rate_limit_key()
            assert 'user:' not in str(key)
    
    def test_rate_limit_key_authenticated(self):
        """Authenticated requests use user-based limiting."""
        from app import app, get_rate_limit_key
        from flask import session
        app.config['TESTING'] = True
        with app.test_request_context():
            session['authenticated'] = True
            session['username'] = 'testuser'
            key = get_rate_limit_key()
            assert key == 'user:testuser'


class TestBackupCodes:
    """Tests for backup code generation and verification."""
    
    def test_backup_code_generation(self):
        """Backup codes are generated correctly."""
        from jarvis.blueprints.auth import _generate_backup_codes
        codes = _generate_backup_codes(10)
        assert len(codes) == 10
        for code in codes:
            assert len(code) == 8
            assert code.isupper()
    
    def test_backup_code_hashing(self):
        """Backup codes are hashed with bcrypt."""
        from jarvis.blueprints.auth import _generate_backup_codes, _hash_backup_codes
        import bcrypt
        codes = _generate_backup_codes(5)
        hashed = _hash_backup_codes(codes)
        assert len(hashed) == 5
        for original, hashed_code in zip(codes, hashed):
            assert bcrypt.checkpw(original.encode(), hashed_code)


class TestPydanticValidation:
    """Tests for Pydantic request validation models."""
    
    def test_login_request_valid(self):
        """Valid login request passes validation."""
        from jarvis.schemas.api import LoginRequest
        req = LoginRequest(username='testuser', password='password123')
        assert req.username == 'testuser'
    
    def test_login_request_short_username_fails(self):
        """Short username fails validation."""
        from jarvis.schemas.api import LoginRequest
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            LoginRequest(username='ab', password='password123')
    
    def test_login_request_short_password_fails(self):
        """Short password fails validation."""
        from jarvis.schemas.api import LoginRequest
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            LoginRequest(username='testuser', password='short')
    
    def test_totp_request_non_numeric_fails(self):
        """Non-numeric TOTP code fails validation."""
        from jarvis.schemas.api import TOTPRequest
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            TOTPRequest(code='abcdef')
    
    def test_totp_request_valid(self):
        """Valid TOTP code passes validation."""
        from jarvis.schemas.api import TOTPRequest
        req = TOTPRequest(code='123456')
        assert req.code == '123456'
    
    def test_chat_request_valid(self):
        """Valid chat request passes validation."""
        from jarvis.schemas.api import ChatRequest
        req = ChatRequest(message='Hello, AI!')
        assert req.message == 'Hello, AI!'
    
    def test_chat_request_empty_message_fails(self):
        """Empty message fails validation."""
        from jarvis.schemas.api import ChatRequest
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            ChatRequest(message='')
    
    def test_shell_command_dangerous_blocked(self):
        """Dangerous shell commands are blocked."""
        from jarvis.schemas.api import ShellCommandRequest
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            ShellCommandRequest(command='rm -rf /')
    
    def test_project_name_path_traversal_blocked(self):
        """Path traversal in project names is blocked."""
        from jarvis.schemas.api import ProjectCreateRequest
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            ProjectCreateRequest(name='../../../etc/passwd')
    
    def test_file_upload_safe_filename(self):
        """Unsafe characters in filenames are blocked."""
        from jarvis.schemas.api import FileUploadRequest
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            FileUploadRequest(project_id='test', filename='../secret.txt')
