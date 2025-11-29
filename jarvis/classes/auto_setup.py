"""Aetherius Auto-Setup Module - Zero-trust dependency checker with OODA resolution."""
import subprocess, sys, os, hashlib
from typing import Tuple, Dict

REQUIRED_TOOLS = ["python", "pip", "git"]

class AutoSetup:
    def __init__(self, offline_mode: bool = False, auto_confirm: bool = False):
        self.offline_mode = offline_mode
        self.auto_confirm = auto_confirm
        self.results: Dict[str, bool] = {}
    
    def check_python_version(self, min_version: Tuple[int, int] = (3, 11)) -> Tuple[bool, str]:
        current = sys.version_info[:2]
        if current >= min_version:
            return True, f"Python {current[0]}.{current[1]} OK"
        return False, f"Python {min_version[0]}.{min_version[1]}+ required"
    
    def check_tool_installed(self, tool: str) -> Tuple[bool, str]:
        try:
            cmd = [tool, "--version"] if tool != "pip" else [sys.executable, "-m", "pip", "--version"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                return True, f"{tool}: {result.stdout.strip().split(chr(10))[0][:50]}"
            return False, f"{tool} not found"
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            return False, f"{tool} not available"
    
    def verify_hash(self, filepath: str, expected_hash: str) -> bool:
        if not os.path.exists(filepath):
            return False
        sha256 = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest() == expected_hash
    
    def prompt_user(self, action: str) -> bool:
        if self.auto_confirm: return True
        if self.offline_mode: return False
        try:
            return input(f"[AUTO-SETUP] {action} (y/N): ").strip().lower() == 'y'
        except (EOFError, KeyboardInterrupt):
            return False
    
    def add_to_path(self, directory: str) -> Tuple[bool, str]:
        if not os.path.isdir(directory):
            return False, f"Directory not found: {directory}"
        current_path = os.environ.get("PATH", "")
        if directory not in current_path:
            os.environ["PATH"] = f"{directory}{os.pathsep}{current_path}"
        return True, f"{directory} in PATH"
    
    def install_pip_package(self, package: str) -> Tuple[bool, str]:
        if self.offline_mode:
            return False, f"Offline mode: skipped {package}"
        if not self.prompt_user(f"Install {package} via pip?"):
            return False, f"User declined: {package}"
        try:
            result = subprocess.run([sys.executable, "-m", "pip", "install", package, "-q"],
                capture_output=True, text=True, timeout=120)
            return (True, f"Installed {package}") if result.returncode == 0 else (False, f"Failed")
        except subprocess.TimeoutExpired:
            return False, f"Timeout installing {package}"
    
    def run_checks(self) -> Dict[str, Tuple[bool, str]]:
        results = {"python_version": self.check_python_version()}
        for tool in REQUIRED_TOOLS:
            results[tool] = self.check_tool_installed(tool)
        self.results = {k: v[0] for k, v in results.items()}
        return results
    
    def get_tactical_status(self) -> str:
        checks = self.run_checks()
        passed = sum(1 for ok, _ in checks.values() if ok)
        total = len(checks)
        if passed == total: return "GREEN: All systems operational"
        if passed >= total // 2: return f"AMBER: {total - passed} need attention"
        return f"RED: Critical issues ({passed}/{total})"

def auto_setup_check(offline: bool = False) -> bool:
    return all(ok for ok, _ in AutoSetup(offline_mode=offline).run_checks().values())

def get_setup_report() -> str:
    setup = AutoSetup()
    checks = setup.run_checks()
    lines = ["=== Aetherius Auto-Setup Report ==="]
    for tool, (ok, msg) in checks.items():
        lines.append(f"  {'[OK]' if ok else '[!!]'} {msg}")
    lines.append(f"\nStatus: {setup.get_tactical_status()}")
    return "\n".join(lines)
