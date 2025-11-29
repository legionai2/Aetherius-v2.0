# Aetherius Auto-Setup Guide

## Quick Check
```bash
AUTO_SETUP=1 ./install.sh
```

## Features
- OODA-Based Resolution - Observe, Orient, Decide, Act for dependencies
- Zero-Trust Prompts - User confirmation before any installs
- Offline Mode - Skips network operations when offline
- Tactical Status - GREEN/AMBER/RED system assessment

## Usage
```python
from jarvis.classes.auto_setup import AutoSetup, get_setup_report

setup = AutoSetup(offline_mode=False)
print(setup.get_tactical_status())
print(get_setup_report())
```

## Required Tools
- Python 3.11+
- pip
- git
