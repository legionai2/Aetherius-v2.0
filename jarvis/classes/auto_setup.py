"""Aetherius Auto-Setup Module - Zero-trust dependency checker with OODA resolution."""

import hashlib
import os
import platform
import subprocess
import sys
from typing import Dict, Optional, Tuple

REQUIRED_TOOLS = ["python", "pip", "git"]
REQUIRED_PACKAGES = ["cryptography"]


def check_cryptography() -> tuple[bool, str]:
    """Check if cryptography package is installed (required for encrypted features)."""
    try:
        import cryptography

        return True, f"cryptography {cryptography.__version__}"
    except ImportError:
        return False, "cryptography not installed (required for disk cache encryption)"


PLATFORM_INSTALL_HINTS = {
    "darwin": {"python": "brew install python@3.11", "pip": "python3 -m ensurepip", "git": "xcode-select --install"},
    "linux": {
        "python": "sudo apt install python3.11",
        "pip": "sudo apt install python3-pip",
        "git": "sudo apt install git",
    },
    "win32": {"python": "winget install Python.Python.3.11", "pip": "py -m ensurepip", "git": "winget install Git.Git"},
}


def detect_os() -> dict[str, str]:
    """Detect OS platform with offline-first approach using sys.platform."""
    plat = sys.platform.lower()
    if plat == "darwin":
        os_name, pkg_mgr = "macOS", "brew"
    elif plat.startswith("linux"):
        os_name = "Linux"
        pkg_mgr = _detect_linux_package_manager()
    elif plat in ("win32", "cygwin", "msys"):
        os_name, pkg_mgr = "Windows", "winget"
    else:
        os_name, pkg_mgr = "Unknown", "manual"
    return {"platform": plat, "os_name": os_name, "package_manager": pkg_mgr, "arch": platform.machine()}


def _detect_linux_package_manager() -> str:
    """Detect Linux package manager (apt/yum/dnf/pacman)."""
    for mgr in ["apt", "dnf", "yum", "pacman", "zypper"]:
        try:
            if subprocess.run(["which", mgr], capture_output=True).returncode == 0:
                return mgr
        except (FileNotFoundError, OSError):
            continue
    return "manual"


