#!/usr/bin/env python3
"""
Aetherius Interactive Setup
Streamlined installation with yes/no prompts, OS detection, and alternatives.
"""

import os
import sys
import platform
import subprocess
import shutil
from pathlib import Path
from typing import Optional, Tuple


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    END = "\033[0m"


def print_banner():
    """Print Aetherius setup banner."""
    print(f"""
{Colors.CYAN}{Colors.BOLD}
    ╔═══════════════════════════════════════════════════╗
    ║       ⚡ AETHERIUS SETUP v2.3                     ║
    ║       Privacy-First AI Assistant                  ║
    ╚═══════════════════════════════════════════════════╝
{Colors.END}""")


def detect_os() -> Tuple[str, str]:
    """Detect operating system and architecture."""
    system = platform.system().lower()
    arch = platform.machine().lower()
    
    os_name = {
        "darwin": "macOS",
        "linux": "Linux",
        "windows": "Windows"
    }.get(system, system)
    
    print(f"{Colors.GREEN}✓{Colors.END} Detected: {os_name} ({arch})")
    return system, arch


def prompt_yes_no(question: str, default: bool = True) -> bool:
    """
    Prompt user with yes/no question.
    
    Args:
        question: Question to ask
        default: Default answer if user presses Enter
        
    Returns:
        True for yes, False for no
    """
    default_str = "[Y/n]" if default else "[y/N]"
    while True:
        response = input(f"{Colors.CYAN}?{Colors.END} {question} {default_str}: ").strip().lower()
        if response == "":
            return default
        if response in ("y", "yes"):
            return True
        if response in ("n", "no"):
            return False
        print(f"{Colors.YELLOW}Please enter 'y' or 'n'{Colors.END}")


def check_command(cmd: str) -> bool:
    """Check if a command is available."""
    return shutil.which(cmd) is not None


def run_command(cmd: str, description: str, check: bool = True) -> bool:
    """Run a shell command with description."""
    print(f"{Colors.CYAN}→{Colors.END} {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"{Colors.GREEN}✓{Colors.END} {description} - Done")
            return True
        else:
            if check:
                print(f"{Colors.RED}✗{Colors.END} {description} - Failed")
                print(f"  Error: {result.stderr[:200]}")
            return False
    except Exception as e:
        print(f"{Colors.RED}✗{Colors.END} {description} - Error: {e}")
        return False


def setup_git() -> bool:
    """Setup Git repository."""
    if check_command("git"):
        if not Path(".git").exists():
            if prompt_yes_no("Initialize Git repository?"):
                return run_command("git init", "Git init")
        else:
            print(f"{Colors.GREEN}✓{Colors.END} Git repository already initialized")
        return True
    else:
        print(f"{Colors.YELLOW}⚠{Colors.END} Git not found")
        print(f"  {Colors.CYAN}Alternative:{Colors.END} Download as ZIP or use local copy")
        print("  - Download: https://github.com/aetherius/aetherius/archive/main.zip")
        print("  - Or copy project folder manually")
        return False


def setup_python_deps() -> bool:
    """Setup Python dependencies."""
    if not check_command("python3") and not check_command("python"):
        print(f"{Colors.RED}✗{Colors.END} Python not found")
        print(f"  {Colors.CYAN}Install Python:{Colors.END} https://www.python.org/downloads/")
        return False
    
    python_cmd = "python3" if check_command("python3") else "python"
    
    if prompt_yes_no("Install Python dependencies?", default=True):
        if Path("requirements.txt").exists():
            return run_command(f"{python_cmd} -m pip install -r requirements.txt", "Installing dependencies")
        else:
            print(f"{Colors.YELLOW}⚠{Colors.END} requirements.txt not found, installing core deps")
            core_deps = "flask requests cryptography bcrypt pyotp"
            return run_command(f"{python_cmd} -m pip install {core_deps}", "Installing core dependencies")
    else:
        print(f"{Colors.YELLOW}⚠{Colors.END} Skipping dependencies")
        print(f"  {Colors.CYAN}Note:{Colors.END} This limits AI features. Recommend 'yes' for full functionality.")
        return False


def setup_env_file() -> bool:
    """Setup .env file with configuration."""
    env_path = Path(".env")
    
    if env_path.exists():
        print(f"{Colors.GREEN}✓{Colors.END} .env file already exists")
        if not prompt_yes_no("Overwrite existing .env?", default=False):
            return True
    
    if prompt_yes_no("Create .env configuration file?"):
        print(f"\n{Colors.CYAN}Environment Setup{Colors.END}")
        print("Press Enter to use defaults, or type custom values.\n")
        
        username = input(f"Username [{Colors.CYAN}admin{Colors.END}]: ").strip() or "admin"
        
        import secrets
        default_pass = secrets.token_urlsafe(12)
        password = input(f"Password [{Colors.CYAN}auto-generated{Colors.END}]: ").strip() or default_pass
        
        simple_mode = "true" if prompt_yes_no("Enable Simple Mode (recommended for beginners)?") else "false"
        
        ollama_enabled = "true" if prompt_yes_no("Enable Ollama for local AI?") else "false"
        
        env_content = f"""# Aetherius Configuration
# Generated by setup.py

# Authentication
AETHERIUS_USERNAME={username}
AETHERIUS_PASSWORD={password}

# Mode Settings
AETHERIUS_SIMPLE_MODE={simple_mode}

# AI Settings
AETHERIUS_OLLAMA_ENABLED={ollama_enabled}
AETHERIUS_OLLAMA_MODEL=llama3.2

# Feature Flags
AETHERIUS_EXPERIMENTAL=false
AETHERIUS_DYAD_ENABLED=false
AETHERIUS_KEYBINDS_ENABLED=true

# Security
AETHERIUS_ENCRYPTION_ENABLED=true
AETHERIUS_2FA_ENABLED=false
"""
        
        with open(env_path, "w") as f:
            f.write(env_content)
        
        print(f"{Colors.GREEN}✓{Colors.END} .env file created")
        print(f"  {Colors.YELLOW}⚠ Keep your password safe:{Colors.END} {password}")
        return True
    else:
        print(f"{Colors.YELLOW}⚠{Colors.END} Skipping .env setup")
        print(f"  {Colors.CYAN}Note:{Colors.END} You'll need to set AETHERIUS_USERNAME and AETHERIUS_PASSWORD manually.")
        return False


def setup_data_directory() -> bool:
    """Setup data directory with proper permissions."""
    data_dir = Path("data")
    
    if not data_dir.exists():
        if prompt_yes_no("Create data directory for encrypted storage?"):
            data_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / ".gitkeep").touch()
            print(f"{Colors.GREEN}✓{Colors.END} Data directory created")
            return True
    else:
        print(f"{Colors.GREEN}✓{Colors.END} Data directory already exists")
        return True
    
    return False


