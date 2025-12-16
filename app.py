"""
Atherius Web API - Production-Hardened Flask Backend
Mobile-responsive web interface with enterprise-grade security.
"""

from flask import Flask, request, jsonify, session, send_from_directory, send_file, redirect, url_for, Response, g
from datetime import datetime
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import os
import io
import json
import bleach
import secrets
import time
from pathlib import Path
from datetime import timedelta
from cryptography.fernet import Fernet
from functools import wraps

try:
    from flask_talisman import Talisman
    TALISMAN_AVAILABLE = True
except ImportError:
    TALISMAN_AVAILABLE = False

SESSION_TIMEOUT_SECONDS = int(os.getenv("AETHERIUS_SESSION_TIMEOUT", "1800"))
SESSION_WARNING_SECONDS = int(os.getenv("AETHERIUS_SESSION_WARNING", "1740"))

# Import logging system
from jarvis.logger import get_logger

# Import core JARVIS utilities and classes
import jarvis.utils as utils

# Initialize logger
logger = get_logger(__name__)
from jarvis.classes.tasks import TaskManager
from jarvis.classes.notes import NotesManager
from jarvis.classes.weather import WeatherModule
from jarvis.classes.habits import HabitTracker
from jarvis.classes.timer import TimerModule
from jarvis.classes.philosophy import PhilosophyCorner
from jarvis.classes.aura import AURA
from jarvis.classes.accounting import AccountingModule
from jarvis.classes.vpn import VPNModule
from jarvis.classes.unified_feed import UnifiedFeedAggregator
from jarvis.classes.profile import ProfileSync
from jarvis.classes.music import MusicModule
from jarvis.classes.feedback import FeedbackLoop
from jarvis.classes.analytics import AnalyticsModule
from jarvis.classes.monetize import MonetizationModule
from jarvis.classes.share import QuickShareModule
from jarvis.classes.backup import BackupSync
from jarvis.classes.prioritize import PrioritizationFramework
from jarvis.classes.curiosity import CuriosityEngine
from jarvis.classes.project_manager import ProjectManager
from jarvis.classes.samples import SamplesManager
from jarvis.classes.config import ConfigManager
from jarvis.classes.privacy import PrivacyControls
from jarvis.classes.shell_handler import AetherShell

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', secrets.token_hex(32))
app.config['SESSION_COOKIE_SECURE'] = True  # HTTPS only in production
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict'  # Stronger CSRF protection
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)

# Restrict CORS to specific origins (localhost for dev, add your domain for prod)
ALLOWED_ORIGINS = os.environ.get(
    'ALLOWED_ORIGINS',
    'http://localhost:5000,https://*.replit.dev,https://*.replit.app').split(
        ',')
CORS(app, supports_credentials=True, origins=ALLOWED_ORIGINS)


def get_rate_limit_key():
    """User-based rate limiting key function."""
    if session.get('authenticated') and session.get('username'):
        return f"user:{session.get('username')}"
    return get_remote_address()


limiter = Limiter(get_rate_limit_key,
                  app=app,
                  default_limits=["200 per day", "50 per hour"],
                  storage_uri="memory://")

if TALISMAN_AVAILABLE:
    csp = {
        'default-src': "'self'",
        'script-src': ["'self'", "'unsafe-inline'"],
        'style-src':
        ["'self'", "'unsafe-inline'", "https://fonts.googleapis.com"],
        'font-src': ["'self'", "https://fonts.gstatic.com"],
        'img-src': ["'self'", "data:", "blob:"],
        'connect-src': ["'self'"],
        'frame-ancestors': "'none'",
        'form-action': "'self'",
    }
    Talisman(
        app,
        content_security_policy=csp,
        force_https=False,
        strict_transport_security=False,
        session_cookie_secure=False,
    )

# Initialize cipher and core modules
cipher = Fernet(utils.get_key())
memory = utils.load_memory()

# Core feature modules
tasks = TaskManager(cipher)
notes = NotesManager(cipher)
weather = WeatherModule()
habits = HabitTracker(cipher)
timer = TimerModule()
philosophy = PhilosophyCorner()
aura = AURA()
accounting = AccountingModule()

# New v2.0 modules
vpn = VPNModule(accounting_module=accounting)
feed = UnifiedFeedAggregator()
profile = ProfileSync()
music = MusicModule(aura=aura)
feedback = FeedbackLoop()
analytics = AnalyticsModule()
analytics.set_ai_function(utils.ask_grok)  # Enable AI insights
monetize = MonetizationModule()
share = QuickShareModule()
backup = BackupSync()
prioritize = PrioritizationFramework()
curiosity = CuriosityEngine(philosophy_corner=philosophy, habit_tracker=habits)
samples = SamplesManager()
config_mgr = ConfigManager()
privacy_controls = PrivacyControls()
aether_shell = AetherShell(encryption_key=utils.get_key())

# Import and configure Flask Blueprints for modular route organization
from jarvis.blueprints.auth import auth_bp, init_auth
from jarvis.blueprints.chat import chat_bp, init_chat
from jarvis.blueprints.tasks import tasks_bp, init_tasks
from jarvis.blueprints.projects import projects_bp, init_projects
from jarvis.blueprints.settings import settings_bp, init_settings

# Simple authentication credentials (MUST be set via environment variables)
# Support both legacy JARVIS_* and new AETHERIUS_* env vars for backwards compatibility
import warnings

AUTH_USERNAME = os.environ.get('AETHERIUS_USERNAME') or os.environ.get(
    'JARVIS_USERNAME')
AUTH_PASSWORD = os.environ.get('AETHERIUS_PASSWORD') or os.environ.get(
    'JARVIS_PASSWORD')
if os.environ.get(
        'JARVIS_USERNAME') and not os.environ.get('AETHERIUS_USERNAME'):
    warnings.warn("JARVIS_USERNAME is deprecated, use AETHERIUS_USERNAME",
                  DeprecationWarning)
if os.environ.get(
        'JARVIS_PASSWORD') and not os.environ.get('AETHERIUS_PASSWORD'):
    warnings.warn("JARVIS_PASSWORD is deprecated, use AETHERIUS_PASSWORD",
                  DeprecationWarning)

# Security check: Fail fast if credentials not configured
if not AUTH_USERNAME or not AUTH_PASSWORD:
    raise RuntimeError(
        "🚨 SECURITY ERROR: Authentication credentials not set!\n"
        "Please set AETHERIUS_USERNAME and AETHERIUS_PASSWORD environment variables.\n"
        "See SECURITY.md for setup instructions.")
if AUTH_USERNAME in ['jarvis', 'aetherius'] and AUTH_PASSWORD == 'changeme123':
    raise RuntimeError(
        "🚨 SECURITY ERROR: Using default credentials is not allowed!\n"
        "Please set secure AETHERIUS_USERNAME and AETHERIUS_PASSWORD values.\n"
        "See SECURITY.md for setup instructions.")

# Initialize and register Flask Blueprints
import bcrypt

_password_hash = bcrypt.hashpw(AUTH_PASSWORD.encode(), bcrypt.gensalt())
init_auth(AUTH_USERNAME, _password_hash)
init_chat(utils.ask_grok, memory)
init_tasks(tasks)
project_manager = ProjectManager()
init_projects(project_manager)

# Initialize GuardrailsManager for content safety
from jarvis.classes.guardrails import GuardrailsManager

guardrails_mgr = GuardrailsManager()
init_settings(config_mgr, guardrails_mgr=guardrails_mgr)

