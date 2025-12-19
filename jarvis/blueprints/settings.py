"""
Settings Blueprint - User settings, keybindings, and guardrails routes.
"""

import bleach
from flask import Blueprint, jsonify, request, session

settings_bp = Blueprint("settings", __name__, url_prefix="/api/settings")

config_manager = None
keybinds_manager = None
guardrails_manager = None


def init_settings(config_mgr, keybinds_mgr=None, guardrails_mgr=None):
    """Initialize with config, keybinds, and guardrails managers."""
    global config_manager, keybinds_manager, guardrails_manager
    config_manager = config_mgr
    keybinds_manager = keybinds_mgr
    guardrails_manager = guardrails_mgr


def require_auth(f):
    """Decorator to require authentication."""
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("authenticated"):
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)

    return decorated


@settings_bp.route("", methods=["GET"])
@require_auth
def get_settings():
    """Get all user settings."""
    if not config_manager:
        return jsonify({"settings": {}, "success": True})
    settings = getattr(config_manager, "settings", {})
    return jsonify({"settings": settings, "success": True})


@settings_bp.route("", methods=["POST"])
@require_auth
def update_settings():
    """Update user settings."""
    data = request.get_json() or {}

    if config_manager:
        for key, value in data.items():
            key = bleach.clean(str(key))
            if isinstance(value, str):
                value = bleach.clean(value)
            if hasattr(config_manager, "settings"):
                config_manager.settings[key] = value

    return jsonify({"success": True})


@settings_bp.route("/guardrails/config", methods=["GET", "POST"])
@require_auth
def guardrails_config():
    """Get or update guardrails configuration."""
    global guardrails_manager
    if not guardrails_manager:
        from jarvis.classes.guardrails import GuardrailsManager

        guardrails_manager = GuardrailsManager()

    if request.method == "GET":
        return jsonify({"success": True, "config": guardrails_manager.config})

    data = request.get_json() or {}

    if "strict_mode" in data:
        if data["strict_mode"]:
            guardrails_manager.enable_strict_mode()
        else:
            guardrails_manager.disable_strict_mode()
    else:
        if "hate_speech" in data:
            severity = bleach.clean(str(data["hate_speech"].get("severity", "high")))
            enabled = data["hate_speech"].get("enabled", True)
            guardrails_manager.config["hate_speech"] = {
                "enabled": enabled and severity != "off",
                "severity": severity,
                "zero_tolerance": severity == "zero_tolerance",
            }

        if "pii_detection" in data:
            action = bleach.clean(str(data["pii_detection"].get("action", "redact")))
            guardrails_manager.config["pii_detection"] = {
                "enabled": action != "off",
                "action": action if action != "off" else "redact",
                "types": ["ssn", "email", "phone", "credit_card"],
            }

        if "code_injection" in data:
            guardrails_manager.config["code_injection"] = {
                "enabled": bool(data["code_injection"].get("enabled", True)),
                "log_attempts": True,
            }

        if "profanity" in data:
            guardrails_manager.config["profanity"] = {
                "enabled": bool(data["profanity"].get("enabled", False)),
                "action": "asterisk",
                "custom_words": [],
            }

        if "off_topic_threshold" in data:
            threshold = float(data["off_topic_threshold"])
            guardrails_manager.config["off_topic_threshold"] = max(0.0, min(1.0, threshold))

        if "hallucination_threshold" in data:
            threshold = float(data["hallucination_threshold"])
            guardrails_manager.config["hallucination_threshold"] = max(0.0, min(1.0, threshold))

        if "max_tokens" in data:
            max_tokens = int(data["max_tokens"])
            guardrails_manager.config["max_tokens"] = max(100, min(10000, max_tokens))

        if "rate_limit" in data:
            max_queries = int(data["rate_limit"].get("max_queries_per_hour", 50))
            guardrails_manager.config["rate_limit"] = {
                "enabled": True,
                "max_queries_per_hour": max(10, min(1000, max_queries)),
            }

    if config_manager:
        config_manager.set("guardrails", guardrails_manager.config)

    return jsonify({"success": True, "config": guardrails_manager.config})


@settings_bp.route("/guardrails/test", methods=["POST"])
@require_auth
def test_guardrails():
    """Test guardrails on sample text."""
    global guardrails_manager
    if not guardrails_manager:
        from jarvis.classes.guardrails import GuardrailsManager

        guardrails_manager = GuardrailsManager()

    data = request.get_json() or {}
    text = bleach.clean(str(data.get("text", "")))
    query = bleach.clean(str(data.get("query", "")))

    if not text:
        return jsonify({"error": "No text provided"}), 400

    result = guardrails_manager.check(text, query)

    return jsonify(
        {
            "success": True,
            "passed": result.passed,
            "blocked": result.blocked,
            "flagged": result.flagged,
            "modified_response": result.modified_response,
            "processing_time_ms": result.processing_time_ms,
        }
    )


