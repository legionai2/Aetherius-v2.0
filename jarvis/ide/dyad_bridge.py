"""
Dyad Bridge - Subprocess interface to Dyad AI IDE.
Provides Python compatibility layer for Dyad's natural language app building.

Note: Dyad is optional. If not installed, uses local stubs/mocks.
See: https://github.com/dyad-sh/dyad
"""

import io
import json
import os
import subprocess
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class DyadResult:
    """Result from Dyad code generation."""

    success: bool
    code: str = ""
    language: str = "python"
    files: dict[str, str] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    debug_info: dict[str, Any] = field(default_factory=dict)
    explanation: str = ""
    project_id: str | None = None


class DyadBridge:
    """
    Bridge to Dyad AI IDE for natural language code generation.
    Uses subprocess for Python compatibility.
    Falls back to local stubs if Dyad not installed.
    Integrates with auth, monetization, and storage systems.
    """

    DYAD_PATH = os.getenv("DYAD_PATH", "jarvis/ide/dyad")

    def __init__(
        self,
        dyad_path: str | None = None,
        storage=None,
        auth_manager=None,
        monetization=None,
    ):
        self.dyad_path = Path(dyad_path or self.DYAD_PATH)
        self.available = self._check_dyad_available()
        self.ollama_model = os.getenv("AETHERIUS_OLLAMA_MODEL", "codellama")
        self.storage = storage
        self.auth_manager = auth_manager
        self.monetization = monetization
        self._projects_table_created = False

    def _check_dyad_available(self) -> bool:
        """Check if Dyad is installed and accessible."""
        if not self.dyad_path.exists():
            return False
        try:
            result = subprocess.run(["node", "--version"], capture_output=True, timeout=5)
            return result.returncode == 0
        except Exception:
            return False

    def authenticate(self, token: str) -> tuple[bool, str]:
        """
        Authenticate user for code generation.

        Args:
            token: Session token from auth system

        Returns:
            Tuple of (success, message)
        """
        if not self.auth_manager:
            return True, "Auth not configured - allowing access"

        user = self.auth_manager.validate_session(token)
        if not user:
            return False, "Invalid session token"

        if not self.auth_manager.check_permission(user.username, "tools"):
            return False, "User lacks 'tools' permission for code generation"

        return True, f"Authenticated as {user.username}"

    def check_premium_limits(self, feature: str = "code_gen") -> tuple[bool, str]:
        """
        Check if user is within premium usage limits.

        Args:
            feature: Feature to check limits for

        Returns:
            Tuple of (allowed, message)
        """
        if not self.monetization:
            return True, "Monetization not configured - allowing access"

        allowed, message = self.monetization.track_api_call()
        if not allowed:
            return False, message

        tier_status = self.monetization.get_tier_status()
        if tier_status.get("tier") == "free" and tier_status.get("remaining", 0) < 5:
            return True, f"Warning: {tier_status['remaining']} API calls remaining today"

        return True, "Within usage limits"

    def generate(
        self,
        prompt: str,
        context: dict | None = None,
        token: str | None = None,
    ) -> DyadResult:
        """
        Generate code from natural language prompt.

        Args:
            prompt: Natural language description (e.g., "build login form")
            context: Optional context dict with project info
            token: Optional auth token for premium features

        Returns:
            DyadResult with generated code/files
        """
        if token:
            auth_ok, auth_msg = self.authenticate(token)
            if not auth_ok:
                return DyadResult(success=False, errors=[auth_msg])

        limit_ok, limit_msg = self.check_premium_limits("code_gen")
        if not limit_ok:
            return DyadResult(success=False, errors=[limit_msg])

        if not self.available:
            return self._local_generate(prompt, context)

        try:
            cmd_input = json.dumps({
                "prompt": prompt,
                "context": context or {},
                "model": self.ollama_model,
            })

            result = subprocess.run(
                ["node", str(self.dyad_path / "generate.js")],
                input=cmd_input,
                capture_output=True,
                text=True,
                timeout=120,
            )

            if result.returncode != 0:
                return DyadResult(success=False, errors=[result.stderr or "Dyad generation failed"])

            output = json.loads(result.stdout)
            return DyadResult(
                success=True,
                code=output.get("code", ""),
                language=output.get("language", "python"),
                files=output.get("files", {}),
                explanation=output.get("explanation", ""),
            )

        except subprocess.TimeoutExpired:
            return DyadResult(success=False, errors=["Dyad generation timed out"])
        except Exception as e:
            return DyadResult(success=False, errors=[str(e)])

    def _local_generate(self, prompt: str, context: dict | None = None) -> DyadResult:
        """
        Local stub for code generation when Dyad is not available.
        Uses simple template-based generation with enhanced patterns.
        """
        prompt_lower = prompt.lower()
        files = {}

        if "weather" in prompt_lower and "app" in prompt_lower:
            code, files = self._generate_weather_app()
            language = "python"
        elif "login" in prompt_lower or "auth" in prompt_lower:
            code = self._generate_login_stub()
            language = "python"
        elif "api" in prompt_lower or "endpoint" in prompt_lower:
            code = self._generate_api_stub()
            language = "python"
        elif "database" in prompt_lower or "model" in prompt_lower:
            code = self._generate_model_stub()
            language = "python"
        elif "test" in prompt_lower:
            code = self._generate_test_stub()
            language = "python"
        elif "flask" in prompt_lower or "web" in prompt_lower:
            code, files = self._generate_flask_app(prompt)
            language = "python"
        else:
            code = self._generate_generic_stub(prompt)
            language = "python"

        return DyadResult(
            success=True,
            code=code,
            language=language,
            files=files,
            explanation=f"Generated stub for: {prompt}",
            debug_info={"mode": "local_stub", "dyad_available": False},
        )

    def _generate_weather_app(self) -> tuple[str, dict[str, str]]:
        """Generate a complete weather app."""
        main_code = '''"""Weather App - Fetches weather data from Open-Meteo API."""
import requests
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

WEATHER_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Weather App</title>
    <style>
        body { font-family: Arial; max-width: 600px; margin: 50px auto; padding: 20px; }
        .weather-card { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white; padding: 30px; border-radius: 15px; text-align: center; }
        input, button { padding: 10px 20px; margin: 10px 5px; border-radius: 5px; border: none; }
        button { background: #667eea; color: white; cursor: pointer; }
        button:hover { background: #5a67d8; }
    </style>
</head>
<body>
    <h1>🌤️ Weather App</h1>
    <form method="POST">
        <input type="text" name="city" placeholder="Enter city name" required>
        <button type="submit">Get Weather</button>
    </form>
    {% if weather %}
    <div class="weather-card">
        <h2>{{ weather.city }}</h2>
        <p style="font-size: 48px;">{{ weather.temp }}°C</p>
        <p>{{ weather.description }}</p>
    </div>
    {% endif %}
</body>
</html>
"""

def get_coordinates(city: str) -> tuple[float, float] | None:
    """Get lat/lon for a city using Open-Meteo geocoding."""
    try:
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
        response = requests.get(url, timeout=10)
        data = response.json()
        if data.get("results"):
            return data["results"][0]["latitude"], data["results"][0]["longitude"]
    except Exception:
        pass
    return None

def get_weather(lat: float, lon: float) -> dict:
    """Get weather from Open-Meteo API."""
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    response = requests.get(url, timeout=10)
    data = response.json()
    current = data.get("current_weather", {})
    
    weather_codes = {0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast"}
    code = current.get("weathercode", 0)
    
    return {
        "temp": current.get("temperature", "N/A"),
        "description": weather_codes.get(code, "Unknown"),
    }

@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    if request.method == "POST":
        city = request.form.get("city", "")
        coords = get_coordinates(city)
        if coords:
            weather_data = get_weather(coords[0], coords[1])
            weather = {"city": city, **weather_data}
    return render_template_string(WEATHER_TEMPLATE, weather=weather)

@app.route("/api/weather/<city>")
def api_weather(city):
    coords = get_coordinates(city)
    if not coords:
        return jsonify({"error": "City not found"}), 404
    weather = get_weather(coords[0], coords[1])
    return jsonify({"city": city, **weather})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
'''

        test_code = '''"""Tests for Weather App."""
import pytest
from app import app, get_coordinates, get_weather

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_index_get(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Weather App" in response.data

def test_index_post(client):
    response = client.post("/", data={"city": "London"})
    assert response.status_code == 200

def test_api_weather(client):
    response = client.get("/api/weather/London")
    assert response.status_code in [200, 404]
'''

        requirements = "flask>=2.0.0\nrequests>=2.25.0\npytest>=7.0.0\n"

        files = {
            "app.py": main_code,
            "test_app.py": test_code,
            "requirements.txt": requirements,
        }

        return main_code, files

    def _generate_flask_app(self, prompt: str) -> tuple[str, dict[str, str]]:
        """Generate a basic Flask application."""
        main_code = f'''"""Flask Application - Generated from: {prompt[:50]}..."""
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Generated App</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }}
        .container {{ background: #f5f5f5; padding: 30px; border-radius: 10px; }}
        h1 {{ color: #333; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Generated Application</h1>
        <p>Built from: {prompt[:100]}</p>
        <p>Edit this template to customize your app!</p>
    </div>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/status")
def status():
    return jsonify({{"status": "ok", "version": "1.0.0"}})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
'''

        files = {
            "app.py": main_code,
            "requirements.txt": "flask>=2.0.0\n",
        }

        return main_code, files

    def _generate_login_stub(self) -> str:
        return '''"""Login form implementation."""
from flask import Blueprint, request, jsonify, session
from werkzeug.security import check_password_hash, generate_password_hash

auth_bp = Blueprint("auth", __name__)

users_db = {}

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    
    if not username or not password:
        return jsonify({"error": "Missing credentials"}), 400
    
    if username in users_db:
        return jsonify({"error": "User already exists"}), 409
    
    users_db[username] = generate_password_hash(password)
    return jsonify({"success": True, "message": "User registered"})

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    
    if not username or not password:
        return jsonify({"error": "Missing credentials"}), 400
    
    stored_hash = users_db.get(username)
    if not stored_hash or not check_password_hash(stored_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401
    
    session["user"] = username
    return jsonify({"success": True, "message": "Logged in"})

@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"success": True, "message": "Logged out"})
'''

    def _generate_api_stub(self) -> str:
        return '''"""API endpoint implementation."""
from flask import Blueprint, request, jsonify

api_bp = Blueprint("api", __name__)

items_db = []

@api_bp.route("/", methods=["GET"])
def index():
    return jsonify({"status": "ok", "version": "1.0"})

@api_bp.route("/items", methods=["GET"])
def list_items():
    return jsonify({"items": items_db, "count": len(items_db)})

@api_bp.route("/items", methods=["POST"])
def create_item():
    data = request.get_json()
    item = {"id": len(items_db) + 1, **data}
    items_db.append(item)
    return jsonify({"created": item}), 201

@api_bp.route("/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    item = next((i for i in items_db if i["id"] == item_id), None)
    if not item:
        return jsonify({"error": "Not found"}), 404
    return jsonify(item)

@api_bp.route("/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    global items_db
    items_db = [i for i in items_db if i["id"] != item_id]
    return jsonify({"deleted": item_id})
'''

    def _generate_model_stub(self) -> str:
        return '''"""Database model implementation."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, ClassVar

@dataclass
class BaseModel:
    id: Optional[int] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    _storage: ClassVar = {}
    _counter: ClassVar[int] = 0
    
    def save(self) -> int:
        """Save model to storage."""
        cls = self.__class__
        if self.id is None:
            cls._counter += 1
            self.id = cls._counter
        self.updated_at = datetime.now()
        cls._storage[self.id] = self
        return self.id
    
    @classmethod
    def find(cls, id: int):
        """Find model by ID."""
        return cls._storage.get(id)
    
    @classmethod
    def all(cls):
        """Get all models."""
        return list(cls._storage.values())
    
    @classmethod
    def delete(cls, id: int) -> bool:
        """Delete model by ID."""
        if id in cls._storage:
            del cls._storage[id]
            return True
        return False

@dataclass
class User(BaseModel):
    username: str = ""
    email: str = ""
    active: bool = True
'''

    def _generate_test_stub(self) -> str:
        return '''"""Test suite stub."""
import pytest

class TestFeature:
    def setup_method(self):
        self.data = {}
    
    def test_basic_functionality(self):
        assert True
    
    def test_edge_cases(self):
        assert 1 + 1 == 2
    
    def test_error_handling(self):
        with pytest.raises(ValueError):
            raise ValueError("Expected error")
    
    def test_data_operations(self):
        self.data["key"] = "value"
        assert self.data.get("key") == "value"
'''

    def _generate_generic_stub(self, prompt: str) -> str:
        return f'''"""Generated stub for: {prompt}"""

def main():
    """Main entry point."""
    print("Application started")
    print("Prompt: {prompt[:80]}")

if __name__ == "__main__":
    main()
'''

    def debug(self, code: str, error: str | None = None) -> DyadResult:
        """
        Debug generated code and suggest fixes.

        Args:
            code: Code to debug
            error: Optional error message

        Returns:
            DyadResult with debug info and suggestions
        """
        issues = []
        suggestions = []

        lines = code.split("\n")
        for i, line in enumerate(lines, 1):
            if "TODO" in line:
                issues.append(f"Line {i}: Contains TODO placeholder")
            if "pass" in line and not line.strip().startswith("#"):
                issues.append(f"Line {i}: Empty implementation (pass)")
            if "stub" in line.lower():
                issues.append(f"Line {i}: Contains stub reference")

        if not any(line.strip().startswith('"""') or line.strip().startswith("'''") for line in lines[:5]):
            suggestions.append("Add module docstring at top of file")

        if "def " in code and "def test_" not in code:
            suggestions.append("Consider adding unit tests")

        if "import os" in code and "os.getenv" not in code:
            suggestions.append("Consider using environment variables for configuration")

        return DyadResult(
            success=True,
            code=code,
            debug_info={"issues": issues, "suggestions": suggestions, "error": error},
            explanation=f"Found {len(issues)} issues and {len(suggestions)} suggestions",
        )

    def explain(self, code: str) -> str:
        """
        Generate explanation of code.

        Args:
            code: Code to explain

        Returns:
            Human-readable explanation
        """
        lines = code.split("\n")
        non_empty = [line for line in lines if line.strip() and not line.strip().startswith("#")]

        imports = [line for line in lines if line.strip().startswith(("import ", "from "))]
        functions = [line for line in lines if line.strip().startswith("def ")]
        classes = [line for line in lines if line.strip().startswith("class ")]

        explanation = f"""Code Analysis:
- Total lines: {len(lines)}
- Non-empty lines: {len(non_empty)}
- Imports: {len(imports)}
- Functions: {len(functions)}
- Classes: {len(classes)}

Structure:
"""

        for cls in classes:
            name = cls.split("class ")[1].split("(")[0].split(":")[0]
            explanation += f"- Class: {name}\n"

        for func in functions:
            name = func.split("def ")[1].split("(")[0]
            explanation += f"- Function: {name}\n"

        return explanation

    def _ensure_projects_table(self) -> None:
        """Create IDE projects table if it doesn't exist."""
        if self._projects_table_created or not self.storage:
            return

        try:
            with self.storage.pool.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS ide_projects (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        description TEXT,
                        prompt TEXT,
                        language TEXT DEFAULT 'python',
                        files_json TEXT,
                        created_by TEXT,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_ide_projects_name ON ide_projects(name)
                """)
            self._projects_table_created = True
        except Exception:
            pass

    def save_project(
        self,
        name: str,
        result: DyadResult,
        description: str = "",
        created_by: str = "anonymous",
    ) -> int | None:
        """
        Save generated project to database.

        Args:
            name: Project name
            result: DyadResult from generation
            description: Optional project description
            created_by: Username of creator

        Returns:
            Project ID or None if failed
        """
        if not self.storage:
            return None

        self._ensure_projects_table()

        try:
            files_data = result.files.copy()
            if result.code and "main" not in str(files_data):
                ext = {"python": ".py", "javascript": ".js", "typescript": ".ts"}.get(result.language, ".py")
                files_data[f"main{ext}"] = result.code

            files_json = json.dumps(files_data)

            cursor = self.storage.pool.execute(
                """INSERT INTO ide_projects (name, description, prompt, language, files_json, created_by)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (name, description, result.explanation, result.language, files_json, created_by),
            )
            project_id = cursor.lastrowid

            self.storage.add_conversation(
                prompt=f"[IDE] Generated project: {name}",
                response=f"Created {len(files_data)} files in {result.language}",
                metadata={"type": "ide_generation", "project_id": project_id},
            )

            return project_id
        except Exception:
            return None

    def find_project(self, project_id: int) -> dict[str, Any] | None:
        """
        Find project by ID.

        Args:
            project_id: Project ID

        Returns:
            Project dict or None if not found
        """
        if not self.storage:
            return None

        self._ensure_projects_table()

        try:
            cursor = self.storage.pool.execute(
                "SELECT id, name, description, prompt, language, files_json, created_by, created_at FROM ide_projects WHERE id = ?",
                (project_id,),
            )
            row = cursor.fetchone()
            if row:
                return {
                    "id": row[0],
                    "name": row[1],
                    "description": row[2],
                    "prompt": row[3],
                    "language": row[4],
                    "files": json.loads(row[5]) if row[5] else {},
                    "created_by": row[6],
                    "created_at": row[7],
                }
        except Exception:
            pass
        return None

    def find_projects_by_user(self, username: str, limit: int = 20) -> list[dict[str, Any]]:
        """
        Find projects created by a user.

        Args:
            username: Creator username
            limit: Maximum results

        Returns:
            List of project dicts
        """
        if not self.storage:
            return []

        self._ensure_projects_table()

        try:
            cursor = self.storage.pool.execute(
                "SELECT id, name, description, language, created_at FROM ide_projects WHERE created_by = ? ORDER BY created_at DESC LIMIT ?",
                (username, limit),
            )
            return [
                {
                    "id": row[0],
                    "name": row[1],
                    "description": row[2],
                    "language": row[3],
                    "created_at": row[4],
                }
                for row in cursor.fetchall()
            ]
        except Exception:
            return []

    def list_all_projects(self, limit: int = 50) -> list[dict[str, Any]]:
        """
        List all IDE projects.

        Args:
            limit: Maximum results

        Returns:
            List of project dicts
        """
        if not self.storage:
            return []

        self._ensure_projects_table()

        try:
            cursor = self.storage.pool.execute(
                "SELECT id, name, description, language, created_by, created_at FROM ide_projects ORDER BY created_at DESC LIMIT ?",
                (limit,),
            )
            return [
                {
                    "id": row[0],
                    "name": row[1],
                    "description": row[2],
                    "language": row[3],
                    "created_by": row[4],
                    "created_at": row[5],
                }
                for row in cursor.fetchall()
            ]
        except Exception:
            return []

    def export_project_zip(self, project_id: int) -> bytes | None:
        """
        Export project as ZIP file.

        Args:
            project_id: Project ID

        Returns:
            ZIP file bytes or None if failed
        """
        project = self.find_project(project_id)
        if not project:
            return None

        try:
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
                for filename, content in project.get("files", {}).items():
                    zf.writestr(filename, content)

                readme = f"""# {project['name']}

{project.get('description', '')}

Generated by Aetherius IDE on {project.get('created_at', 'unknown')}

## Files

{chr(10).join('- ' + f for f in project.get('files', {}).keys())}
"""
                zf.writestr("README.md", readme)

            return zip_buffer.getvalue()
        except Exception:
            return None

    def export_result_zip(self, result: DyadResult, name: str = "generated_project") -> bytes:
        """
        Export DyadResult as ZIP file without saving to database.

        Args:
            result: DyadResult from generation
            name: Project name for README

        Returns:
            ZIP file bytes
        """
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            files = result.files.copy()
            if result.code and not files:
                ext = {"python": ".py", "javascript": ".js", "typescript": ".ts"}.get(result.language, ".py")
                files[f"main{ext}"] = result.code

            for filename, content in files.items():
                zf.writestr(filename, content)

            readme = f"""# {name}

{result.explanation}

Generated by Aetherius IDE on {datetime.now().isoformat()}

## Files

{chr(10).join('- ' + f for f in files.keys())}
"""
            zf.writestr("README.md", readme)

        return zip_buffer.getvalue()
