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
- Dependabot Integration - See `.github/dependabot.yml` for automated security scanning
- Zip Import/Export - Encrypted archive support for builds

## Zip Import/Export

Create and extract encrypted zip archives for project builds:

```python
from jarvis.classes.zip_handler import extract_zip, create_zip

# Create encrypted archive (excludes __pycache__, .pyc files)
success, msg = create_zip(
    source_dir="./my_project",
    output_path="./build.zip.enc",
    encrypted=True,
    exclude_patterns=['*.pyc', '__pycache__']
)

# Extract encrypted archive
success, files, warnings = extract_zip(
    zip_path="./build.zip.enc",
    dest_dir="./extracted",
    encrypted=True
)
```

**Security Features:**
- Fernet AES-128 encryption for archives
- Malware signature scanning on extract
- Dangerous extension detection (.exe, .dll, .bat, etc.)
- Overwrite confirmation for existing files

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

## Track Selection

Aetherius supports two deployment tracks: **Personal** (default) and **Enterprise**.

### Personal Track (Default)
```bash
export AETHERIUS_TRACK=personal
```
- Single-user mode with full encryption
- Basic audit logging
- All 9 productivity tools + offline AI
- Ideal for: Solo developers, personal projects

### Enterprise Track
```bash
export AETHERIUS_TRACK=enterprise
```
- Role-based access control (RBAC)
- Full audit logging with compliance
- SaaS deployment support
- Team workspaces
- Ideal for: Teams, organizations, SaaS deployments

### Track Feature Comparison
| Feature | Personal | Enterprise |
|---------|----------|------------|
| Encryption | ✓ | ✓ |
| Single-user | ✓ | - |
| RBAC | - | ✓ |
| Team workspaces | - | ✓ |

## Required Tools
- Python 3.11+
- pip
- git

## Required Python Packages

### Cryptography (Required for Encrypted Features)

The `cryptography` package is **mandatory** for Aetherius encrypted features:
- Disk cache encryption (Fernet AES-128-CBC)
- Conversation history encryption
- Password storage encryption

**Installation:**
```bash
pip install cryptography
```

**Auto-Setup Check:**
```python
from jarvis.classes.auto_setup import check_cryptography, AutoSetup

# Check if cryptography is installed
ok, msg = check_cryptography()
print(f"Cryptography: {'OK' if ok else 'MISSING'} - {msg}")

# OODA-based resolution (prompts for install if missing)
setup = AutoSetup()
ok, msg = setup.ooda_resolve_package("cryptography")
print(msg)
```

**Offline Fallback:**
If running offline, the auto-setup will provide manual instructions:
```
[ORIENT] Offline. Install manually: pip install cryptography
```

**Status Report:**
Run `get_setup_report()` to see if cryptography is installed:
```
  [OK] cryptography 42.0.5
```
or
```
  [!!] cryptography not installed -> pip install cryptography
```

## Optional Dependencies

Aetherius supports optional dependencies with stdlib fallbacks for offline/minimal installs.

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `AETHERIUS_USE_CHROMADB` | `true` | Use ChromaDB for semantic search (false = SQLite fallback) |
| `AETHERIUS_USE_OLLAMA` | `false` | Use Ollama for local LLM |
| `AETHERIUS_USE_GITHUB` | `true` | Use PyGithub for GitHub integration |

### SQLite Fallback for Vector Search
When ChromaDB is unavailable or disabled, Aetherius uses SQLite with keyword matching:
```bash
# Force SQLite fallback (no ChromaDB required)
export AETHERIUS_USE_CHROMADB=false
python app.py
```

**Comparison:**
| Feature | ChromaDB | SQLite Fallback |
|---------|----------|-----------------|
| Semantic search | Yes (embeddings) | No (keyword matching) |
| Install size | ~500MB | 0 (stdlib) |
| Offline support | Yes | Yes |
| Speed at scale | Fast (HNSW) | Moderate |

### Usage
```python
from jarvis.compat import use_chromadb, use_sqlite_fallback

if use_chromadb():
    print("Using ChromaDB for semantic search")
else:
    print("Using SQLite fallback (keyword matching)")

from jarvis.classes.vector_search import VectorSearch
vs = VectorSearch()
print(f"Backend: {vs.backend}")  # "chromadb" or "sqlite"
```

## Persona Toggle (Complexity Reduction)

The warrior-sage persona and tactical features can be toggled for simpler operation.

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `AETHERIUS_PERSONA` | `true` | Enable warrior-sage persona and tactics |
| `AETHERIUS_SIMPLE_MODE` | `true` | Hide advanced features for beginners |