@settings_bp.route("/guardrails/stats", methods=["GET"])
@require_auth
def guardrails_stats():
    """Get guardrails usage statistics."""
    if not guardrails_manager:
        return jsonify({"success": True, "stats": {"blocked": 0, "flagged": 0, "total_checks": 0}})

    return jsonify({"success": True, "stats": guardrails_manager.get_stats()})


orchestration_engine = None


def get_orchestration_engine():
    """Lazy load OrchestrationEngine singleton."""
    global orchestration_engine
    if orchestration_engine is None:
        from jarvis.classes.workflow import WORKFLOW_CONFIG, OrchestrationEngine

        orchestration_engine = OrchestrationEngine()
    return orchestration_engine


@settings_bp.route("/workflow/config", methods=["GET", "POST"])
@require_auth
def workflow_config():
    """Get or update workflow orchestration configuration."""
    from jarvis.classes.workflow import WORKFLOW_CONFIG

    if request.method == "GET":
        return jsonify({"success": True, "config": WORKFLOW_CONFIG})

    data = request.get_json() or {}

    if "enable_chaining" in data:
        WORKFLOW_CONFIG["enable_chaining"] = bool(data["enable_chaining"])
    if "max_chain_length" in data:
        WORKFLOW_CONFIG["max_chain_length"] = max(3, min(20, int(data["max_chain_length"])))
    if "escalation_timeout" in data:
        WORKFLOW_CONFIG["escalation_timeout"] = max(60, min(600, int(data["escalation_timeout"])))
    if "retry_backoff_factor" in data:
        WORKFLOW_CONFIG["retry_backoff_factor"] = max(1.0, min(5.0, float(data["retry_backoff_factor"])))
    if "max_retries_per_node" in data:
        WORKFLOW_CONFIG["max_retries_per_node"] = max(1, min(10, int(data["max_retries_per_node"])))

    if config_manager:
        config_manager.set("workflow", WORKFLOW_CONFIG)

    return jsonify({"success": True, "config": WORKFLOW_CONFIG})


@settings_bp.route("/workflow/chains", methods=["GET"])
@require_auth
def list_workflow_chains():
    """List available workflow chains."""
    engine = get_orchestration_engine()
    return jsonify({"success": True, "chains": engine.list_available_chains(), "active": list(engine.chains.keys())})


