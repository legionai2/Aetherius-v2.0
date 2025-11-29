"""Shared test fixtures and configuration for pytest."""

import pytest
import os
import tempfile
import shutil
import threading
from cryptography.fernet import Fernet
from unittest.mock import Mock, MagicMock


class ThreadSafeClient:
    """Thread-safe wrapper for Flask test client to handle concurrent requests.
    
    Preserves authenticated session by copying cookies and creating per-thread
    clients with proper Flask app/request contexts.
    """
    
    def __init__(self, app, base_client):
        self.app = app
        self.base_client = base_client
        # Deep copy cookies from authenticated client for thread sharing
        # Use dict copy to avoid reference issues
        self.shared_cookies = {}
        if hasattr(base_client, '_cookies') and base_client._cookies:
            for key, morsel in base_client._cookies.items():
                self.shared_cookies[key] = morsel
    
    def _make_concurrent_request(self, method, path, **kwargs):
        """Make a thread-safe request with copied session cookies."""
        # Create new client in this thread with proper contexts
        with self.app.app_context():
            with self.app.test_request_context():
                with self.app.test_client() as thread_client:
                    # Copy cookies to new client to preserve authentication
                    if self.shared_cookies:
                        for key, morsel in self.shared_cookies.items():
                            thread_client._cookies[key] = morsel
                    # Make the request
                    method_func = getattr(thread_client, method)
                    return method_func(path, **kwargs)
    
    def _is_worker_thread(self):
        """Check if we're running in a worker thread (not main thread)."""
        return threading.current_thread() != threading.main_thread()
    
    def get(self, path, **kwargs):
        """Thread-safe GET request."""
        # If in worker thread, always use thread-safe path
        if self._is_worker_thread():
            return self._make_concurrent_request('get', path, **kwargs)
        try:
            return self.base_client.get(path, **kwargs)
        except (LookupError, ValueError) as e:
            # Fallback for context errors
            if 'ContextVar' in str(e) or 'Context' in str(e):
                return self._make_concurrent_request('get', path, **kwargs)
            raise
    
    def post(self, path, **kwargs):
        """Thread-safe POST request."""
        if self._is_worker_thread():
            return self._make_concurrent_request('post', path, **kwargs)
        try:
            return self.base_client.post(path, **kwargs)
        except (LookupError, ValueError) as e:
            if 'ContextVar' in str(e) or 'Context' in str(e):
                return self._make_concurrent_request('post', path, **kwargs)
            raise
    
    def put(self, path, **kwargs):
        """Thread-safe PUT request."""
        if self._is_worker_thread():
            return self._make_concurrent_request('put', path, **kwargs)
        try:
            return self.base_client.put(path, **kwargs)
        except (LookupError, ValueError) as e:
            if 'ContextVar' in str(e) or 'Context' in str(e):
                return self._make_concurrent_request('put', path, **kwargs)
            raise
    
    def delete(self, path, **kwargs):
        """Thread-safe DELETE request."""
        if self._is_worker_thread():
            return self._make_concurrent_request('delete', path, **kwargs)
        try:
            return self.base_client.delete(path, **kwargs)
        except (LookupError, ValueError) as e:
            if 'ContextVar' in str(e) or 'Context' in str(e):
                return self._make_concurrent_request('delete', path, **kwargs)
            raise
    
    def session_transaction(self, *args, **kwargs):
        """Proxy session_transaction to base client."""
        return self.base_client.session_transaction(*args, **kwargs)


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    tmp = tempfile.mkdtemp()
    yield tmp
    shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture
def test_cipher():
    """Create a test Fernet cipher."""
    key = Fernet.generate_key()
    return Fernet(key)


@pytest.fixture
def mock_grok_response():
    """Mock Grok API response."""
    def _create_response(content="Test response", role="assistant"):
        return {
            "choices": [{
                "message": {
                    "role": role,
                    "content": content
                },
                "finish_reason": "stop"
            }],
            "usage": {"total_tokens": 50}
        }
    return _create_response


@pytest.fixture
def mock_requests(requests_mock):
    """Mock external API calls."""
    # Mock Grok API
    requests_mock.post(
        "https://api.x.ai/v1/chat/completions",
        json={
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "Mocked AI response"
                }
            }]
        }
    )
    
    # Mock weather API
    requests_mock.get(
        "https://api.open-meteo.com/v1/forecast",
        json={
            "current": {"temperature_2m": 20.0, "weather_code": 0},
            "daily": {"time": [], "temperature_2m_max": [], "temperature_2m_min": []}
        }
    )
    
    # Mock currency API
    requests_mock.get(
        "https://api.frankfurter.app/latest",
        json={"rates": {"USD": 1.0, "EUR": 0.85}}
    )
    
    return requests_mock


@pytest.fixture
def flask_client():
    """Create Flask test client."""
    os.environ['AETHERIUS_USERNAME'] = 'test_user'
    os.environ['AETHERIUS_PASSWORD'] = 'test_pass123'
    os.environ['XAI_API_KEY'] = 'test_key'
    
    import app
    app.app.config['TESTING'] = True
    app.app.config['WTF_CSRF_ENABLED'] = False
    
    with app.app.test_client() as client:
        yield client


@pytest.fixture(scope='function')
def authenticated_client(flask_client):
    """Create an authenticated thread-safe Flask test client.
    
    Uses session_transaction to manually preserve authentication state
    across the test suite.
    """
    import app
    
    # Login first using correct API endpoint
    response = flask_client.post('/api/login', json={
        'username': 'test_user',
        'password': 'test_pass123'
    })
    
    # Manually set session data using session_transaction for persistence
    with flask_client.session_transaction() as sess:
        sess['user_id'] = 'test_user'
        sess['authenticated'] = True
        sess.modified = True
    
    # Return thread-safe wrapper with cloned cookies
    yield ThreadSafeClient(app.app, flask_client)


@pytest.fixture(autouse=True)
def setup_test_env(monkeypatch):
    """Setup test environment variables."""
    monkeypatch.setenv('XAI_API_KEY', 'test_api_key_12345')
    monkeypatch.setenv('AETHERIUS_USERNAME', 'test_user')
    monkeypatch.setenv('AETHERIUS_PASSWORD', 'test_pass123')
    monkeypatch.setenv('OFFLINE_MODE', 'False')