### Disable Persona Mode
```bash
export AETHERIUS_PERSONA=false
python app.py
```

When disabled:
- Tactical wisdom (OODA, tactics command) unavailable
- AI responses use neutral "assistant" style instead of "warrior-sage"
- Philosophy quotes still available (Stoic wisdom is not persona-dependent)

### Simple Mode Features
```bash
# Enable simple mode (default)
export AETHERIUS_SIMPLE_MODE=true

# Access beginner guides
guide tasks    # Task management help
guide notes    # Notes help
guide weather  # Weather help
guide quote    # Quote help
```

Hidden in simple mode: `ooda`, `tactics`, `pool`, `sim`, `briefing`, `vision`, `iot`

### Usage
```python
from jarvis.compat import is_persona_enabled, get_ai_style
from jarvis.classes.shortcuts import get_beginner_guide, is_command_hidden

if is_persona_enabled():
    print("Warrior-sage mode active")
else:
    print(f"AI style: {get_ai_style()}")  # "assistant"

guide = get_beginner_guide("tasks")  # Returns guide in simple mode
hidden = is_command_hidden("ooda")   # True in simple mode
```

## Logging Configuration

Aetherius uses privacy-first encrypted logging with OODA-based error recovery.

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `AETHERIUS_LOG_LEVEL` | `ERROR` | Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL |
| `AETHERIUS_LOGS_DIR` | `/tmp/aetherius_logs` | Directory for log files |

### Log Files
- `aetherius.log` - General logs (rotating, 10MB max, 5 backups)
- `aetherius_errors.log` - Error-only logs (3 backups)

### Usage
```python
from jarvis.logger import get_logger, ooda_retry, safe_execute

logger = get_logger(__name__)
logger.info("Starting task")

@ooda_retry(max_attempts=3, delay=1.0, fallback="default")
def risky_operation():
    return external_api_call()

success, result = safe_execute(risky_function, arg1, arg2)
```

## Auto-Save Configuration

Aetherius automatically saves your progress (notes, workflows, code) in the background.

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `AETHERIUS_AUTO_SAVE` | `1` | Enable auto-save (0 to disable) |
| `AETHERIUS_AUTO_SAVE_INTERVAL` | `300` | Save interval in seconds (default: 5 min) |
| `AETHERIUS_DATA_DIR` | `data` | Directory for encrypted saves |

### Usage
```python
from jarvis.classes.save_manager import get_save_manager, auto_save, auto_load

mgr = get_save_manager()
mgr.start()

mgr.set("project_notes", "Important work...")
mgr.set("workflow_state", {"step": 2, "data": [1, 2, 3]})

notes = mgr.get("project_notes")
mgr.force_save()

auto_save("quick_note", "saved value")
value = auto_load("quick_note")
```

### Threading Architecture
The auto-save system uses Python's `threading` module for non-blocking background saves:

- **Daemon Thread**: Background thread (`threading.Thread(daemon=True)`) runs save loop
- **Thread-Safe Locks**: All data access protected by `threading.Lock()`
- **Stop Event**: Clean shutdown via `threading.Event()` signaling
- **Low Overhead**: Saves only when dirty flag is set (no redundant writes)

```python
from jarvis.classes.save_manager import get_save_manager

mgr = get_save_manager()
mgr.start()  # Starts background thread

mgr.set("notes", ["item1", "item2"])  # Thread-safe write

mgr.stop()  # Clean shutdown, final save, releases lock
```

### Crash Recovery
On startup, Aetherius checks for crashes via lock file detection:
```python
mgr = get_save_manager()
def confirm_recovery(data):
    print(f"Recover {len(data)} items?")
    return input("(y/n): ").lower() == 'y'

mgr.start_with_recovery(confirm_callback=confirm_recovery)
```

Environment variables:
- `AETHERIUS_BACKUP_COUNT=3` - Number of backup rotations

### Security
- All saves encrypted with Fernet (AES-128-CBC)
- Key stored in `data/.save_key` with 0600 permissions
- Backup files encrypted identically
- Lock file deleted on clean shutdown
- Old backups cleaned after recovery
- Offline-first: no network calls for local saves

## Multiprocessing for CPU Tasks

Aetherius uses `ProcessPoolExecutor` for CPU-bound tasks to keep the UI responsive.

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `AETHERIUS_CPU_TIMEOUT` | `30` | Max seconds per CPU task |

### Modules Using Multiprocessing
| Module | Task | Threshold |
|--------|------|-----------|
| Vision (OCR) | Image text extraction | Always (when enabled) |
| Notes Search | TF-IDF semantic scoring | 50+ notes |
| Vector Search | Similarity computation | 100+ documents |

