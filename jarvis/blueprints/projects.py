"""
Projects Blueprint - Project management routes with multi-language IDE support.
"""

import bleach
from flask import Blueprint, jsonify, request, session

from jarvis.ide.dyad_bridge import CodingStyle, SupportedLanguage
from jarvis.ide.ide_chain import IDEChain

projects_bp = Blueprint("projects", __name__, url_prefix="/api/projects")

project_manager = None
ide_chain = None


def init_projects(manager, chain=None):
    """Initialize with project manager and IDE chain instances."""
    global project_manager, ide_chain
    project_manager = manager
    ide_chain = chain or IDEChain()


def require_auth(f):
    """Decorator to require authentication."""
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("authenticated"):
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)

    return decorated


@projects_bp.route("", methods=["GET"])
@require_auth
def get_projects():
    """Get all projects."""
    if not project_manager:
        return jsonify({"projects": [], "success": True})
    return jsonify({"projects": project_manager.list_projects(), "success": True})


@projects_bp.route("", methods=["POST"])
@require_auth
def create_project():
    """Create a new project."""
    data = request.get_json() or {}
    name = bleach.clean(data.get("name", ""))
    description = bleach.clean(data.get("description", ""))

    if not name:
        return jsonify({"error": "Name required"}), 400

    project = project_manager.create_project(name, description=description)
    return jsonify({"project": project, "success": True})


@projects_bp.route("/<project_id>", methods=["GET"])
@require_auth
def get_project(project_id):
    """Get project details."""
    project = project_manager.get_project(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
    return jsonify({"project": project, "success": True})


@projects_bp.route("/<project_id>", methods=["DELETE"])
@require_auth
def delete_project(project_id):
    """Delete a project."""
    result = project_manager.delete_project(project_id)
    return jsonify({"success": result})


@projects_bp.route("/languages", methods=["GET"])
def get_languages():
    """Get supported programming languages for code generation."""
    languages = [
        {"value": lang.value, "label": lang.value.title()}
        for lang in SupportedLanguage
    ]
    return jsonify({"languages": languages, "success": True})


@projects_bp.route("/styles", methods=["GET"])
def get_styles():
    """Get available coding styles for code generation."""
    styles = [
        {"value": style.value, "label": style.value.title()}
        for style in CodingStyle
    ]
    return jsonify({"styles": styles, "success": True})


@projects_bp.route("/generate", methods=["POST"])
@require_auth
def generate_code():
    """Generate code with specified language and style.
    
    Request body:
        prompt: Natural language code request (required)
        language: Target language - python/javascript/java/typescript (optional)
        style: Coding style - functional/imperative/mixed (optional)
        auto_save: Save to projects database (optional, default false)
        project_name: Name for saved project (optional)
    
    Returns:
        Generated code, files, language, style, and OODA trace
    """
    if not ide_chain:
        return jsonify({"error": "IDE chain not initialized"}), 500
    
    data = request.get_json() or {}
    prompt = bleach.clean(data.get("prompt", ""))
    
    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400
    
    language = data.get("language")
    style = data.get("style")
    auto_save = data.get("auto_save", False)
    project_name = bleach.clean(data.get("project_name", "")) or None
    
    result = ide_chain.generate(
        prompt=prompt,
        language=language,
        style=style,
        auto_save=auto_save,
        project_name=project_name,
    )
    
    return jsonify({
        "success": result.success,
        "code": result.code,
        "language": result.language,
        "coding_style": result.coding_style,
        "files": result.files,
        "explanation": result.explanation,
        "confidence": result.confidence,
        "violations": result.violations,
        "ooda_trace": result.ooda_trace,
        "project_id": result.project_id,
    })
