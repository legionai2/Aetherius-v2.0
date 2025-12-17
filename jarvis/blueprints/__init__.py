"""
Aetherius Flask Blueprints - Modular route organization.
"""

from flask import Blueprint

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
chat_bp = Blueprint("chat", __name__, url_prefix="/api")
tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")
projects_bp = Blueprint("projects", __name__, url_prefix="/api/projects")
settings_bp = Blueprint("settings", __name__, url_prefix="/api/settings")