@settings_bp.route("/workflow/run", methods=["POST"])
@require_auth
def run_workflow():
    """Execute a workflow chain."""
    import asyncio

    engine = get_orchestration_engine()
    data = request.get_json() or {}

    chain_name = bleach.clean(str(data.get("chain", "")))
    input_data = data.get("input")

    if not chain_name:
        return jsonify({"error": "chain name required"}), 400
    if input_data is None:
        return jsonify({"error": "input data required"}), 400

    async def escalation_callback(node, error, chain, history):
        escalation_id = engine.add_to_escalation_queue(
            {"node": node, "error": error, "chain": chain, "history": history}
        )
        return {"approved": False, "escalation_id": escalation_id}

    try:
        result = asyncio.run(engine.run_chain(chain_name, input_data, escalation_callback))
        return jsonify({"success": result.get("success", False), "result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/workflow/status/<chain_name>", methods=["GET"])
@require_auth
def workflow_chain_status(chain_name):
    """Get status of a specific workflow chain."""
    engine = get_orchestration_engine()
    chain_name = bleach.clean(str(chain_name))
    status = engine.get_chain_status(chain_name)
    return jsonify({"success": True, "status": status})


@settings_bp.route("/workflow/escalations", methods=["GET"])
@require_auth
def get_escalations():
    """Get pending escalations for user approval."""
    engine = get_orchestration_engine()
    pending = engine.get_pending_escalations()
    return jsonify({"success": True, "escalations": pending, "count": len(pending)})


@settings_bp.route("/workflow/escalations/<escalation_id>/approve", methods=["POST"])
@require_auth
def approve_escalation(escalation_id):
    """User approves an escalation."""
    engine = get_orchestration_engine()
    escalation_id = bleach.clean(str(escalation_id))
    data = request.get_json() or {}

    user_input = data.get("input")
    result = engine.resolve_escalation(escalation_id, approved=True, user_input=user_input)

    if not result.get("success"):
        return jsonify(result), 404

    return jsonify({"success": True, "message": "Escalation approved"})


@settings_bp.route("/workflow/escalations/<escalation_id>/deny", methods=["POST"])
@require_auth
def deny_escalation(escalation_id):
    """User denies an escalation."""
    engine = get_orchestration_engine()
    escalation_id = bleach.clean(str(escalation_id))
    data = request.get_json() or {}

    reason = bleach.clean(str(data.get("reason", "User denied")))
    result = engine.resolve_escalation(escalation_id, approved=False, reason=reason)

    if not result.get("success"):
        return jsonify(result), 404

    return jsonify({"success": True, "message": "Escalation denied"})


ide_chain = None


def get_ide_chain():
    """Lazy load IDEChain singleton with integrations."""
    global ide_chain
    if ide_chain is None:
        from jarvis.ide.ide_chain import CodeGenChainFactory

        ide_chain = CodeGenChainFactory.create_chain(
            chain_type="full",
            storage=None,
            auth_manager=None,
            monetization=None,
            dev_mode=False,
        )
    return ide_chain


@settings_bp.route("/ide/generate", methods=["POST"])
@require_auth
def ide_generate():
    """Generate code from natural language prompt."""
    chain = get_ide_chain()
    data = request.get_json() or {}

    prompt = bleach.clean(str(data.get("prompt", "")))
    if not prompt:
        return jsonify({"error": "prompt required"}), 400

    context = data.get("context", {})
    include_tests = data.get("include_tests", True)
    include_docs = data.get("include_docs", True)
    full_project = data.get("full_project", False)

    try:
        if full_project:
            result = chain.generate_full_project(
                prompt,
                context=context,
                include_tests=include_tests,
                include_docs=include_docs,
            )
        else:
            result = chain.generate(prompt, context=context)

        return jsonify({
            "success": result.success,
            "code": result.code,
            "language": result.language,
            "files": result.files,
            "explanation": result.explanation,
            "confidence": result.confidence,
            "violations": result.violations,
            "risk_decision": result.risk_decision.value,
            "ooda_trace": result.ooda_trace,
            "project_id": result.project_id,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/ide/debug", methods=["POST"])
@require_auth
def ide_debug():
    """Debug code and get suggestions."""
    chain = get_ide_chain()
    data = request.get_json() or {}

    code = data.get("code", "")
    error = data.get("error")

    if not code:
        return jsonify({"error": "code required"}), 400

    try:
        result = chain.dyad.debug(code, error)
        return jsonify({
            "success": result.success,
            "debug_info": result.debug_info,
            "explanation": result.explanation,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/ide/explain", methods=["POST"])
@require_auth
def ide_explain():
    """Explain code structure and functionality."""
    chain = get_ide_chain()
    data = request.get_json() or {}

    code = data.get("code", "")
    if not code:
        return jsonify({"error": "code required"}), 400

    try:
        explanation = chain.dyad.explain(code)
        return jsonify({"success": True, "explanation": explanation})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/ide/refine", methods=["POST"])
@require_auth
def ide_refine():
    """Refine generated code based on feedback."""
    chain = get_ide_chain()
    data = request.get_json() or {}

    code = data.get("code", "")
    feedback = bleach.clean(str(data.get("feedback", "")))
    language = data.get("language", "python")
    violations = data.get("violations", [])

    if not code or not feedback:
        return jsonify({"error": "code and feedback required"}), 400

    try:
        from jarvis.ide.ide_chain import ChainStage, CodeGenResult, RiskDecision

        prev_result = CodeGenResult(
            success=True,
            code=code,
            language=language,
            violations=violations,
            stage=ChainStage.OUTPUT,
            risk_decision=RiskDecision.PROCEED,
        )
        result = chain.refine(prev_result, feedback)

        return jsonify({
            "success": result.success,
            "code": result.code,
            "language": result.language,
            "files": result.files,
            "explanation": result.explanation,
            "confidence": result.confidence,
            "violations": result.violations,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/ide/export", methods=["POST"])
@require_auth
def ide_export():
    """Export generated code as ZIP file."""
    from flask import Response

    chain = get_ide_chain()
    data = request.get_json() or {}

    code = data.get("code", "")
    files = data.get("files", {})
    name = bleach.clean(str(data.get("name", "project")))
    language = data.get("language", "python")

    try:
        from jarvis.ide.ide_chain import ChainStage, CodeGenResult, RiskDecision

        result = CodeGenResult(
            success=True,
            code=code,
            language=language,
            files=files,
            stage=ChainStage.OUTPUT,
            risk_decision=RiskDecision.PROCEED,
        )
        zip_bytes = chain.export_zip(result, name)

        return Response(
            zip_bytes,
            mimetype="application/zip",
            headers={"Content-Disposition": f"attachment; filename={name}.zip"},
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/ide/projects", methods=["GET"])
@require_auth
def ide_list_projects():
    """List saved IDE projects."""
    chain = get_ide_chain()

    if not chain.dyad.storage:
        return jsonify({"success": True, "projects": [], "message": "Storage not configured"})

    try:
        projects = chain.dyad.list_all_projects(limit=50)
        return jsonify({"success": True, "projects": projects})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/ide/projects/<int:project_id>", methods=["GET"])
@require_auth
def ide_get_project(project_id):
    """Get a specific IDE project."""
    chain = get_ide_chain()

    if not chain.dyad.storage:
        return jsonify({"error": "Storage not configured"}), 500

    try:
        project = chain.dyad.find_project(project_id)
        if not project:
            return jsonify({"error": "Project not found"}), 404
        return jsonify({"success": True, "project": project})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/ide/projects/<int:project_id>/export", methods=["GET"])
@require_auth
def ide_export_project(project_id):
    """Export a saved project as ZIP."""
    from flask import Response

    chain = get_ide_chain()

    if not chain.dyad.storage:
        return jsonify({"error": "Storage not configured"}), 500

    try:
        project = chain.dyad.find_project(project_id)
        if not project:
            return jsonify({"error": "Project not found"}), 404

        zip_bytes = chain.dyad.export_project_zip(project_id)
        if not zip_bytes:
            return jsonify({"error": "Export failed"}), 500

        name = project.get("name", "project").replace(" ", "_")
        return Response(
            zip_bytes,
            mimetype="application/zip",
            headers={"Content-Disposition": f"attachment; filename={name}.zip"},
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/ide/verify", methods=["POST"])
@require_auth
def ide_verify():
    """Verify code for hallucinations and issues."""
    chain = get_ide_chain()
    data = request.get_json() or {}

    code = data.get("code", "")
    if not code:
        return jsonify({"error": "code required"}), 400

    try:
        from jarvis.ide.ide_chain import ChainStage, CodeGenResult, RiskDecision

        result = CodeGenResult(
            success=True,
            code=code,
            stage=ChainStage.OUTPUT,
            risk_decision=RiskDecision.PROCEED,
        )
        verification = chain.verify_hallucinations(result)
        return jsonify({"success": True, "verification": verification})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/test-project/run", methods=["POST"])
@require_auth
def test_project_run():
    """Run the test project workflow with OODA integration."""
    import asyncio

    data = request.get_json() or {}
    project_path = data.get("project_path", ".")
    test_type = data.get("test_type", "unit")
    include_benchmark = data.get("include_benchmark", False)

    try:
        from jarvis.classes.workflow import OrchestrationEngine

        engine = OrchestrationEngine()
        input_data = {
            "project_path": project_path,
            "test_type": test_type,
            "include_benchmark": include_benchmark,
        }

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(engine.run_chain("test_project", input_data))
        finally:
            loop.close()

        return jsonify(
            {
                "success": result.get("success", False),
                "ooda_stage": result.get("output", {}).get("ooda_stage", "unknown"),
                "risks": result.get("output", {}).get("risks", []),
                "coverage_data": result.get("output", {}).get("coverage_data", {}),
                "coverage_gaps": result.get("output", {}).get("coverage_gaps", []),
                "suggestions": result.get("output", {}).get("suggestions", []),
                "test_results": result.get("output", {}).get("test_results", {}),
                "history": result.get("history", []),
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/test-project/history", methods=["GET"])
@require_auth
def test_project_history():
    """Get test run history."""
    project_path = request.args.get("project_path")
    limit = int(request.args.get("limit", 50))

    try:
        from jarvis.classes.storage import get_test_history

        history = get_test_history(project_path, limit)
        return jsonify({"success": True, "history": history})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.route("/test-project/quick-scan", methods=["POST"])
@require_auth
def test_project_quick_scan():
    """Quick risk scan without running full tests."""
    import glob
    import re

    data = request.get_json() or {}
    project_path = data.get("project_path", ".")

    risks = []
    code_files = []

    patterns = ["**/*.py", "**/*.js", "**/*.ts"]
    for pattern in patterns:
        code_files.extend(glob.glob(f"{project_path}/{pattern}", recursive=True))

    dangerous_patterns = [
        (r"\beval\s*\(", "eval() usage"),
        (r"\bexec\s*\(", "exec() usage"),
        (r"\bos\.system\s*\(", "os.system() usage"),
        (r"password\s*=\s*['\"]", "hardcoded password"),
        (r"api_key\s*=\s*['\"]", "hardcoded API key"),
    ]

    for filepath in code_files[:30]:
        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                for pattern, message in dangerous_patterns:
                    if re.search(pattern, content, re.IGNORECASE):
                        risks.append({"file": filepath, "risk": message})
        except Exception:
            pass

    return jsonify(
        {
            "success": True,
            "files_scanned": len(code_files),
            "risks": risks,
            "risk_count": len(risks),
        }
    )
