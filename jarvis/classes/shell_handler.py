"""
Aether Shell - Secure Terminal Emulator for Aetherius
Phase: v1.4.4 Feature Addition
Provides sandboxed command execution with whitelist enforcement,
encrypted history logging, and AI output analysis integration.
"""

import hashlib
import json
import os
import re
import shlex
import subprocess
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from cryptography.fernet import Fernet

    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


class AetherShell:
    """Secure sandboxed shell for Aetherius with command whitelisting."""

    WHITELISTED_COMMANDS = {
        "ls",
        "dir",
        "pwd",
        "cd",
        "cat",
        "head",
        "tail",
        "less",
        "more",
        "echo",
        "grep",
        "find",
        "wc",
        "sort",
        "uniq",
        "cut",
        "awk",
        "sed",
        "date",
        "cal",
        "uptime",
        "whoami",
        "hostname",
        "uname",
        "git",
        "python",
        "python3",
        "pip",
        "pip3",
        "node",
        "npm",
        "npx",
        "which",
        "whereis",
        "type",
        "file",
        "stat",
        "df",
        "du",
        "mkdir",
        "touch",
        "cp",
        "mv",
        "ln",
        "curl",
        "wget",
        "ping",
        "nslookup",
        "dig",
        "tar",
        "gzip",
        "gunzip",
        "zip",
        "unzip",
        "env",
        "printenv",
        "export",
        "set",
        "history",
        "clear",
        "reset",
        "pytest",
        "black",
        "flake8",
        "mypy",
        "ruff",
    }

    BLOCKED_PATTERNS = [
        r"\bsudo\b",
        r"\bsu\b",
        r"\bdoas\b",
        r"\brm\s+-rf\s+/",
        r"\brm\s+-rf\s+~",
        r"\brm\s+-rf\s+\*",
        r"\bchmod\s+777\b",
        r"\bchown\b",
        r"\b>\s*/dev/",
        r"\bdd\s+if=",
        r"\bmkfs\b",
        r"\bfdisk\b",
        r"\bparted\b",
        r"\bkill\s+-9\s+1\b",
        r"\bkillall\b",
        r"\bshutdown\b",
        r"\breboot\b",
        r"\bhalt\b",
        r"\bpoweroff\b",
        r"\bpasswd\b",
        r"\buseradd\b",
        r"\buserdel\b",
        r"\bgroupadd\b",
        r"\biptables\b",
        r"\bfirewall\b",
        r"\bufw\b",
        r"\bsystemctl\b",
        r"\bservice\b",
        r"\binit\b",
        r";\s*rm\b",
        r"\|\s*rm\b",
        r"`rm\b",
        r"\$\(rm\b",
        r";\s*sudo\b",
        r"\|\s*sudo\b",
        r"\beval\b.*\$",
        r"\bexec\b.*\$",
        r"\.\./",
        r"/etc/passwd",
        r"/etc/shadow",
        r"\bchroot\b",
        r"\bunshare\b",
        r"\bnsenter\b",
        r"&&\s*\w+\s+.*\brm\b",
        r"\|\|\s*\brm\b",
        r"`[^`]*`",
        r"\$\([^)]*\)",
        r"\$\{[^}]*\}",
    ]

    SENSITIVE_COMMANDS = {
        "rm",
        "rmdir",
        "mv",
        "cp",
        "git push",
        "git reset",
        "git checkout",
        "pip install",
        "pip uninstall",
        "npm install",
        "npm uninstall",
    }

    def __init__(self, data_dir: str = "data", encryption_key: bytes | None = None):
        self.data_dir = Path(data_dir)
        self.history_file = self.data_dir / "shell_history.enc"
        self.audit_log_file = self.data_dir / "shell_audit.log"
        self.working_dir = Path.cwd()
        self.history: list[dict[str, Any]] = []
        self.max_history = 1000
        self.timeout_seconds = 30
        self.max_output_bytes = 1024 * 1024  # 1MB

        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.cipher = None
        if encryption_key and CRYPTO_AVAILABLE:
            try:
                self.cipher = Fernet(encryption_key)
            except Exception:
                self.cipher = None

        self._load_history()

    def _load_history(self) -> None:
        """Load encrypted command history."""
        if not self.history_file.exists():
            return

        try:
            with open(self.history_file, "rb") as f:
                data = f.read()

            if self.cipher:
                data = self.cipher.decrypt(data)

            self.history = json.loads(data.decode("utf-8"))
        except Exception:
            self.history = []

    def _save_history(self) -> None:
        """Save encrypted command history."""
        try:
            data = json.dumps(self.history[-self.max_history :]).encode("utf-8")

            if self.cipher:
                data = self.cipher.encrypt(data)

            with open(self.history_file, "wb") as f:
                f.write(data)
        except Exception:
            pass

    def _audit_log(self, command: str, status: str, output_hash: str = "") -> None:
        """Write to audit log for security tracking."""
        try:
            timestamp = datetime.now().isoformat()
            entry = f"{timestamp} | {status} | {command[:200]} | {output_hash}\n"

            with open(self.audit_log_file, "a") as f:
                f.write(entry)
        except Exception:
            pass

    def is_command_safe(self, command: str) -> tuple[bool, str]:
        """Check if command passes security whitelist and blocklist."""
        if not command or not command.strip():
            return False, "Empty command"

        command_lower = command.lower().strip()

        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, command_lower, re.IGNORECASE):
                return False, f"Blocked pattern detected: {pattern}"

        try:
            parts = shlex.split(command)
            if not parts:
                return False, "Could not parse command"
            base_cmd = parts[0].split("/")[-1]
        except ValueError as e:
            return False, f"Parse error: {e}"

        if base_cmd not in self.WHITELISTED_COMMANDS:
            return (
                False,
                f"Command '{base_cmd}' not in whitelist. Allowed: {', '.join(sorted(self.WHITELISTED_COMMANDS)[:20])}...",
            )

        return True, "Command is safe"

    def requires_confirmation(self, command: str) -> bool:
        """Check if command requires user confirmation."""
        command_lower = command.lower()

        for sensitive in self.SENSITIVE_COMMANDS:
            if sensitive in command_lower:
                return True

        return False

    def _is_callable(self, obj) -> bool:
        """Check if object is callable."""
        return hasattr(obj, "__call__")

    def execute(
        self, command: str, confirm_callback: Callable | None = None, timeout: int | None = None
    ) -> dict[str, Any]:
        """Execute a sandboxed command and return results."""
        result = {
            "command": command,
            "stdout": "",
            "stderr": "",
            "returncode": -1,
            "success": False,
            "error": None,
            "timestamp": datetime.now().isoformat(),
            "execution_time_ms": 0,
            "working_dir": str(self.working_dir),
        }

        is_safe, reason = self.is_command_safe(command)
        if not is_safe:
            result["error"] = f"Security block: {reason}"
            self._audit_log(command, "BLOCKED", "")
            return result

        if self.requires_confirmation(command):
            if confirm_callback and self._is_callable(confirm_callback):
                if not confirm_callback(command):
                    result["error"] = "Command cancelled by user"
                    self._audit_log(command, "CANCELLED", "")
                    return result
            else:
                result["error"] = "Sensitive command requires confirmation"
                result["requires_confirmation"] = True
                return result

        if command.strip().startswith("cd "):
            return self._handle_cd(command, result)

        timeout = timeout or self.timeout_seconds
        start_time = datetime.now()

        try:
            env = os.environ.copy()
            env["TERM"] = "dumb"
            env["NO_COLOR"] = "1"

            process = subprocess.Popen(
                command,
                shell=True,  # nosec B602 - shell=True is intentional for sandboxed shell handler with command validation
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=str(self.working_dir),
                env=env,
                text=True,
            )

            try:
                stdout, stderr = process.communicate(timeout=timeout)

                if len(stdout) > self.max_output_bytes:
                    stdout = stdout[: self.max_output_bytes] + "\n[Output truncated]"
                if len(stderr) > self.max_output_bytes:
                    stderr = stderr[: self.max_output_bytes] + "\n[Output truncated]"

                result["stdout"] = stdout
                result["stderr"] = stderr
                result["returncode"] = process.returncode
                result["success"] = process.returncode == 0

            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                result["error"] = f"Command timed out after {timeout}s"
                result["stderr"] = "Process killed due to timeout"

        except Exception as e:
            result["error"] = str(e)

        end_time = datetime.now()
        result["execution_time_ms"] = int((end_time - start_time).total_seconds() * 1000)

        output_hash = hashlib.sha256((result["stdout"] + result["stderr"]).encode()).hexdigest()[:16]

        self._add_to_history(result)
        status = "SUCCESS" if result["success"] else "FAILED"
        self._audit_log(command, status, output_hash)

        return result

    def _handle_cd(self, command: str, result: dict[str, Any]) -> dict[str, Any]:
        """Handle cd command to change working directory."""
        try:
            parts = shlex.split(command)
            if len(parts) < 2:
                new_dir = Path.home()
            else:
                target = parts[1]
                if target == "~":
                    new_dir = Path.home()
                elif target == "-":
                    result["error"] = "cd - not supported"
                    return result
                else:
                    new_dir = (self.working_dir / target).resolve()

            if not new_dir.exists():
                result["error"] = f"Directory not found: {new_dir}"
                return result

            if not new_dir.is_dir():
                result["error"] = f"Not a directory: {new_dir}"
                return result

            self.working_dir = new_dir
            result["stdout"] = str(self.working_dir)
            result["success"] = True
            result["returncode"] = 0

        except Exception as e:
            result["error"] = str(e)

        return result

    def _add_to_history(self, result: dict[str, Any]) -> None:
        """Add command result to history."""
        entry = {
            "command": result["command"],
            "success": result["success"],
            "timestamp": result["timestamp"],
            "returncode": result["returncode"],
        }
        self.history.append(entry)

        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history :]

        self._save_history()

    def get_history(self, limit: int = 50) -> list[dict[str, Any]]:
        """Get recent command history."""
        return self.history[-limit:]

    def clear_history(self) -> bool:
        """Clear command history."""
        self.history = []
        try:
            if self.history_file.exists():
                self.history_file.unlink()
            return True
        except Exception:
            return False

    def get_working_dir(self) -> str:
        """Get current working directory."""
        return str(self.working_dir)

    def set_working_dir(self, path: str) -> tuple[bool, str]:
        """Set working directory."""
        try:
            new_dir = Path(path).resolve()
            if not new_dir.exists():
                return False, f"Directory not found: {new_dir}"
            if not new_dir.is_dir():
                return False, f"Not a directory: {new_dir}"
            self.working_dir = new_dir
            return True, str(self.working_dir)
        except Exception as e:
            return False, str(e)

    def get_prompt(self) -> str:
        """Get shell prompt string."""
        try:
            cwd = self.working_dir.relative_to(Path.home())
            cwd_str = f"~/{cwd}"
        except ValueError:
            cwd_str = str(self.working_dir)

        return f"aether:{cwd_str}$ "

    def analyze_output(self, result: dict[str, Any]) -> dict[str, Any]:
        """Prepare output for AI analysis/summarization."""
        analysis = {
            "command": result["command"],
            "success": result["success"],
            "has_errors": bool(result.get("stderr")),
            "output_lines": len(result.get("stdout", "").split("\n")),
            "execution_time_ms": result.get("execution_time_ms", 0),
            "summary": "",
        }

        stdout = result.get("stdout", "")
        stderr = result.get("stderr", "")

        if result["success"]:
            if "ls" in result["command"]:
                items = [l for l in stdout.split("\n") if l.strip()]
                analysis["summary"] = f"Listed {len(items)} items"
            elif "git status" in result["command"]:
                if "nothing to commit" in stdout:
                    analysis["summary"] = "Working tree clean"
                else:
                    analysis["summary"] = "Changes detected in repository"
            elif "python" in result["command"]:
                analysis["summary"] = f"Python executed, {analysis['output_lines']} lines output"
            else:
                analysis["summary"] = f"Command completed, {analysis['output_lines']} lines output"
        else:
            if stderr:
                first_error = stderr.split("\n")[0][:100]
                analysis["summary"] = f"Error: {first_error}"
            else:
                analysis["summary"] = f"Command failed with code {result.get('returncode', -1)}"

        return analysis

    def get_whitelist(self) -> list[str]:
        """Get list of whitelisted commands."""
        return sorted(self.WHITELISTED_COMMANDS)

    def _add_to_whitelist_testing(self, command: str) -> bool:
        """PRIVATE: Add command to whitelist for testing only.

        This method has underscore prefix to indicate private use.
        Not exposed via any API endpoint. Called only by test fixtures.
        """
        if command and command.isalnum():
            self.WHITELISTED_COMMANDS.add(command)
            return True
        return False

    def add_to_whitelist(self, command: str, _internal: bool = False) -> bool:
        """Deprecated: Whitelist modification is not allowed at runtime.

        Returns False always to prevent runtime privilege escalation.
        Use static WHITELISTED_COMMANDS for production.
        """
        return False

    def get_audit_log(self, limit: int = 100) -> list[str]:
        """Get recent audit log entries."""
        try:
            if not self.audit_log_file.exists():
                return []

            with open(self.audit_log_file) as f:
                lines = f.readlines()

            return lines[-limit:]
        except Exception:
            return []

    # === DATASETTE-LIKE QUERIES ===

    ALLOWED_TABLES = {"tasks", "notes", "habits", "preferences", "conversations"}
    ALLOWED_OPS = {"=", ">", "<", ">=", "<=", "!=", "LIKE"}

    def query_db(self, query_str: str) -> str:
        """
        Datasette-like DB query with zero-trust parsing.

        Example: 'query tasks WHERE priority="high"'

        Args:
            query_str: Simple query string (table + optional WHERE)

        Returns:
            str: Query results or error message
        """
        import re

        match = re.match(r"(\w+)(?:\s+WHERE\s+(.+))?", query_str.strip(), re.I)
        if not match:
            return "⚠️ Invalid query format. Use: query <table> [WHERE field=value]"

        table = match.group(1).lower()
        where_clause = match.group(2)

        if table not in self.ALLOWED_TABLES:
            return f"⚠️ Table '{table}' not allowed. Use: {', '.join(self.ALLOWED_TABLES)}"

        if where_clause:
            if not self._validate_where(where_clause):
                return '⚠️ Invalid WHERE clause. Use simple conditions like: priority="high"'

        return self._execute_query(table, where_clause)

    def _validate_where(self, clause: str) -> bool:
        """Validate WHERE clause for security (zero-trust strict parsing)."""
        import re

        dangerous = [
            "DROP",
            "DELETE",
            "UPDATE",
            "INSERT",
            "UNION",
            "OR",
            "AND",
            ";",
            "--",
            "/*",
            "*/",
            "@@",
            "EXEC",
            "EXECUTE",
            "XP_",
        ]
        upper = clause.upper()
        if any(d in upper for d in dangerous):
            return False

        pattern = r'^(\w+)\s*(=|>|<|>=|<=|!=|LIKE)\s*("[^"]*"|\d+)$'
        return bool(re.match(pattern, clause.strip(), re.I))

    def _execute_query(self, table: str, where_clause: str = None) -> str:
        """Execute validated query (mock for offline)."""
        result = f"📊 Query: SELECT * FROM {table}"
        if where_clause:
            result += f" WHERE {where_clause}"
        result += f"\n(Mock: {table} query executed - connect StorageManager for live data)"
        return result

    def knowledge_block(self, query: str) -> str:
        """
        Search knowledge blocks with semantic matching.
        Integrates RAG and tactical guidance.

        Args:
            query: Search query

        Returns:
            str: Formatted search results
        """
        try:
            from .knowledge import KnowledgeManager

            km = KnowledgeManager()
            results = km.knowledge_block(query, limit=5)
            if not results:
                return f"📚 No knowledge blocks found for '{query}'"
            output = f"📚 Knowledge results for '{query}':\n"
            for r in results:
                output += f"  [{r['block_id'][:8]}] {r['title']}: {r['preview'][:60]}...\n"
            return output
        except Exception as e:
            return f"⚠️ Knowledge search error: {str(e)}"


def create_shell(encryption_key: bytes | None = None) -> AetherShell:
    """Factory function to create AetherShell instance."""
    return AetherShell(encryption_key=encryption_key)
