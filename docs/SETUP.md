# Aetherius Auto-Setup Guide

## Quick Check
```bash
AUTO_SETUP=1 ./install.sh
```

## Features
- Cross-Platform Support - macOS, Linux, Windows detection
- OODA-Based Resolution - Observe, Orient, Decide, Act for dependencies
- Zero-Trust Prompts - User confirmation before any installs
- Offline Mode - Skips network operations when offline
- Tactical Status - GREEN/AMBER/RED system assessment

## Platform Support

| Platform | Package Manager | Python Install | Notes |
|----------|----------------|----------------|-------|
| macOS | Homebrew | `brew install python@3.11` | Requires Xcode CLI |
| Linux (Debian/Ubuntu) | apt | `sudo apt install python3.11` | Needs sudo |
| Linux (Fedora/RHEL) | dnf/yum | `sudo dnf install python3.11` | Needs sudo |
| Linux (Arch) | pacman | `sudo pacman -S python` | Needs sudo |
| Windows | winget | `winget install Python.Python.3.11` | Run as admin |

## Override Platform Detection
```bash
# Force specific platform (testing/CI)
AETHERIUS_PLATFORM=darwin ./install.sh
AETHERIUS_PLATFORM=linux ./install.sh
AETHERIUS_PLATFORM=win32 ./install.sh
```

## Usage
```python
from jarvis.classes.auto_setup import AutoSetup, get_setup_report, detect_os

# Detect current platform
os_info = detect_os()
print(f"OS: {os_info['os_name']}, Package Manager: {os_info['package_manager']}")

# Run setup with platform-specific hints
setup = AutoSetup(offline_mode=False)
print(setup.get_tactical_status())
print(get_setup_report())

# OODA resolution for missing tool
ok, msg = setup.ooda_resolve("git")
print(msg)  # Shows platform-specific install command
```

## Required Tools
- Python 3.11+
- pip
- git

## Security Notes
- **Linux**: Commands may require `sudo`. Review before confirming.
- **macOS**: Homebrew required for some tools. Install from brew.sh
- **Windows**: Some installs need admin privileges.