def setup_ollama() -> bool:
    """Check and setup Ollama for local AI."""
    if check_command("ollama"):
        print(f"{Colors.GREEN}✓{Colors.END} Ollama is installed")
        if prompt_yes_no("Pull recommended model (llama3.2)?"):
            return run_command("ollama pull llama3.2", "Pulling Ollama model", check=False)
        return True
    else:
        print(f"{Colors.YELLOW}⚠{Colors.END} Ollama not found")
        print(f"  {Colors.CYAN}Install Ollama:{Colors.END} https://ollama.ai/download")
        print(f"  {Colors.CYAN}Alternative:{Colors.END} Use cloud API (requires XAI_API_KEY)")
        return False


def run_tests() -> bool:
    """Run test suite to verify installation."""
    if not prompt_yes_no("Run tests to verify installation?"):
        return True
    
    if check_command("pytest"):
        result = run_command("pytest tests/ -v --tb=short -q", "Running tests", check=False)
        return result
    else:
        print(f"{Colors.YELLOW}⚠{Colors.END} pytest not installed")
        if prompt_yes_no("Install pytest and run tests?"):
            run_command("pip install pytest", "Installing pytest")
            return run_command("pytest tests/ -v --tb=short -q", "Running tests", check=False)
        return False


def print_summary(results: dict):
    """Print setup summary."""
    print(f"\n{Colors.CYAN}{Colors.BOLD}═══════════════════════════════════════════════════{Colors.END}")
    print(f"{Colors.BOLD}Setup Summary{Colors.END}\n")
    
    for step, status in results.items():
        icon = f"{Colors.GREEN}✓{Colors.END}" if status else f"{Colors.YELLOW}○{Colors.END}"
        print(f"  {icon} {step}")
    
    print(f"\n{Colors.CYAN}{Colors.BOLD}═══════════════════════════════════════════════════{Colors.END}")
    
    all_passed = all(results.values())
    if all_passed:
        print(f"\n{Colors.GREEN}✓ Setup complete!{Colors.END}")
        print(f"\nTo start Aetherius:")
        print(f"  {Colors.CYAN}python app.py{Colors.END}")
        print(f"\nThen open: {Colors.CYAN}http://localhost:5000{Colors.END}")
    else:
        print(f"\n{Colors.YELLOW}⚠ Setup completed with warnings{Colors.END}")
        print("Review the items above and install missing components as needed.")


def main():
    """Main setup flow."""
    print_banner()
    
    os_type, arch = detect_os()
    
    results = {}
    
    print(f"\n{Colors.BOLD}Step 1: Version Control{Colors.END}")
    results["Git Repository"] = setup_git()
    
    print(f"\n{Colors.BOLD}Step 2: Python Dependencies{Colors.END}")
    results["Python Dependencies"] = setup_python_deps()
    
    print(f"\n{Colors.BOLD}Step 3: Configuration{Colors.END}")
    results["Environment File"] = setup_env_file()
    
    print(f"\n{Colors.BOLD}Step 4: Data Storage{Colors.END}")
    results["Data Directory"] = setup_data_directory()
    
    print(f"\n{Colors.BOLD}Step 5: Local AI (Optional){Colors.END}")
    results["Ollama Setup"] = setup_ollama()
    
    print(f"\n{Colors.BOLD}Step 6: Verification{Colors.END}")
    results["Tests"] = run_tests()
    
    print_summary(results)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Setup cancelled by user{Colors.END}")
        sys.exit(1)