### Usage
```python
from jarvis.classes.cpu_pool import run_in_process, map_in_processes

result = run_in_process(expensive_func, arg1, timeout=30)

results = map_in_processes(score_func, items, timeout=10)
```

### Architecture
- **Shared Pool**: Singleton `ProcessPoolExecutor` with `min(4, cpu_count)` workers
- **Graceful Fallback**: All modules fall back to single-threaded on pool errors
- **Auto Shutdown**: Pool closes via `atexit` on program exit
- **Privacy Safe**: Only decrypted data slices leave main process during queries

## Platform-Specific Setup

### macOS (Intel & Apple Silicon)

```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python 3.11
brew install python@3.11

# Install dependencies
pip3 install -r requirements.txt

# Run Aetherius
python3 app.py
```

**Apple Silicon (M1/M2/M3) Notes:**
- Rosetta not required - runs natively on ARM64
- Multiprocessing works normally with ProcessPoolExecutor
- Ollama for local LLM runs natively on Apple Silicon

### Linux (Debian/Ubuntu)

```bash
# Update package list
sudo apt update

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3-pip

# Install dependencies
pip3 install -r requirements.txt

# Run Aetherius
python3 app.py
```

### Linux (Fedora/RHEL)

```bash
# Install Python 3.11
sudo dnf install python3.11 python3-pip

# Install dependencies
pip3 install -r requirements.txt

# Run Aetherius
python3 app.py
```

### Windows (PowerShell)

```powershell
# Install Python via winget
winget install Python.Python.3.11

# Install dependencies
pip install -r requirements.txt

# Run Aetherius
python app.py
```

### ARM/aarch64 Linux (Raspberry Pi, etc.)

```bash
# Ensure Python 3.11+ is available
python3 --version

# Install dependencies
pip3 install -r requirements.txt

# Run Aetherius (multiprocessing works on ARM)
python3 app.py
```

**ARM Testing Notes:**
- CPU pool uses `min(4, cpu_count)` workers regardless of architecture
- All multiprocessing features work identically on ARM64/aarch64
- Offline mode fully supported for air-gapped environments
- Test ARM compatibility with: `pytest tests/test_coverage_boost.py -k arm`

## OODA Reasoning Framework

Aetherius includes an OODA-based reasoning framework for structured decision-making:

```python
from jarvis.classes.reasoning_manager import OODA_loop, ReasoningContext

# Basic OODA execution
result = OODA_loop("analyze code for security issues")
print(result.decision)  # "PROCEED - Low/medium risk, execute action"
print(result.orientation["hypotheses"])  # Generated hypotheses

# With context and constraints
ctx = ReasoningContext(
    query="delete old files",
    constraints=["no_delete_system"],
    tools=["find", "grep"]
)
result = OODA_loop("delete old files", context=ctx)
# Blocked if constraint matches

# Meta-prompt refinement
from jarvis.classes.reasoning_manager import meta_prompt_refine
refined = meta_prompt_refine("do it", context={"constraints": ["be specific"]})
```

**OODA Loop Phases:**
1. **Observe** - Gather query context and history
2. **Orient** - Generate hypotheses, assess risk, check dependencies
3. **Decide** - PROCEED/CAUTION/BLOCKED based on risk level
4. **Act** - Execute with retry logic for transient errors

**Risk Levels:**
- LOW: Read operations, queries
- MEDIUM: Modify, update operations
- HIGH: Delete, drop, remove operations
- CRITICAL: System-wide destructive operations

## Persistent Memory

Aetherius stores chat history, projects, and session state with encryption:

```python
from jarvis.classes.session_manager import save_session, load_session, list_sessions

# Save session data (auto-encrypted)
save_session({"chat_history": ["hello"], "project": "myapp"}, session_id="main")

# Load session on next startup
data = load_session("main")
print(data["chat_history"])  # ["hello"]

# List all saved sessions
sessions = list_sessions()  # ["main", "backup", ...]
```

**Environment Variables:**
- `AETHERIUS_PERSIST=1` (default) - Enable auto-save/load
- `AETHERIUS_SESSION_DIR=.aetherius/sessions` - Session storage path

**Privacy:** All session files are Fernet-encrypted and stored locally.

## Security Notes
- **Linux**: Commands may require `sudo`. Review before confirming.
- **macOS**: Homebrew required for some tools. Install from brew.sh
- **Windows**: Some installs need admin privileges.
- **Logs**: Encrypted with Fernet; key stored in `~/.aetherius_log_key`