class AutoSetup:
    def __init__(self, offline_mode: bool = False, auto_confirm: bool = False):
        self.offline_mode = offline_mode
        self.auto_confirm = auto_confirm
        self.results: dict[str, bool] = {}
        self.os_info = detect_os()
        self.platform = os.environ.get("AETHERIUS_PLATFORM", self.os_info["platform"])

    def check_python_version(self, min_version: tuple[int, int] = (3, 11)) -> tuple[bool, str]:
        current = sys.version_info[:2]
        if current >= min_version:
            return True, f"Python {current[0]}.{current[1]} OK"
        return False, f"Python {min_version[0]}.{min_version[1]}+ required"

    def check_tool_installed(self, tool: str) -> tuple[bool, str]:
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
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest() == expected_hash

    def prompt_user(self, action: str) -> bool:
        if self.auto_confirm:
            return True
        if self.offline_mode:
            return False
        try:
            return input(f"[AUTO-SETUP] {action} (y/N): ").strip().lower() == "y"
        except (EOFError, KeyboardInterrupt):
            return False

    def add_to_path(self, directory: str) -> tuple[bool, str]:
        if not os.path.isdir(directory):
            return False, f"Directory not found: {directory}"
        current_path = os.environ.get("PATH", "")
        if directory not in current_path:
            os.environ["PATH"] = f"{directory}{os.pathsep}{current_path}"
        return True, f"{directory} in PATH"

    def install_pip_package(self, package: str) -> tuple[bool, str]:
        if self.offline_mode:
            return False, f"Offline mode: skipped {package}"
        if not self.prompt_user(f"Install {package} via pip?"):
            return False, f"User declined: {package}"
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package, "-q"], capture_output=True, text=True, timeout=120
            )
            return (True, f"Installed {package}") if result.returncode == 0 else (False, "Failed")
        except subprocess.TimeoutExpired:
            return False, f"Timeout installing {package}"

    def check_required_packages(self) -> dict[str, tuple[bool, str]]:
        """Check all required Python packages."""
        results = {}
        results["cryptography"] = check_cryptography()
        return results

    def run_checks(self) -> dict[str, tuple[bool, str]]:
        results = {"python_version": self.check_python_version()}
        for tool in REQUIRED_TOOLS:
            results[tool] = self.check_tool_installed(tool)
        results.update(self.check_required_packages())
        self.results = {k: v[0] for k, v in results.items()}
        return results

    def ooda_resolve_package(self, package: str) -> tuple[bool, str]:
        """OODA-based resolution for Python packages."""
        if package == "cryptography":
            ok, msg = check_cryptography()
        else:
            return False, f"[OBSERVE] Unknown package: {package}"
        if ok:
            return True, f"[OBSERVE] {msg}"
        if self.offline_mode:
            return False, f"[ORIENT] Offline. Install manually: pip install {package}"
        if not self.prompt_user(f"Install {package} for encrypted features?"):
            return False, f"[ACT] Declined. Run: pip install {package}"
        return self.install_pip_package(package)

    def get_install_hint(self, tool: str) -> str:
        """Get platform-specific install hint for a missing tool or package."""
        if tool in REQUIRED_PACKAGES:
            return f"pip install {tool}"
        plat_key = "darwin" if self.platform == "darwin" else "linux" if "linux" in self.platform else "win32"
        hints = PLATFORM_INSTALL_HINTS.get(plat_key, {})
        return hints.get(tool, f"Install {tool} manually for your platform")

    def get_platform_warning(self) -> str | None:
        """Return platform-specific security warnings."""
        if "linux" in self.platform:
            return "NOTE: Some installs require sudo. Verify commands before confirming."
        if self.platform == "darwin":
            return "NOTE: Homebrew required for some tools. Install from brew.sh"
        return None

    def ooda_resolve(self, tool: str) -> tuple[bool, str]:
        """OODA-based resolution: Observe, Orient, Decide, Act."""
        ok, msg = self.check_tool_installed(tool)
        if ok:
            return True, f"[OBSERVE] {msg}"
        hint = self.get_install_hint(tool)
        if self.offline_mode:
            return False, f"[ORIENT] Offline. Manual install: {hint}"
        warning = self.get_platform_warning()
        if warning:
            print(f"[DECIDE] {warning}")
        if not self.prompt_user(f"Run: {hint}?"):
            return False, f"[ACT] Declined. Manual: {hint}"
        return False, f"[ACT] Manual install required: {hint}"

    def get_tactical_status(self) -> str:
        checks = self.run_checks()
        passed = sum(1 for ok, _ in checks.values() if ok)
        total = len(checks)
        if passed == total:
            return "GREEN: All systems operational"
        if passed >= total // 2:
            return f"AMBER: {total - passed} need attention"
        return f"RED: Critical issues ({passed}/{total})"


def auto_setup_check(offline: bool = False) -> bool:
    return all(ok for ok, _ in AutoSetup(offline_mode=offline).run_checks().values())


def get_setup_report() -> str:
    setup = AutoSetup()
    checks = setup.run_checks()
    os_info = setup.os_info
    lines = [
        "=== Aetherius Auto-Setup Report ===",
        f"Platform: {os_info['os_name']} ({os_info['arch']})",
        f"Package Manager: {os_info['package_manager']}",
        "",
    ]
    for tool, (ok, msg) in checks.items():
        hint = "" if ok else f" -> {setup.get_install_hint(tool)}"
        lines.append(f"  {'[OK]' if ok else '[!!]'} {msg}{hint}")
    warning = setup.get_platform_warning()
    if warning:
        lines.append(f"\n{warning}")
    lines.append(f"\nStatus: {setup.get_tactical_status()}")
    return "\n".join(lines)