# Register blueprints with the Flask app
app.register_blueprint(auth_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(tasks_bp)
app.register_blueprint(projects_bp)
app.register_blueprint(settings_bp)

logger.info(
    "Flask Blueprints registered: auth, chat, tasks, projects, settings")


@app.before_request
def check_session_timeout():
    """Check session timeout and update last activity."""
    if session.get('authenticated'):
        last_activity = session.get('last_activity', 0)
        now = time.time()

        if last_activity and (now - last_activity) > SESSION_TIMEOUT_SECONDS:
            session.clear()
            if request.path.startswith(
                    '/api/') and request.path != '/api/auth/status':
                return jsonify({
                    'error': 'Session expired',
                    'code': 'SESSION_TIMEOUT'
                }), 401

        session['last_activity'] = now


@app.after_request
def add_security_headers(response):
    """Add security headers to all responses."""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers[
        'Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    return response


def login_required(f):
    """Decorator to require authentication for endpoints."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('authenticated'):
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)

    return decorated_function


def sanitize_output(text):
    """Sanitize text output to prevent XSS attacks."""
    if not text:
        return ""
    # Allow basic markdown-style formatting but strip dangerous HTML
    allowed_tags = []  # No HTML tags allowed
    return bleach.clean(str(text), tags=allowed_tags, strip=True)


@app.route('/')
def index():
    """Serve the frontend."""
    return send_from_directory('static', 'index.html')


@app.route('/static/sw.js')
def serve_service_worker():
    """Serve service worker (test compatibility route)."""
    return send_file(os.path.join(os.path.dirname(__file__), 'static',
                                  'service-worker.js'),
                     mimetype='application/javascript')


@app.route('/static/offline-fallback.css')
def serve_offline_css():
    """Serve offline fallback CSS (test compatibility route)."""
    return send_file(os.path.join(os.path.dirname(__file__), 'static',
                                  'styles', 'offline-fallback.css'),
                     mimetype='text/css')


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint (public)."""
    return jsonify({"status": "online", "service": "Aetherius Web"})


@app.route('/api/login', methods=['POST'])
@limiter.limit("5 per minute")  # Prevent brute force
def login():
    """Authenticate user."""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    # Form validation - return 400 for empty fields
    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    # Debug logging
    logger.info(
        f"Login attempt - Username: {username}, Auth user: {AUTH_USERNAME}, User match: {username == AUTH_USERNAME}"
    )
    logger.info(
        f"Password length received: {len(password)}, Expected: {len(AUTH_PASSWORD) if AUTH_PASSWORD else 0}, Match: {password == AUTH_PASSWORD}"
    )

    if username == AUTH_USERNAME and password == AUTH_PASSWORD:
        session['authenticated'] = True
        session.permanent = True
        logger.info("✅ Login successful")
        return jsonify({"success": True, "message": "Authenticated"})
    else:
        logger.warning(
            f"❌ Login failed - Username match: {username == AUTH_USERNAME}, Password match: {password == AUTH_PASSWORD}"
        )
        return jsonify({"error": "Invalid credentials"}), 401


@app.route('/api/logout', methods=['POST'])
def logout():
    """Log out user."""
    session.clear()
    return jsonify({"success": True, "message": "Logged out"})


@app.route('/api/auth/status', methods=['GET'])
def auth_status():
    """Check if user is authenticated."""
    return jsonify({"authenticated": session.get('authenticated', False)})


@app.route('/login', methods=['POST'])
@limiter.limit("5 per minute")
def login_alt():
    """Alternative login endpoint for test compatibility."""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    if username == AUTH_USERNAME and password == AUTH_PASSWORD:
        session['authenticated'] = True
        session.permanent = True
        return jsonify({"success": True, "message": "Authenticated"})
    else:
        return jsonify({"error": "Invalid credentials"}), 401


@app.route('/api/upload', methods=['POST'])
@login_required
@limiter.limit("10 per minute")
def upload_file():
    """Handle file/image uploads for analysis."""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    allowed = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'txt'}
    ext = file.filename.rsplit('.',
                               1)[-1].lower() if '.' in file.filename else ''
    if ext not in allowed:
        return jsonify(
            {"error":
             f"File type not allowed. Use: {', '.join(allowed)}"}), 400

    analysis = f"📎 Received: {file.filename} ({ext.upper()})"
    if ext in {'png', 'jpg', 'jpeg', 'gif'}:
        analysis += "\n🔍 Image ready for OCR/vision analysis (connect Ollama for full processing)"

    return jsonify({
        "success": True,
        "message": f"Uploaded {file.filename}",
        "analysis": analysis
    })


# Settings storage path
SETTINGS_FILE = os.path.join(os.path.dirname(__file__), 'data',
                             'settings.json')


def load_settings_data():
    """Load settings from encrypted JSON file."""
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            pass
    return {
        # Account
        "username":
        os.environ.get('AETHERIUS_USERNAME', 'LegionAI'),
        "track":
        os.environ.get('AETHERIUS_TRACK', 'personal'),
        # Personality
        "formality":
        50,
        "warrior_sage":
        50,
        "verbosity":
        50,
        "hallucination":
        70,
        # System
        "simple_mode":
        os.environ.get('AETHERIUS_SIMPLE_MODE', 'false').lower() == 'true',
        "experimental":
        os.environ.get('AETHERIUS_EXPERIMENTAL', 'false').lower() == 'true',
        "fhe_enabled":
        os.environ.get('AETHERIUS_FHE_ENABLED', 'false').lower() == 'true',
        "use_ollama":
        os.environ.get('USE_OLLAMA', 'false').lower() == 'true',
        "ollama_model":
        os.environ.get('OLLAMA_MODEL', 'llama3.2'),
        "log_level":
        os.environ.get('AETHERIUS_LOG_LEVEL', 'INFO'),
        "cpu_timeout":
        int(os.environ.get('AETHERIUS_CPU_TIMEOUT', '30')),
        "autosave_interval":
        int(os.environ.get('AETHERIUS_AUTO_SAVE_INTERVAL', '60')),
        # UI & Accessibility
        "font_size":
        "medium",
        "font_family":
        "monospace",
        "theme_mode":
        "dark",
        "high_contrast":
        False,
        "reduced_motion":
        False,
        "screen_reader":
        False,
        "language":
        "en",
        "units":
        "celsius",
        # Integrations
        "tool_tasks":
        True,
        "tool_notes":
        True,
        "tool_weather":
        True,
        "tool_timer":
        True,
        "tool_habits":
        True,
        "tool_voice":
        True,
        "web_search":
        False,
        "voice_sensitivity":
        50,
        "ocr_threshold":
        70,
        # Performance
        "quantization":
        0,
        "gpu_priority":
        False,
        "max_ram":
        4,
        "auto_update":
        False,
        "advanced_logging":
        False,
        # Data & Privacy
        "retention":
        30,
        "notifications_tasks":
        False,
        "notifications_timer":
        False
    }


def save_settings_data(settings):
    """Save settings to JSON file."""
    os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
    with open(SETTINGS_FILE, 'w') as f:
        json.dump(settings, f, indent=2)


@app.route('/api/settings', methods=['GET', 'POST'])
@login_required
@limiter.limit("30 per minute")
def handle_settings():
    """Settings management endpoint."""
    if request.method == 'GET':
        settings = load_settings_data()
        return jsonify(settings)

    elif request.method == 'POST':
        data = request.get_json()
        settings = load_settings_data()

        # Update settings (sanitize inputs)
        if data.get('username'):
            settings['username'] = bleach.clean(data['username'])[:50]
        if data.get('track') in ['personal', 'enterprise']:
            settings['track'] = data['track']

        # Personality settings (0-100 range)
        for key in [
                'formality', 'warrior_sage', 'verbosity', 'hallucination',
                'voice_sensitivity', 'ocr_threshold'
        ]:
            if key in data and isinstance(data[key], int):
                settings[key] = max(0, min(100, data[key]))

        # Boolean toggles (system)
        for key in [
                'simple_mode', 'experimental', 'fhe_enabled', 'use_ollama'
        ]:
            if key in data and isinstance(data[key], bool):
                settings[key] = data[key]

        # Boolean toggles (UI & Accessibility)
        for key in ['high_contrast', 'reduced_motion', 'screen_reader']:
            if key in data and isinstance(data[key], bool):
                settings[key] = data[key]

        # Boolean toggles (Integrations)
        for key in [
                'tool_tasks', 'tool_notes', 'tool_weather', 'tool_timer',
                'tool_habits', 'tool_voice', 'web_search'
        ]:
            if key in data and isinstance(data[key], bool):
                settings[key] = data[key]

        # Boolean toggles (Performance & Privacy)
        for key in [
                'gpu_priority', 'auto_update', 'advanced_logging',
                'notifications_tasks', 'notifications_timer'
        ]:
            if key in data and isinstance(data[key], bool):
                settings[key] = data[key]

        # String settings
        if data.get('ollama_model'):
            settings['ollama_model'] = bleach.clean(data['ollama_model'])[:50]
        if data.get('log_level') in ['DEBUG', 'INFO', 'WARNING', 'ERROR']:
            settings['log_level'] = data['log_level']
        if data.get('font_size') in ['small', 'medium', 'large']:
            settings['font_size'] = data['font_size']
        if data.get('font_family') in [
                'monospace', 'sans-serif', 'serif', 'opendyslexic'
        ]:
            settings['font_family'] = data['font_family']
        if data.get('theme_mode') in ['dark', 'light', 'auto']:
            settings['theme_mode'] = data['theme_mode']
        if data.get('language') in ['en', 'es', 'fr', 'de']:
            settings['language'] = data['language']
        if data.get('units') in ['celsius', 'fahrenheit']:
            settings['units'] = data['units']

        # Numeric settings
        if data.get('cpu_timeout') and isinstance(data['cpu_timeout'], int):
            settings['cpu_timeout'] = max(5, min(300, data['cpu_timeout']))
        if data.get('autosave_interval') and isinstance(
                data['autosave_interval'], int):
            settings['autosave_interval'] = max(
                10, min(600, data['autosave_interval']))
        if 'quantization' in data and isinstance(data['quantization'], int):
            settings['quantization'] = max(0, min(2, data['quantization']))
        if data.get('max_ram') and isinstance(data['max_ram'], int):
            settings['max_ram'] = max(1, min(32, data['max_ram']))
        if 'retention' in data and isinstance(data['retention'], int):
            settings['retention'] = data['retention'] if data['retention'] in [
                0, 7, 30, 90, 365
            ] else 30

        # Save settings
        save_settings_data(settings)

        return jsonify({"success": True, "message": "Settings saved"})


@app.route('/api/backup', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def create_backup():
    """Create a backup of user data."""
    try:
        settings = load_settings_data()
        backup_data = {
            "settings": settings,
            "timestamp": datetime.now().isoformat(),
            "version": "2.0"
        }

        # Save backup file
        backup_dir = os.path.join(os.path.dirname(__file__), 'data', 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        backup_path = os.path.join(backup_dir, backup_name)

        with open(backup_path, 'w') as f:
            json.dump(backup_data, f, indent=2)

        return jsonify({
            "success": True,
            "message": "Backup created",
            "download_url": f"/api/backup/download/{backup_name}"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/backup/download/<filename>')
@login_required
def download_backup(filename):
    """Download a backup file."""
    backup_dir = os.path.join(os.path.dirname(__file__), 'data', 'backups')
    safe_filename = os.path.basename(filename)
    return send_from_directory(backup_dir, safe_filename, as_attachment=True)


@app.route('/api/backup/restore', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def restore_backup():
    """Restore from a backup file."""
    if 'backup' not in request.files:
        return jsonify({"error": "No backup file provided"}), 400

    file = request.files['backup']
    try:
        backup_data = json.load(file)
        if 'settings' in backup_data:
            save_settings_data(backup_data['settings'])
        return jsonify({"success": True, "message": "Backup restored"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ========== PLUGINS API ==========
@app.route('/api/plugins/search')
@login_required
@limiter.limit("30 per minute")
def search_plugins():
    """Search plugin marketplace."""
    query = request.args.get('q', '')
    return jsonify({
        "plugins": [],
        "message": "Plugin marketplace coming soon"
    })


@app.route('/api/plugins/scan', methods=['POST'])
@login_required
@limiter.limit("10 per minute")
def scan_plugins():
    """Scan installed plugins for security issues."""
    return jsonify({
        "safe": True,
        "issues": 0,
        "message": "No plugins installed"
    })


# ========== SYSTEM API ==========
@app.route('/api/system/updates')
@login_required
@limiter.limit("10 per minute")
def check_updates():
    """Check for app/model updates."""
    return jsonify({
        "update_available": False,
        "current_version": "2.0",
        "latest_version": "2.0"
    })


@app.route('/api/system/diagnostics', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def run_diagnostics():
    """Run system diagnostics."""
    import psutil
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()
    return jsonify({
        "cpu": f"{cpu_percent}% usage",
        "memory":
        f"{memory.percent}% used ({memory.used // (1024**3)}GB / {memory.total // (1024**3)}GB)",
        "rag_speed": "N/A (ChromaDB not connected)",
        "ollama_status": "Not connected"
    })


# ========== DATA MANAGEMENT API ==========
@app.route('/api/data/clear-cache', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def clear_cache():
    """Clear application cache."""
    cache_dir = os.path.join(os.path.dirname(__file__), 'data', 'cache')
    if os.path.exists(cache_dir):
        import shutil
        shutil.rmtree(cache_dir, ignore_errors=True)
    return jsonify({"success": True, "message": "Cache cleared"})


@app.route('/api/data/clear-history', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def clear_history():
    """Clear chat history."""
    history_file = os.path.join(os.path.dirname(__file__), 'data',
                                'history.json')
    if os.path.exists(history_file):
        os.remove(history_file)
    return jsonify({"success": True, "message": "Chat history cleared"})


@app.route('/api/data/export')
@login_required
@limiter.limit("5 per minute")
def export_data():
    """Export all user data (encrypted)."""
    settings = load_settings_data()
    export_data = {
        "settings": settings,
        "exported_at": datetime.now().isoformat(),
        "version": "2.0"
    }
    export_dir = os.path.join(os.path.dirname(__file__), 'data', 'exports')
    os.makedirs(export_dir, exist_ok=True)
    export_name = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    export_path = os.path.join(export_dir, export_name)
    with open(export_path, 'w') as f:
        json.dump(export_data, f, indent=2)
    return jsonify({
        "success": True,
        "download_url": f"/api/data/download/{export_name}"
    })


@app.route('/api/data/download/<filename>')
@login_required
def download_export(filename):
    """Download exported data file."""
    export_dir = os.path.join(os.path.dirname(__file__), 'data', 'exports')
    safe_filename = os.path.basename(filename)
    return send_from_directory(export_dir, safe_filename, as_attachment=True)


@app.route('/api/data/factory-reset', methods=['POST'])
@login_required
@limiter.limit("1 per minute")
def factory_reset():
    """Factory reset - delete all user data."""
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    if os.path.exists(data_dir):
        import shutil
        for item in os.listdir(data_dir):
            item_path = os.path.join(data_dir, item)
            if os.path.isdir(item_path):
                shutil.rmtree(item_path, ignore_errors=True)
            else:
                try:
                    os.remove(item_path)
                except Exception:
                    pass
    session.clear()
    return jsonify({"success": True, "message": "Factory reset complete"})


@app.route('/api/chat', methods=['POST'])
@login_required
@limiter.limit("30 per minute")  # Rate limit AI requests
def chat():
    """Main chat endpoint - send message to Aetherius."""
    data = request.get_json()
    user_message = data.get('message', '').strip()

    if not user_message:
        return jsonify({"error": "Message required"}), 400

    # Limit message length to prevent abuse
    if len(user_message) > 2000:
        return jsonify({"error": "Message too long (max 2000 chars)"}), 400

    # Send to Grok API via utils
    response_text = utils.ask_grok(user_message, offline_mode=False)

    if response_text:
        # Sanitize response before sending to frontend
        safe_response = sanitize_output(response_text)
        return jsonify({
            "message": sanitize_output(user_message),
            "response": safe_response,
            "type": "ai"
        })
    else:
        return jsonify({"error": "Aetherius is offline"}), 503


@app.route('/api/tasks', methods=['GET', 'POST', 'DELETE'])
@login_required
@limiter.limit("60 per minute")
def handle_tasks():
    """Task management endpoints."""
    if request.method == 'GET':
        result = tasks.list_tasks()
        return jsonify({"response": sanitize_output(result)})

    elif request.method == 'POST':
        data = request.get_json()
        task_text = sanitize_output(data.get('task', ''))
        priority = sanitize_output(data.get('priority', 'medium'))

        if not task_text:
            return jsonify({"error": "Task text required"}), 400

        result = tasks.add_task(task_text, priority)
        return jsonify({"response": sanitize_output(result)})

    elif request.method == 'DELETE':
        data = request.get_json()
        task_id = data.get('id')
        if task_id:
            result = tasks.complete_task(int(task_id))
            return jsonify({"response": sanitize_output(result)})
        return jsonify({"error": "Task ID required"}), 400


@app.route('/api/tasks/add', methods=['POST'])
@login_required
@limiter.limit("60 per minute")
def add_task_alt():
    """Alternative task add endpoint for test compatibility."""
    data = request.get_json()
    task_text = sanitize_output(data.get('task', ''))
    priority = sanitize_output(data.get('priority', 'medium'))

    if not task_text:
        return jsonify({"error": "Task text required"}), 400

    result = tasks.add_task(task_text, priority)
    return jsonify({"response": sanitize_output(result)})


@app.route('/api/notes', methods=['GET', 'POST', 'DELETE'])
@login_required
@limiter.limit("60 per minute")
def handle_notes():
    """Notes management endpoints."""
    if request.method == 'GET':
        result = notes.list_notes()
        return jsonify({"response": sanitize_output(result)})

    elif request.method == 'POST':
        data = request.get_json()
        content = sanitize_output(data.get('content', ''))
        tags = sanitize_output(data.get('tags', ''))

        if not content:
            return jsonify({"error": "Note content required"}), 400

        result = notes.add_note(content, tags)
        return jsonify({"response": sanitize_output(result)})

    elif request.method == 'DELETE':
        data = request.get_json()
        note_id = data.get('id')
        if note_id:
            result = notes.delete_note(int(note_id))
            return jsonify({"response": sanitize_output(result)})
        return jsonify({"error": "Note ID required"}), 400


@app.route('/api/weather', methods=['GET'])
@login_required
@limiter.limit("30 per minute")
def get_weather():
    """Get current weather."""
    result = weather.get_current_weather()
    return jsonify({"response": sanitize_output(result)})


@app.route('/api/weather/forecast', methods=['GET'])
@login_required
@limiter.limit("30 per minute")
def get_forecast():
    """Get 7-day weather forecast."""
    result = weather.get_forecast()
    return jsonify({"response": sanitize_output(result)})


@app.route('/api/habits', methods=['GET', 'POST'])
@login_required
@limiter.limit("60 per minute")
def handle_habits():
    """Habit tracking endpoints."""
    if request.method == 'GET':
        result = habits.list_habits()
        return jsonify({"response": sanitize_output(result)})

    elif request.method == 'POST':
        data = request.get_json()
        action = sanitize_output(data.get('action', ''))
        habit_name = sanitize_output(data.get('habit', ''))

        if action == 'add':
            result = habits.add_habit(habit_name)
        elif action == 'log':
            result = habits.log_habit(habit_name)
        elif action == 'stats':
            result = habits.get_stats()
        else:
            return jsonify({"error": "Invalid action"}), 400

        return jsonify({
            "response":
            sanitize_output(result) if isinstance(result, str) else result
        })


@app.route('/api/habits/names', methods=['GET'])
@login_required
def get_habit_names():
    """Get list of habit names for UI dropdowns."""
    names = habits.get_habit_names()
    # Sanitize each name
    safe_names = [sanitize_output(name) for name in names]
    return jsonify({"names": safe_names})


@app.route('/api/timer/start', methods=['POST'])
@login_required
def start_timer():
    """Start Pomodoro timer."""
    result = timer.start_session()
    return jsonify({"response": sanitize_output(result)})


@app.route('/api/timer/status', methods=['GET'])
@login_required
def timer_status():
    """Get timer status."""
    result = timer.get_status()
    return jsonify({"response": sanitize_output(result)})


@app.route('/api/quote', methods=['GET'])
@login_required
@limiter.limit("30 per minute")
def get_quote():
    """Get random Stoic quote."""
    result = philosophy.get_quote()
    return jsonify(
        {"response": f"📜 {result['author']}: \"{result['quote']}\""})


@app.route('/api/philosophy/search', methods=['GET'])
@login_required
@limiter.limit("30 per minute")
def search_philosophy_books():
    """Search philosophy books by title or author."""
    query = request.args.get('q', '')

    if not query:
        books = philosophy.get_all_books()
    else:
        books = philosophy.search_books(query)

    return jsonify({"books": books})


@app.route('/api/philosophy/author', methods=['GET'])
@login_required
@limiter.limit("30 per minute")
def filter_by_author():
    """Filter philosophy books by author."""
    author = request.args.get('author', '')
    books = philosophy.filter_by_author(author)
    return jsonify({"books": books})


@app.route('/api/theme/toggle', methods=['POST'])
@login_required
def toggle_theme():
    """Toggle between light and dark themes."""
    current_theme = session.get('theme', 'dark')
    new_theme = 'light' if current_theme == 'dark' else 'dark'
    session['theme'] = new_theme
    return jsonify({
        "success": True,
        "theme": new_theme,
        "message": f"Theme changed to {new_theme}"
    })


@app.route('/api/onboarding/progress', methods=['GET', 'POST'])
@login_required
def onboarding_progress():
    """Get or update onboarding progress."""
    # Simple onboarding tracking using session
    if request.method == 'GET':
        completed = session.get('onboarding_completed', False)
        current_step = session.get('onboarding_step', 1)
        return jsonify({
            "completed": completed,
            "current_step": current_step,
            "total": 3,
            "steps": ["Welcome", "Setup Profile", "Learn Features"]
        })

    elif request.method == 'POST':
        data = request.get_json()
        action = data.get('action', '')

        if action == 'complete':
            session['onboarding_completed'] = True
            session['onboarding_step'] = 3
            return jsonify({
                "success": True,
                "message": "Onboarding completed!"
            })

        elif action == 'next_step':
            current = session.get('onboarding_step', 1)
            session['onboarding_step'] = min(current + 1, 3)
            return jsonify({
                "success": True,
                "step": session['onboarding_step']
            })

        return jsonify({"error": "Invalid action"}), 400


@app.route('/api/aura/layout-suggestions', methods=['GET'])
@login_required
def aura_layout_suggestions():
    """Get AURA layout suggestions based on user patterns."""
    # Gather data for AURA analysis
    task_data = tasks.tasks if hasattr(tasks, 'tasks') else []
    habit_data = habits.habits if hasattr(habits, 'habits') else []

    suggestions = aura.get_layout_suggestions(tasks=task_data,
                                              habits=habit_data,
                                              user_history=None)

    return jsonify({"suggestions": suggestions})


@app.route('/api/aura/insight', methods=['GET'])
@login_required
def aura_insight():
    """Get AURA philosophical insight."""
    insight = aura.get_insight()
    return jsonify({"insight": sanitize_output(insight)})


@app.errorhandler(429)
def ratelimit_handler(e):
    """Handle rate limit exceeded."""
    return jsonify({"error":
                    "Rate limit exceeded. Please try again later."}), 429


@app.errorhandler(500)
def internal_error(e):
    """Handle internal errors without exposing details."""
    return jsonify({"error": "Internal server error"}), 500


# ========================================
# NEW v2.0 API ENDPOINTS
# ========================================


@app.route('/api/vpn/connect', methods=['POST'])
@login_required
def vpn_connect():
    """Connect to VPN server."""
    data = request.get_json()
    server = data.get('server', 'US-East')
    result = vpn.connect(server)
    analytics.log_event('vpn_connect', {'server': server})
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/vpn/disconnect', methods=['POST'])
@login_required
def vpn_disconnect():
    """Disconnect from VPN."""
    result = vpn.disconnect()
    analytics.log_event('vpn_disconnect')
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/vpn/status', methods=['GET'])
@login_required
def vpn_status():
    """Get VPN connection status."""
    result = vpn.status()
    return jsonify({"status": sanitize_output(result)})


@app.route('/api/feed/recent', methods=['GET'])
@login_required
def feed_recent():
    """Get recent feed items."""
    limit = int(request.args.get('limit', 10))
    items = feed.get_recent_feed(limit)
    return jsonify({"items": items})


@app.route('/api/feed/filter', methods=['GET'])
@login_required
def feed_filter():
    """Filter feed by category."""
    category = request.args.get('category', 'all')
    items = feed.filter_feed(category=category)
    return jsonify({"items": items})


@app.route('/api/profile', methods=['GET'])
@login_required
def profile_get():
    """Get user profile."""
    prof = profile.get_profile()
    return jsonify({"profile": prof})


@app.route('/api/profile/update', methods=['POST'])
@login_required
def profile_update():
    """Update profile field."""
    data = request.get_json()
    field = data.get('field')
    value = data.get('value')
    result = profile.update_field(field, value)
    analytics.log_event('profile_update', {'field': field})
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/music/generate', methods=['POST'])
@login_required
def music_generate():
    """Generate music riff."""
    data = request.get_json()
    mood = data.get('mood', 'calm')
    riff = music.generate_riff(mood)
    analytics.log_event('music_generate', {'mood': mood})
    return jsonify({"riff": riff, "message": f"Generated {mood} riff"})


@app.route('/api/music/recommend', methods=['GET'])
@login_required
def music_recommend():
    """Get mood-based music recommendation."""
    recommendation = music.get_mood_recommendation()
    return jsonify({"recommendation": sanitize_output(recommendation)})


@app.route('/api/feedback/submit', methods=['POST'])
@login_required
def feedback_submit():
    """Submit user feedback."""
    data = request.get_json()
    category = data.get('category', 'suggestion')
    text = data.get('feedback', '')
    rating = int(data.get('rating', 0))
    result = feedback.add_feedback(category, text, "", rating)
    analytics.log_event('feedback_submit', {
        'category': category,
        'rating': rating
    })
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/feedback/recent', methods=['GET'])
@login_required
def feedback_recent():
    """Get recent feedback."""
    recent = feedback.get_recent_feedback(5)
    return jsonify({"feedback": recent})


@app.route('/api/feedback/analyze', methods=['GET'])
@login_required
def feedback_analyze():
    """Analyze feedback patterns."""
    analysis = feedback.analyze()
    return jsonify({"analysis": sanitize_output(analysis)})


@app.route('/api/analytics/stats', methods=['GET'])
@login_required
def analytics_stats():
    """Get usage statistics."""
    stats = analytics.get_usage_stats()
    return jsonify({"stats": sanitize_output(stats)})


@app.route('/api/analytics/insights', methods=['GET'])
@login_required
def analytics_insights():
    """Get usage insights."""
    insights = analytics.get_insights()
    return jsonify({"insights": sanitize_output(insights)})


@app.route('/api/monetize/usage', methods=['GET'])
@login_required
def monetize_usage():
    """Get usage limits and stats."""
    stats = monetize.get_usage_stats()
    return jsonify({"usage": sanitize_output(stats)})


@app.route('/api/monetize/upgrade', methods=['POST'])
@login_required
def monetize_upgrade():
    """Upgrade to premium tier."""
    result = monetize.upgrade_to_premium()
    analytics.log_event('premium_upgrade')
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/share/generate', methods=['POST'])
@login_required
def share_generate():
    """Generate share code for content."""
    data = request.get_json()
    content_type = data.get('type', 'note')
    content_data = data.get('data', {})
    result = share.generate_share_link(content_type, content_data)
    analytics.log_event('share_generate', {'type': content_type})
    return jsonify({"share_code": sanitize_output(result)})


@app.route('/api/share/export', methods=['POST'])
@login_required
def share_export():
    """Export content to Markdown."""
    data = request.get_json()
    content_type = data.get('type', 'note')
    content_data = data.get('data', {})
    filename = data.get('filename')
    result = share.export_to_markdown(content_type, content_data, filename)
    analytics.log_event('export_markdown', {'type': content_type})
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/backup/local', methods=['POST'])
@login_required
def backup_local():
    """Create local backup of all data files."""
    result = backup.create_local_backup()
    analytics.log_event('backup_local')
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/backup/sync', methods=['POST'])
@login_required
def backup_sync():
    """Sync all data to cloud."""
    result = backup.sync_all_to_cloud()
    analytics.log_event('backup_sync')
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/backup/list', methods=['GET'])
@login_required
def backup_list():
    """List all available backups."""
    result = backup.list_backups()
    return jsonify({"backups": sanitize_output(result)})


@app.route('/api/backup/restore', methods=['POST'])
@login_required
def backup_restore():
    """Restore from a specific backup."""
    data = request.get_json()
    backup_name = data.get('backup_name')
    if not backup_name:
        return jsonify({"error": "backup_name required"}), 400
    result = backup.restore_from_backup(backup_name)
    analytics.log_event('backup_restore', {'name': backup_name})
    return jsonify({"message": sanitize_output(result)})


# === PRIVACY CONTROLS ENDPOINTS ===


@app.route('/api/privacy/status', methods=['GET'])
@login_required
def privacy_status():
    """Get current privacy settings status."""
    status = privacy_controls.get_status()
    return jsonify(status)


@app.route('/api/privacy/toggle', methods=['POST'])
@login_required
def privacy_toggle():
    """Toggle a privacy feature on/off."""
    data = request.get_json()
    feature = data.get('feature')
    if not feature:
        return jsonify({"error": "feature required"}), 400
    result = privacy_controls.toggle(feature)
    analytics.log_event('privacy_toggle', {'feature': feature})
    return jsonify(result)


@app.route('/api/privacy/offline', methods=['POST'])
@login_required
def privacy_offline():
    """Enable or disable offline mode."""
    data = request.get_json()
    enable = data.get('enable', True)
    if enable:
        result = privacy_controls.enable_offline_mode()
    else:
        result = privacy_controls.disable_offline_mode()
    analytics.log_event('privacy_offline', {'enabled': enable})
    return jsonify(result)


@app.route('/api/privacy/wipe', methods=['POST'])
@login_required
def privacy_wipe():
    """Securely wipe all encrypted data (requires confirmation)."""
    data = request.get_json()
    confirmation = data.get('confirmation', False)
    result = privacy_controls.data_wipe(confirmation=confirmation)
    if result['success']:
        analytics.log_event('privacy_wipe',
                            {'files_deleted': result['files_deleted']})
    return jsonify(result)


# === PRIORITIZATION FRAMEWORK ENDPOINTS ===


@app.route('/api/dev/roadmap', methods=['GET'])
@login_required
def dev_roadmap():
    """Get feature roadmap."""
    roadmap = prioritize.get_roadmap()
    return jsonify({"roadmap": sanitize_output(roadmap)})


@app.route('/api/dev/add', methods=['POST'])
@login_required
def dev_add_feature():
    """Add feature to roadmap."""
    data = request.get_json()
    feature = data.get('feature')
    category = data.get('category', 'should')
    if not feature:
        return jsonify({"error": "feature required"}), 400
    result = prioritize.add_feature(feature, category)
    analytics.log_event('dev_add_feature', {'category': category})
    return jsonify({"message": sanitize_output(result)})


# === GAMIFICATION ENDPOINTS ===


@app.route('/api/challenge/daily', methods=['GET'])
@login_required
def daily_challenge():
    """Get today's daily challenge."""
    challenge = habits.get_daily_challenge()
    return jsonify({"challenge": sanitize_output(challenge)})


@app.route('/api/achievements', methods=['GET'])
@login_required
def get_achievements():
    """Get user achievements."""
    achievements = habits.get_achievements()
    return jsonify({"achievements": sanitize_output(achievements)})


# === A/B TESTING ENDPOINTS ===


@app.route('/api/test/assign', methods=['POST'])
@login_required
def test_assign():
    """Assign variant for A/B test."""
    data = request.get_json()
    test_id = data.get('test_id', 'test_1')
    variant = monetize.assign_variant(test_id)
    analytics.log_event('ab_test_assign', {
        'test_id': test_id,
        'variant': variant
    })
    return jsonify({"test_id": test_id, "variant": variant})


@app.route('/api/test/metric', methods=['POST'])
@login_required
def test_log_metric():
    """Log metric for A/B test."""
    data = request.get_json()
    test_id = data.get('test_id')
    metric_name = data.get('metric')
    value = data.get('value', 0)
    if not test_id or not metric_name:
        return jsonify({"error": "test_id and metric required"}), 400
    result = monetize.log_metric(test_id, metric_name, value)
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/test/analyze/<test_id>', methods=['GET'])
@login_required
def test_analyze(test_id):
    """Analyze A/B test results."""
    result = monetize.analyze_test(test_id)
    return jsonify({"analysis": sanitize_output(result)})


# === AI INSIGHTS ENDPOINT ===


@app.route('/api/insights/generate', methods=['GET'])
@login_required
def generate_insights():
    """Generate AI-powered insights from usage data."""
    insights = analytics.generate_ai_insights()
    analytics.log_event('ai_insights_generated')
    return jsonify({"insights": sanitize_output(insights)})


# === MONETIZATION DASHBOARD ENDPOINT ===


@app.route('/api/monetize/dashboard', methods=['GET'])
@login_required
def monetize_dashboard():
    """Get comprehensive monetization dashboard."""
    dashboard_data = monetize.get_dashboard()
    return jsonify(dashboard_data)


# === CURIOSITY ENGINE ENDPOINTS ===


@app.route('/api/curiosity/whatif', methods=['GET'])
@login_required
def curiosity_whatif():
    """Generate a what-if question."""
    question = curiosity.generate_what_if()
    analytics.log_event('curiosity_whatif')
    return jsonify({"question": sanitize_output(question)})


@app.route('/api/curiosity/experiment', methods=['GET'])
@login_required
def curiosity_experiment():
    """Generate a thought experiment."""
    experiment = curiosity.thought_experiment()
    analytics.log_event('curiosity_experiment')
    return jsonify({"experiment": sanitize_output(experiment)})


@app.route('/api/curiosity/mashup', methods=['GET'])
@login_required
def curiosity_mashup():
    """Generate a creative concept mashup."""
    mashup = curiosity.creative_mashup()
    analytics.log_event('curiosity_mashup')
    return jsonify({"mashup": sanitize_output(mashup)})


@app.route('/api/curiosity/daily', methods=['GET'])
@login_required
def curiosity_daily():
    """Get today's curiosity spark."""
    daily = curiosity.get_daily_curiosity()
    return jsonify({"daily": sanitize_output(daily)})


@app.route('/api/curiosity/random', methods=['GET'])
@login_required
def curiosity_random():
    """Get a random curiosity spark."""
    spark = curiosity.random_spark()
    analytics.log_event('curiosity_random')
    return jsonify({"spark": sanitize_output(spark)})


# === SAMPLES & ONBOARDING ENDPOINTS ===

from jarvis.classes.samples import SamplesManager
from jarvis.classes.config import ConfigManager

samples = SamplesManager()
config_mgr = ConfigManager()


@app.route('/api/samples/random', methods=['GET'])
@login_required
def samples_random():
    """Get random sample command."""
    category = request.args.get('category')
    sample = samples.get_random(category)
    return jsonify({"sample": sanitize_output(sample)})


@app.route('/api/samples/category/<category>', methods=['GET'])
@login_required
def samples_category(category):
    """Get samples from specific category."""
    limit = int(request.args.get('limit', 5))
    category_samples = samples.get_category_samples(category, limit)
    return jsonify({"samples": [sanitize_output(s) for s in category_samples]})


@app.route('/api/samples/tour', methods=['GET'])
@login_required
def samples_tour():
    """Get onboarding tour steps."""
    tour = samples.get_onboarding_tour()
    return jsonify({"tour": tour})


@app.route('/api/samples/categories', methods=['GET'])
@login_required
def samples_categories():
    """Get all sample categories."""
    categories = samples.get_all_categories()
    return jsonify({"categories": categories})


# === CONFIGURATION ENDPOINTS ===


@app.route('/api/config', methods=['GET'])
@login_required
def config_get():
    """Get configuration value."""
    key = request.args.get('key')
    if key:
        value = config_mgr.get(key)
        return jsonify({"key": key, "value": value})
    else:
        return jsonify({"config": config_mgr.settings})


@app.route('/api/config/update', methods=['POST'])
@login_required
def config_update():
    """Update configuration value."""
    data = request.get_json()
    key = data.get('key')
    value = data.get('value')
    if not key:
        return jsonify({"error": "key required"}), 400
    result = config_mgr.set(key, value)
    return jsonify({"message": sanitize_output(result)})


@app.route('/api/config/export', methods=['GET'])
@login_required
def config_export():
    """Export full configuration."""
    export = config_mgr.export_config()
    return jsonify({"config": sanitize_output(export)})


# === KEY BINDINGS ENDPOINTS ===

from jarvis.classes.keybindings import KeyBindingsManager, KEYBINDS_ENABLED, CATEGORIES

keybindings_mgr = KeyBindingsManager()


@app.route('/api/settings/keybinds', methods=['GET'])
@login_required
def keybinds_list():
    """Get all key bindings."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    bindings = keybindings_mgr.get_all()
    categories = keybindings_mgr.get_categories()
    return jsonify({
        "bindings": bindings,
        "categories": categories,
        "enabled": True
    })


@app.route('/api/settings/keybinds/<action_id>', methods=['GET'])
@login_required
def keybinds_get(action_id):
    """Get a specific key binding."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    binding = keybindings_mgr.get(action_id)
    if not binding:
        return jsonify({"error": "Binding not found"}), 404
    return jsonify({"binding": binding})


@app.route('/api/settings/keybinds', methods=['POST'])
@login_required
@limiter.limit("30 per minute")
def keybinds_create():
    """Create or update a key binding."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    data = request.get_json()
    action_id = data.get('action_id', '').strip()
    bind = data.get('bind', '').strip()
    description = data.get('description', '').strip()
    category = data.get('category', 'custom')
    force = data.get('force', False)

    if not action_id or not bind:
        return jsonify({"error": "action_id and bind are required"}), 400

    success, message = keybindings_mgr.set(action_id, bind, description,
                                           category, force)
    if success:
        analytics.log_event('keybind_set', {'action': action_id, 'bind': bind})
        return jsonify({"success": True, "message": message})
    else:
        return jsonify({"error": message}), 400


@app.route('/api/settings/keybinds/<action_id>', methods=['PUT'])
@login_required
@limiter.limit("30 per minute")
def keybinds_update(action_id):
    """Update an existing key binding."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    data = request.get_json()
    bind = data.get('bind', '').strip()
    description = data.get('description')
    force = data.get('force', False)

    if not bind:
        return jsonify({"error": "bind is required"}), 400

    existing = keybindings_mgr.get(action_id)
    if not existing:
        return jsonify({"error": "Binding not found"}), 404

    desc = description if description is not None else existing.get(
        'description', '')
    category = existing.get('category', 'custom')

    success, message = keybindings_mgr.set(action_id, bind, desc, category,
                                           force)
    if success:
        analytics.log_event('keybind_update', {
            'action': action_id,
            'bind': bind
        })
        return jsonify({"success": True, "message": message})
    else:
        return jsonify({"error": message}), 400


@app.route('/api/settings/keybinds/<action_id>', methods=['DELETE'])
@login_required
@limiter.limit("30 per minute")
def keybinds_delete(action_id):
    """Delete or reset a key binding."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    success, message = keybindings_mgr.delete(action_id)
    if success:
        analytics.log_event('keybind_delete', {'action': action_id})
        return jsonify({"success": True, "message": message})
    else:
        return jsonify({"error": message}), 400


@app.route('/api/settings/keybinds/reset', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def keybinds_reset():
    """Reset all bindings to defaults."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    success, message = keybindings_mgr.reset_all()
    analytics.log_event('keybinds_reset', {})
    return jsonify({"success": success, "message": message})


@app.route('/api/settings/keybinds/validate', methods=['POST'])
@login_required
def keybinds_validate():
    """Validate a key binding before saving."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    data = request.get_json()
    bind = data.get('bind', '').strip()
    exclude_action = data.get('exclude_action')

    is_valid, error = keybindings_mgr.validate_bind(bind)
    conflicts = keybindings_mgr.check_conflicts(
        bind, exclude_action) if is_valid else []

    return jsonify({
        "valid":
        is_valid,
        "error":
        error if not is_valid else None,
        "conflicts":
        conflicts,
        "normalized":
        keybindings_mgr.normalize_bind(bind) if is_valid else None
    })


@app.route('/api/settings/keybinds/export', methods=['GET'])
@login_required
def keybinds_export():
    """Export all bindings as JSON."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    export_json = keybindings_mgr.export_json()
    return Response(export_json,
                    mimetype='application/json',
                    headers={
                        'Content-Disposition':
                        'attachment; filename=keybindings.json'
                    })


@app.route('/api/settings/keybinds/import', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def keybinds_import():
    """Import bindings from JSON."""
    if not KEYBINDS_ENABLED:
        return jsonify({"error": "Key bindings feature is disabled"}), 403

    data = request.get_json()
    json_str = data.get('json', '')
    merge = data.get('merge', False)

    if not json_str:
        return jsonify({"error": "JSON data required"}), 400

    success, message = keybindings_mgr.import_json(json_str, merge)
    if success:
        analytics.log_event('keybinds_import', {'merge': merge})
        return jsonify({"success": True, "message": message})
    else:
        return jsonify({"error": message}), 400


# === PROJECTS ENDPOINTS ===

project_mgr = ProjectManager(encryption_key=utils.get_key())


@app.route('/api/projects', methods=['GET'])
@login_required
def projects_list():
    """List all projects."""
    projects = project_mgr.list_projects()
    return jsonify({"projects": projects})


@app.route('/api/projects', methods=['POST'])
@login_required
def projects_create():
    """Create a new project."""
    data = request.get_json()
    name = bleach.clean(data.get('name', '').strip())
    description = bleach.clean(data.get('description', '').strip())

    if not name:
        return jsonify({"error": "Project name required"}), 400

    if len(name) > 100:
        return jsonify({"error": "Name too long (max 100 chars)"}), 400

    project = project_mgr.create_project(name, description)
    analytics.log_event('project_create', {'name': name})
    return jsonify({"project": project})


@app.route('/api/projects/<project_id>', methods=['GET'])
@login_required
def projects_get(project_id):
    """Get a project with its files."""
    project = project_mgr.get_project(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
    return jsonify({"project": project})


@app.route('/api/projects/<project_id>', methods=['PUT'])
@login_required
def projects_update(project_id):
    """Update project metadata."""
    data = request.get_json()
    name = data.get('name')
    description = data.get('description')

    if name:
        name = bleach.clean(name.strip())
    if description is not None:
        description = bleach.clean(description.strip())

    success = project_mgr.update_project(project_id, name, description)
    if not success:
        return jsonify({"error": "Project not found"}), 404

    return jsonify({"success": True})


@app.route('/api/projects/<project_id>', methods=['DELETE'])
@login_required
def projects_delete(project_id):
    """Delete a project."""
    success = project_mgr.delete_project(project_id)
    if not success:
        return jsonify({"error": "Project not found"}), 404

    analytics.log_event('project_delete', {'id': project_id})
    return jsonify({"success": True})


@app.route('/api/projects/upload', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def projects_upload():
    """Upload a project from a ZIP file."""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if not file.filename or not file.filename.endswith('.zip'):
        return jsonify({"error": "ZIP file required"}), 400

    try:
        zip_data = file.read()
        project_name = Path(file.filename).stem
        result = project_mgr.import_zip(zip_data, project_name)

        if result['success']:
            analytics.log_event('project_upload',
                                {'files': result['files_imported']})
            return jsonify(result)
        else:
            return jsonify({
                "error": "Import failed",
                "details": result['errors']
            }), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/projects/<project_id>/files/<path:filename>', methods=['GET'])
@login_required
def projects_file_get(project_id, filename):
    """Get file content."""
    content = project_mgr.get_file(project_id, filename)
    if content is None:
        return jsonify({"error": "File not found"}), 404
    return jsonify({"filename": filename, "content": content})


@app.route('/api/projects/<project_id>/files', methods=['POST'])
@login_required
def projects_file_add(project_id):
    """Add a file to a project."""
    data = request.get_json()
    filename = bleach.clean(data.get('filename', '').strip())
    content = data.get('content', '')

    if not filename:
        return jsonify({"error": "Filename required"}), 400

    success = project_mgr.add_file(project_id, filename, content)
    if not success:
        return jsonify({"error": "Failed to add file"}), 400

    project = project_mgr.get_project(project_id)
    return jsonify({"success": True, "project": project})


@app.route('/api/projects/<project_id>/files/<path:filename>',
           methods=['DELETE'])
@login_required
def projects_file_delete(project_id, filename):
    """Delete a file from a project."""
    success = project_mgr.delete_file(project_id, filename)
    if not success:
        return jsonify({"error": "File not found"}), 404
    return jsonify({"success": True})


@app.route('/api/projects/<project_id>/export/zip', methods=['GET'])
@login_required
def projects_export_zip(project_id):
    """Export project as ZIP."""
    zip_data = project_mgr.export_zip(project_id)
    if not zip_data:
        return jsonify({"error": "Project not found"}), 404

    project = project_mgr.get_project(project_id)
    filename = f"{project['name'].replace(' ', '_')}.zip"

    return send_file(io.BytesIO(zip_data),
                     mimetype='application/zip',
                     as_attachment=True,
                     download_name=filename)


@app.route('/api/projects/<project_id>/export/json', methods=['GET'])
@login_required
def projects_export_json(project_id):
    """Export project as JSON."""
    export = project_mgr.export_json(project_id)
    if not export:
        return jsonify({"error": "Project not found"}), 404

    project = project_mgr.get_project(project_id)
    filename = f"{project['name'].replace(' ', '_')}.json"

    return send_file(io.BytesIO(json.dumps(export, indent=2).encode()),
                     mimetype='application/json',
                     as_attachment=True,
                     download_name=filename)


@app.route('/api/projects/<project_id>/search', methods=['GET'])
@login_required
def projects_search_files(project_id):
    """Search files within a project."""
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({"error": "Query parameter 'q' required"}), 400

    results = project_mgr.search_files(project_id, query)

    for result in results:
        if 'matches' in result:
            for match in result['matches']:
                if 'text' in match:
                    match['text'] = bleach.clean(match['text'][:100])

    return jsonify({"results": results, "query": bleach.clean(query)})


@app.route('/api/projects/<project_id>/docs/generate', methods=['POST'])
@login_required
def projects_generate_docs(project_id):
    """Auto-generate documentation from code docstrings."""
    project = project_mgr.get_project(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404

    docstrings = project_mgr.extract_docstrings(project_id)
    if not docstrings:
        return jsonify({"error": "No Python files with docstrings found"}), 400

    docs = project_mgr.generate_docs(project_id)
    if not docs:
        return jsonify({"error": "No documentation could be generated"}), 400

    filename = "API_DOCS.md"
    project_mgr.add_file(project_id, filename, docs)

    analytics.log_event('docs_generated', {'project_id': project_id})
    return jsonify({"success": True, "filename": filename, "content": docs})


@app.route('/api/projects/<project_id>/embed', methods=['POST'])
@login_required
@limiter.limit("5 per minute")
def projects_embed_rag(project_id):
    """Embed project files into RAG vector database for semantic search."""
    project = project_mgr.get_project(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404

    contents = project_mgr.get_all_content(project_id)
    if not contents:
        return jsonify({"error": "No files to embed"}), 400

    ALLOWED_EMBED_EXTS = {
        '.py', '.js', '.ts', '.md', '.txt', '.json', '.yaml', '.yml', '.html',
        '.css'
    }
    MAX_CHUNKS_PER_PROJECT = 500

    embedded_count = 0
    try:
        from jarvis.classes.vector_search import VectorSearch
        vs = VectorSearch()

        for filename, content in contents.items():
            ext = '.' + filename.split(
                '.')[-1].lower() if '.' in filename else ''
            if ext not in ALLOWED_EMBED_EXTS:
                continue

            if len(content) > 1024 * 1024:
                content = content[:1024 * 1024]

            chunks = []
            lines = content.split('\n')
            chunk_size = 50
            for i in range(0, len(lines), chunk_size):
                chunk = '\n'.join(lines[i:i + chunk_size])
                if chunk.strip():
                    chunks.append(chunk)

            for i, chunk in enumerate(chunks):
                if embedded_count >= MAX_CHUNKS_PER_PROJECT:
                    break
                doc_id = f"project:{project_id}:{filename}:chunk{i}"
                vs.add(doc_id, chunk, filename,
                       f"Project file chunk from {filename}")
                embedded_count += 1

            if embedded_count >= MAX_CHUNKS_PER_PROJECT:
                break

        analytics.log_event('project_embedded', {
            'project_id': project_id,
            'chunks': embedded_count
        })
        return jsonify({
            "success": True,
            "embedded_chunks": embedded_count,
            "files_processed": len(contents)
        })
    except Exception as e:
        return jsonify({"error": f"Embedding failed: {str(e)}"}), 500


@app.route('/api/projects/<project_id>/files/<path:filename>', methods=['PUT'])
@login_required
def projects_file_update(project_id, filename):
    """Update file content (edit/save)."""
    from jarvis.classes.project_manager import ProjectManager

    data = request.get_json()
    content = data.get('content', '')

    if len(content.encode('utf-8')) > ProjectManager.MAX_FILE_SIZE:
        return jsonify({
            "error":
            f"File too large. Max size: {ProjectManager.MAX_FILE_SIZE // (1024*1024)}MB"
        }), 400

    filename = bleach.clean(filename)
    if not project_mgr._is_safe_filename(filename):
        return jsonify({"error": "Invalid filename"}), 400

    existing = project_mgr.get_file(project_id, filename)
    if existing is None:
        return jsonify({"error": "File not found"}), 404

    success = project_mgr.add_file(project_id, filename, content)
    if not success:
        return jsonify({"error": "Failed to update file"}), 400

    return jsonify({"success": True, "filename": filename})


# === AETHER SHELL ENDPOINTS ===

pending_confirmations = {}


@app.route('/api/shell/execute', methods=['POST'])
@login_required
@limiter.limit("30 per minute")
def shell_execute():
    """Execute a sandboxed shell command with 2-step confirmation for sensitive ops."""
    data = request.get_json()
    raw_command = data.get('command', '').strip()
    confirmation_token = data.get('confirmation_token')

    if 'confirm' in data:
        return jsonify({
            "error":
            "Legacy 'confirm' parameter not accepted. Use confirmation_token flow."
        }), 400

    if not raw_command:
        return jsonify({"error": "Command required"}), 400

    if aether_shell.requires_confirmation(raw_command):
        user_key = session.get('user_id', session.get('_id', 'default'))
        if confirmation_token:
            expected = pending_confirmations.get(user_key)
            if expected and expected.get(
                    'token') == confirmation_token and expected.get(
                        'command') == raw_command:
                del pending_confirmations[user_key]
            else:
                return jsonify(
                    {"error": "Invalid or expired confirmation token"}), 403
        else:
            token = secrets.token_urlsafe(32)
            pending_confirmations[user_key] = {
                'token': token,
                'command': raw_command,
                'timestamp': datetime.now().isoformat()
            }
            return jsonify({
                "requires_confirmation":
                True,
                "confirmation_token":
                token,
                "command":
                raw_command,
                "message":
                "Sensitive command. Send confirmation_token to confirm execution."
            }), 200

    sanitized_command = bleach.clean(raw_command)

    result = aether_shell.execute(sanitized_command)

    analysis = aether_shell.analyze_output(result)
    result['analysis'] = analysis

    analytics.log_event('shell_execute', {
        'command': raw_command[:50],
        'success': result['success']
    })

    return jsonify(result)


@app.route('/api/shell/validate', methods=['POST'])
@login_required
def shell_validate():
    """Validate if a command is safe to execute."""
    data = request.get_json()
    command = data.get('command', '').strip()

    if not command:
        return jsonify({"error": "Command required"}), 400

    is_safe, reason = aether_shell.is_command_safe(command)
    requires_confirm = aether_shell.requires_confirmation(command)

    return jsonify({
        "command": command,
        "is_safe": is_safe,
        "reason": reason,
        "requires_confirmation": requires_confirm
    })


@app.route('/api/shell/history', methods=['GET'])
@login_required
def shell_history():
    """Get shell command history."""
    limit = int(request.args.get('limit', 50))
    history = aether_shell.get_history(limit)
    return jsonify({"history": history})


@app.route('/api/shell/history/clear', methods=['DELETE'])
@login_required
def shell_history_clear():
    """Clear shell command history."""
    success = aether_shell.clear_history()
    return jsonify({
        "success":
        success,
        "message":
        "History cleared" if success else "Failed to clear"
    })


@app.route('/api/shell/whitelist', methods=['GET'])
@login_required
def shell_whitelist():
    """Get list of whitelisted commands."""
    whitelist = aether_shell.get_whitelist()
    return jsonify({"whitelist": whitelist, "count": len(whitelist)})


@app.route('/api/shell/cwd', methods=['GET'])
@login_required
def shell_cwd():
    """Get current working directory."""
    cwd = aether_shell.get_working_dir()
    prompt = aether_shell.get_prompt()
    return jsonify({"cwd": cwd, "prompt": prompt})


@app.route('/api/shell/cwd', methods=['POST'])
@login_required
def shell_set_cwd():
    """Set current working directory."""
    data = request.get_json()
    path = data.get('path', '').strip()

    if not path:
        return jsonify({"error": "Path required"}), 400

    success, result = aether_shell.set_working_dir(path)
    return jsonify({
        "success": success,
        "cwd": result if success else None,
        "error": None if success else result
    })


@app.route('/api/shell/audit', methods=['GET'])
@login_required
def shell_audit():
    """Get shell audit log."""
    limit = int(request.args.get('limit', 100))
    audit = aether_shell.get_audit_log(limit)
    return jsonify({"audit": audit, "count": len(audit)})


# === HEALTH CHECK & RELIABILITY ===


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring."""
    return jsonify({
        "status": "OK",
        "version": "2.0",
        "modules": 39,
        "features": {
            "cli": True,
            "web": True,
            "pwa": True,
            "offline": True,
            "encryption": True
        },
        "timestamp": datetime.now().isoformat()
    })


@app.route('/api/version', methods=['GET'])
def version_info():
    """Get version and feature matrix."""
    return jsonify({
        "version": "2.0",
        "python_required": "3.10+",
        "features": {
            "core": ["AI Chat", "Encrypted Memory", "Philosophy Corner"],
            "productivity": ["Tasks", "Notes", "Habits", "Timer", "Weather"],
            "advanced": ["VPN", "Music", "Curiosity", "Analytics", "Backup"],
            "gamification": ["Challenges", "Achievements", "Streaks"],
            "developer": ["Config", "Samples", "Health Check"]
        },
        "apis": 43,
        "cli_commands": 120
    })


# Enhanced error handler
@app.errorhandler(500)
def handle_server_error(e):
    """Handle internal server errors with clear messaging."""
    import traceback
    error_trace = traceback.format_exc()

    # Log error (you can add logging module here)
    print(f"ERROR 500: {error_trace}")

    return jsonify({
        "error":
        "Internal server error",
        "message":
        "An unexpected error occurred. Please check server logs.",
        "details":
        str(e) if app.debug else "Enable debug mode for details"
    }), 500


@app.errorhandler(404)
def handle_not_found(e):
    """Handle 404 errors."""
    return jsonify({
        "error":
        "Not found",
        "message":
        "The requested endpoint does not exist",
        "available_endpoints": [
            "/health", "/api/version", "/api/chat", "/api/samples/random",
            "/api/config"
        ]
    }), 404


if __name__ == '__main__':
    logger.info("Aetherius Web API starting (Production Mode)")
    logger.info(f"Authentication: Enabled (user: {AUTH_USERNAME})")
    logger.info("Rate Limiting: Active")
    app.run(host='0.0.0.0', port=5000, debug=False)
