#!/usr/bin/env python3
"""
Aetherius v0.05 Setup Validation Script
Checks prerequisites and provides setup guidance.
"""

import os
import sys
import json

print("=" * 60)
print("Aetherius v0.05 - Setup Validation")
print("=" * 60)
print()

# Check Python version
python_version = sys.version_info
print(f"✓ Python {python_version.major}.{python_version.minor}.{python_version.micro}")

if python_version < (3, 10):
    print("⚠ WARNING: Python 3.10+ recommended, you have {}.{}.{}".format(
        python_version.major, python_version.minor, python_version.micro
    ))
print()

# Check dependencies
dependencies_status = []
required_packages = [
    ("qdrant_client", "Qdrant Client"),
    ("sentence_transformers", "Sentence Transformers"),
    ("aiohttp", "Async HTTP"),
    ("openai", "OpenAI"),
]

print("Checking Dependencies:")
print("-" * 60)
for module_name, display_name in required_packages:
    try:
        __import__(module_name)
        print(f"✓ {display_name}")
        dependencies_status.append(True)
    except ImportError:
        print(f"✗ {display_name} - NOT INSTALLED")
        dependencies_status.append(False)
print()

# Check configuration files
print("Checking Configuration:")
print("-" * 60)

config_files = {
    "API_Settings.json": "API Configuration",
    "requirements.txt": "Dependencies List",
}

for file_path, description in config_files.items():
    if os.path.exists(file_path):
        print(f"✓ {description} ({file_path})")
    else:
        print(f"✗ {description} - NOT FOUND ({file_path})")
print()

# Check API Settings
if os.path.exists("API_Settings.json"):
    try:
        with open("API_Settings.json", "r") as f:
            api_settings = json.load(f)
        
        print("API Settings Status:")
        print("-" * 60)
        
        # Check API backend
        api_type = api_settings.get("API", "Not Set")
        print(f"Backend: {api_type}")
        
        # Check critical settings based on backend
        if api_type == "OpenAI":
            has_key = bool(api_settings.get("OpenAI_API_Key"))
            if has_key:
                print("✓ OpenAI API Key configured")
            else:
                print("✗ OpenAI API Key missing - add to API_Settings.json")
        
        elif api_type == "Oobabooga":
            url = api_settings.get("Oobabooga_URL", "Not Set")
            print(f"Oobabooga URL: {url}")
        
        elif api_type == "KoboldCpp":
            url = api_settings.get("KoboldCpp_URL", "Not Set")
            print(f"KoboldCpp URL: {url}")
        
        print()
    except json.JSONDecodeError:
        print("⚠ API_Settings.json is invalid JSON")
        print()

# Installation instructions
print("=" * 60)
print("NEXT STEPS:")
print("=" * 60)
print()

if not all(dependencies_status):
    print("1. Install dependencies:")
    print("   pip install -r requirements.txt")
    print()

print("2. Set up Qdrant vector database:")
print("   - Install Qdrant: https://qdrant.tech/documentation/quick-start/")
print("   - Default URL: http://localhost:6333")
print()

print("3. Configure LLM backend in API_Settings.json:")
print("   Option A: Local LLM (Oobabooga/KoboldCpp/AetherNode)")
print("   Option B: OpenAI API (requires API key)")
print()

print("4. Launch Aetherius:")
print("   - Terminal Mode:  python Aetherius_Terminal_Mode.py")
print("   - UI Menu:        python Aetherius_Ui_Menu.py")
print("   - API Server:     python Aetherius_API_Server.py")
print()

print("=" * 60)
print("Documentation: https://www.libraryofcelsus.com/research/aetherius-usage-guide/")
print("Discord Support: https://discord.gg/pb5zcNa7zE")
print("=" * 60)
