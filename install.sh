#!/bin/bash
# Aetherius One-Click Install Script
# Supports: Linux, macOS, Windows (Git Bash/WSL)

set -e

echo "==================================="
echo "  Aetherius AI Assistant Installer"
echo "==================================="

# Detect OS (can be overridden via AETHERIUS_PLATFORM)
OS="$(uname -s)"
case "$OS" in
  Linux*)  DETECTED_PLATFORM=linux ;;
  Darwin*) DETECTED_PLATFORM=darwin ;;
  MINGW*|CYGWIN*|MSYS*) DETECTED_PLATFORM=win32 ;;
  *) DETECTED_PLATFORM=unknown ;;
esac

# Allow override via env var
PLATFORM="${AETHERIUS_PLATFORM:-$DETECTED_PLATFORM}"
export AETHERIUS_PLATFORM="$PLATFORM"
echo "[*] Platform: $PLATFORM (override with AETHERIUS_PLATFORM env var)"

# Check Python
if command -v python3 &>/dev/null; then
  PY=python3
elif command -v python &>/dev/null; then
  PY=python
else
  echo "[!] Python not found. Install Python 3.10+ first."
  exit 1
fi

VER=$($PY -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "[*] Python version: $VER"

# Create venv
if [ ! -d "venv" ]; then
  echo "[*] Creating virtual environment..."
  $PY -m venv venv
fi

# Activate venv
if [ "$PLATFORM" = "win32" ]; then
  source venv/Scripts/activate
else
  source venv/bin/activate
fi

# Offline cache for deps
CACHE_DIR=".pip_cache"
mkdir -p "$CACHE_DIR"

echo "[*] Installing dependencies..."
pip install --cache-dir="$CACHE_DIR" -r requirements.txt -q

# Auto-setup check (if AUTO_SETUP=1)
if [ "${AUTO_SETUP:-0}" = "1" ]; then
  echo "[*] Running auto-setup checks..."
  $PY -c "from jarvis.classes.auto_setup import get_setup_report; print(get_setup_report())"
fi

# Create .env if missing
if [ ! -f ".env" ]; then
  echo "[*] Creating .env template..."
  cat > .env << 'EOF'
XAI_API_KEY=your-api-key
JARVIS_USERNAME=admin
JARVIS_PASSWORD=changeme
EOF
fi

echo ""
echo "==================================="
echo "  Installation Complete!"
echo "==================================="
echo "Next steps:"
echo "  1. Edit .env with your API key"
echo "  2. Run: source venv/bin/activate"
echo "  3. Run: python app.py (web) or python main.py (CLI)"
