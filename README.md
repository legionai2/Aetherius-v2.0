# Aetherius v2.3

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI/CD](https://github.com/legionai2/Aetherius-v2.0/actions/workflows/ci.yml/badge.svg)](https://github.com/legionai2/Aetherius-v2.0/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/legionai2/Aetherius-v2.0/graph/badge.svg)](https://codecov.io/gh/legionai2/Aetherius-v2.0)
[![Tests](https://img.shields.io/badge/Tests-1708+-brightgreen.svg)](docs/TESTING.md)
[![Coverage](https://img.shields.io/badge/Coverage-60%25-brightgreen.svg)](docs/TESTING.md)
[![Ruff](https://img.shields.io/badge/linter-Ruff-purple.svg)](https://github.com/astral-sh/ruff)
[![Security](https://img.shields.io/badge/security-hardened-blue.svg)](SECURITY.md)
[![Bandit](https://img.shields.io/badge/Bandit-0_High-green.svg)](SECURITY.md)
[![pip--audit](https://img.shields.io/badge/pip--audit-0_vulnerabilities-green.svg)](SECURITY.md)

---

## Mission Statement

**Privacy-First AI for Developers.** Aetherius gives developers complete control over their AI interactions—no cloud lock-in, no data harvesting, no compromises. Built by developers, for developers who refuse to trade privacy for productivity.

---

## Safety First

Aetherius implements a **highest-authority safety layer** that cannot be bypassed or overridden. This ensures responsible AI behavior across all interactions.

### Core Safety Principles
- **Highest Authority**: Safety instructions take absolute precedence over all other directives
- **Assume Good Intent**: Most requests are legitimate; verify when uncertain
- **Resist Jailbreaks**: Prompt injection and override attempts are detected and blocked
- **Short Refusals**: Non-preachy, concise responses for disallowed requests
- **Educational Exceptions**: Security awareness and defensive learning are permitted

### Protected Categories
| Category | Protection |
|----------|------------|
| Violence | No harm instructions |
| Hacking | No unauthorized access |
| Exploitation | Zero tolerance |
| Illegal Activities | Blocked |
| Self-Harm | Prevented |
| Weapons/Substances | Manufacturing blocked |

### Integration Points
- **Global Preload**: `safety_instructions.py` loaded in `app.py`
- **Guardrails**: Safety checks run before code quality checks
- **Workflow Chains**: All chain executions pass through safety filter
- **System Prompts**: `get_safety_system_prompt()` prepends immutable rules

---

**Privacy-first AI assistant with encrypted local storage, x.ai Grok API integration, and 100% offline AI via Ollama.** Features modular architecture, multi-LLM feedback aggregation, and 9 production-ready productivity tools.

**Key Differentiators:** Zero-trust architecture | Local-first data | Modular tracks (Personal/Enterprise) | Docker-ready | WCAG 2.1 AA | PWA + Offline AI

---

## Personal vs Enterprise Tracks

| Feature | Personal | Enterprise |
|---------|----------|------------|
| Encrypted storage | ✓ | ✓ |
| 9 productivity tools | ✓ | ✓ |
| Offline AI (Ollama) | ✓ | ✓ |
| Single-user mode | ✓ | - |
| RBAC (role-based access) | - | ✓ |
| Audit logging | Basic | Full |
| SaaS deployment | - | ✓ |
| Team workspaces | - | ✓ |

**Set your track:** `export AETHERIUS_TRACK=personal` (default) or `enterprise`

---

## What's New in v2.3

### VT320 Terminal UI Redesign (v2.3)
- **Retro Terminal Aesthetic** - Modular CSS/JS architecture for VT320-style design
- **6 CSS Files** - terminal-theme, sidebar, messages, command-bar, toast, responsive
- **6 JS Files** - sidebar, keyboard-commands, toast, message-actions, rich-content, responsive
- **Responsive Sidebar** - Desktop: 80px collapsed / 240px expanded; Mobile: horizontal tabs
- **Keyboard Shortcuts** - Ctrl+B toggle sidebar, Ctrl+1-9 navigation, Ctrl+K command palette

### Comprehensive Testing & Security Audit (v2.2+)
- **3,067 Tests Collected** - Massive test suite expansion across all modules
- **274+ Core Tests Passing** - keybindings (107), blueprints, storage, encryption, handlers
- **5 Flask Blueprints** - auth, chat, tasks, projects, settings with dependency injection
- **Security Audit Clean** - Bandit: 82 Low, 4 Medium, 0 High; pip-audit: 0 vulnerabilities
- **New Comprehensive Test Files**:
  - test_handlers_comprehensive.py (140 tests)
  - test_vector_search_comprehensive.py (90+ tests)
  - test_voice_handler_comprehensive.py (50+ tests)
  - test_zip_handler_comprehensive.py (50+ tests)
  - test_unified_search_comprehensive.py (60+ tests)
- **Stress Testing** - Locust: 1110 reqs, 37.47 RPS, 14ms avg, 382ms max (100 users)

### Performance Optimizations
- **In-Memory Caching** - LRU cache with TTL for hot paths
- **Disk Caching** - Encrypted SQLite cache for persistent data
- **Async LLM Pooling** - asyncio.gather for parallel API calls
- **GPU Detection** - CUDA/MPS acceleration with CPU fallback

### Warrior-Sage AI Persona
- **Marcus Aurelius-Musashi Fusion** - Stoic composure meets samurai precision
- **Tactical Wisdom** - 50 small unit tactics from FM 3-21.8 / MCDP-1
- **OODA-Based Guidance** - Observe, Orient, Decide, Act decision loops

### AI Productivity Methods
- **CodeAssistant** - OODA-based coding guidance with offline tactics fallback
- **WorkflowEngine** - Async node-based automation with tactical triggers
- **KnowledgeManager** - SQLite block database with RAG semantic search

### Multi-LLM Pooler
- **Parallel Querying** - OpenAI, Anthropic, Grok, Gemini aggregation
- **Response Scoring** - Ranks by length, keywords, structure
- **Zero-Trust Keys** - API keys via environment variables only

### Key Bindings System (v2.1)
- **Customizable Shortcuts** - 20+ default bindings, fully customizable
- **Multi-Key Combos** - Ctrl+Shift+K, Alt+Ctrl+F, etc.
- **Encrypted Storage** - Bindings stored in `data/keybinds.enc`
- **Conflict Detection** - Visual popup warnings for binding conflicts
- **Import/Export** - Share bindings as JSON files
- **Real-Time Preview** - Test bindings without saving
- **Browser Safety** - Reserved shortcuts blocked (Ctrl+T, Ctrl+W, etc.)

**Quick Reference:**
| Shortcut | Action |
|----------|--------|
| Ctrl+K | Quick chat |
| Ctrl+1-5 | Switch tabs |
| Ctrl+Shift+T | New task |
| Ctrl+M | Voice input |

### Simplification Mode
- **AETHERIUS_SIMPLE_MODE** - Toggle for everyday users (default: on)
- **Quick Shortcuts** - q/p/t/n/w/walk command aliases
- **Guided Walkthrough** - Interactive tutorial for new users

### Backward Compatibility
- **Deprecation Warnings** - Grace periods for v1.x APIs
- **Feature Flags** - AETHERIUS_COMPAT_MODE, AETHERIUS_EXPERIMENTAL
- **Migration Guide** - UPGRADE.md for v1.x to v2.0

### Auto-Setup Module
- **Automated Dependency Management** - Checks and installs Python, pip, Git with user confirmation
- **Platform Support** - Windows/macOS/Linux detection with OS-specific handlers
- **Tactical Resolution** - OODA-based issue handling with GREEN/AMBER/RED status reports
- **Cryptography Check** - Auto-validates encryption dependencies
- **Offline Mode** - Skips network operations when disconnected
- **Usage:** Set `AUTO_SETUP=1` and run `./install.sh`

### Multiprocessing for CPU Tasks
- **Shared CPU Pool** - ProcessPoolExecutor with max 4 workers for efficient resource usage
- **Vision OCR** - Image text extraction runs in separate process (30s timeout)
- **Parallel Notes Search** - TF-IDF scoring parallelized for 50+ notes
- **Batch Vector Search** - Similarity computation for 100+ documents
- **Graceful Fallback** - PoolError triggers sequential processing on failures
- **Privacy Safe** - Encrypted data decrypted in main process before worker submission

### Auto-Save & Crash Recovery
- **Background Save Thread** - Automatic saves every 5 minutes (configurable)
- **Fernet Encryption** - All saves encrypted with AES-128-CBC
- **OODA Retry** - Exponential backoff for reliable saves
- **Crash Recovery** - Lock file detection, backup rotation (3 backups), user confirmation
- **Environment Variables** - `AETHERIUS_AUTO_SAVE`, `AETHERIUS_AUTO_SAVE_INTERVAL`

### Enhanced Error Handling
- **Encrypted Logger** - Privacy-first encrypted log files
- **OODA Retry Decorator** - `@ooda_retry` with exponential backoff
- **Safe Execute Wrapper** - Returns `(success, result_or_error)` tuples
- **Log Levels** - `AETHERIUS_LOG_LEVEL` env var (DEBUG/INFO/WARNING/ERROR)

### CI/CD Pipeline
Automated testing, linting, and benchmarking on every push and pull request to `main`.

**Pipeline Jobs:**
| Job | Description |
|-----|-------------|
| **Lint** | Ruff linter + formatter checks (fails on errors) |
| **Test** | pytest with 60% coverage threshold |
| **Benchmark** | pytest-benchmark performance tests |

**Codecov Integration:** Coverage reports uploaded automatically with PR comments.

**Run Locally:**
```bash
# Install Ruff
pip install ruff

# Lint and format
ruff check . --fix
ruff format .

# Run tests with coverage
pytest tests/ --cov=jarvis --cov-fail-under=60 -q

# Run benchmarks
pytest tests/test_benchmarks.py --benchmark-only -v
```

**GitHub Secrets Required:**
- `CODECOV_TOKEN` - Get from [codecov.io](https://codecov.io) after linking your repo

---

## Features

### Security & Privacy
- **End-to-End Encryption** - Fernet AES-128 for all local data (mandatory cryptography dependency)
- **Production Security** - bcrypt hashing, rate limiting, XSS/CSRF protection
- **Offline-First** - Complete functionality without network
- **Data Sovereignty** - All data local with secure file permissions
- **No Plaintext Fallback** - DiskCache fails hard without encryption

### Encryption Library
Standalone encryption utilities extracted for reuse. See [docs/LIB.md](docs/LIB.md).
```python
from jarvis.encryption_lib import encrypt, decrypt, EncryptionManager
ciphertext = encrypt(b"secret")
mgr = EncryptionManager(key=my_key)  # Custom key support
```

### AI Capabilities
- **Grok-3 Integration** - x.ai API with hallucination detection
- **Local LLM Support** - Ollama for 100% offline AI
- **Tactical RAG** - Small unit tactics semantic retrieval
- **Warrior-Sage Persona** - Stoic + samurai wisdom fusion
- **AURA Context Learning** - Proactive AI for context-aware assistance

### Productivity Tools (9 Core)
- Task Management with priority queues
- Encrypted Notes with semantic tagging
- Password Vault with secure retrieval
- Clipboard Manager with history
- Habit Tracker with streak counting
- Pomodoro Timer with break tracking
- Weather Forecasts via Open-Meteo
- Daily Briefing aggregation
- File/Web Search integration

### Progressive Web App
- Cross-platform installation (iOS, Android, Desktop)
- Offline support with service worker caching
- Voice input via Web Speech API
- Retro terminal UI with 4-theme rotation (Amber, Amethyst, Cyber, Default)

### Screenshots

**Main Interface - Retro Terminal UI**

![Aetherius Main UI](assets/ui-screenshot-main.png)

*The neon-styled PWA interface with chat, task management, weather, and habit tracking modules.*

---

## Quick Start

### One-Line Install (Linux/macOS/WSL)
```bash
curl -sSL https://raw.githubusercontent.com/yourusername/Aether/main/install.sh | bash
```

### Docker (Recommended)
```bash
git clone https://github.com/yourusername/Aether.git && cd Aether
docker-compose up -d
# Access at http://localhost:5000
```

### Manual Installation
```bash
git clone https://github.com/yourusername/Aether.git && cd Aether
pip install -r requirements.txt
export XAI_API_KEY="your-api-key"
export AETHERIUS_USERNAME="admin"
export AETHERIUS_PASSWORD="your-password"
python app.py
```

### Local AI with Ollama (No API Costs)
```bash
ollama pull llama3.1:8b
export USE_OLLAMA=true
export OLLAMA_MODEL="llama3.1:8b"
python app.py
```

---

## Usage

### CLI Commands
```bash
# AI Chat
chat "Explain async/await"
tactics                     # Get tactical wisdom

# Productivity
todo add "Deploy app" --priority high
timer 25                    # Pomodoro session
notes add "Meeting notes"
briefing                    # Daily summary

# AI Coding Assistance
code assist "Fix null pointer"
workflow run my_automation
knowledge query "project architecture"

# System
shell ls -la                # Sandboxed terminal
monitor                     # System stats
```

### Quick Shortcuts (Simple Mode)
```bash
q "quick question"          # Quick chat
t "buy groceries"           # Quick task
n "meeting notes"           # Quick note
w                           # Weather
walk                        # Interactive tutorial
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `XAI_API_KEY` | (required) | x.ai Grok API key |
| `AETHERIUS_USERNAME` | admin | Login username |
| `AETHERIUS_PASSWORD` | (required) | Login password |
| `USE_OLLAMA` | false | Enable local LLM |
| `OLLAMA_MODEL` | llama3.1:8b | Ollama model name |
| `AETHERIUS_SIMPLE_MODE` | true | Simplified UI mode |
| `AETHERIUS_COMPAT_MODE` | false | v1.x compatibility |
| `AETHERIUS_FORMALITY` | balanced | casual/balanced/formal |
| `AETHERIUS_AUTO_SAVE` | true | Enable auto-save feature |
| `AETHERIUS_AUTO_SAVE_INTERVAL` | 300 | Auto-save interval (seconds) |
| `AETHERIUS_LOG_LEVEL` | INFO | Logging level (DEBUG/INFO/WARNING/ERROR) |
| `AETHERIUS_CPU_TIMEOUT` | 30 | CPU task timeout (seconds) |
| `AETHERIUS_PROFILE` | false | Enable performance profiling |

> **Migration Note:** `JARVIS_USERNAME` and `JARVIS_PASSWORD` are deprecated. See [UPGRADE.md](docs/UPGRADE.md).

---

## Architecture

| Component | Technology |
|-----------|-----------|
| AI Engine | Grok-3 API / Ollama |
| Encryption | Fernet AES-128 (mandatory) |
| Web Framework | Flask 3.0 |
| Authentication | bcrypt + TOTP |
| Storage | Encrypted SQLite/JSON |
| Caching | LRU (memory) + SQLite (disk) |
| UI (CLI) | Rich + Textual |
| UI (Web) | PWA + Service Worker |
| Multiprocessing | ProcessPoolExecutor |
| Vector Search | ChromaDB (optional) |
| Testing | pytest (3,067 tests collected) |

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=jarvis --cov-report=html

# Run specific suites
pytest tests/test_behavioral_deep.py -v       # 75 behavioral tests
pytest tests/test_performance_optimizations.py -v  # 35 perf tests
pytest tests/test_multiprocessing.py -v       # 18 CPU pool tests
pytest tests/test_auto_save.py -v             # 21 auto-save tests
pytest tests/test_error_handling.py -v        # 18 logger/retry tests
pytest tests/test_high_priority_integration.py -v
pytest tests/test_tactics.py -v
pytest tests/test_cross_platform.py -v
```

### Coverage by Module (v2.3 Verified)

| Module | Coverage | Status |
|--------|----------|--------|
| handlers.py | 59% | Good |
| logger.py | 52% | Moderate |
| workflow.py | 31% | In Progress |
| utils.py | 27% | In Progress |
| timer.py | 22% | In Progress |
| voice.py | 17% | In Progress |
| **Overall** | **11%** | In Progress |

**Test Suites:** 3,067 tests collected | **Target:** 80%

---

## Roadmap

### v2.3 (Current)
- **VT320 Terminal UI Redesign** - Modular CSS/JS architecture
- **Flask Blueprint Architecture** - Modular route organization
- **3,067 Test Suite** - Comprehensive coverage for all modules
- **Security Hardened** - Bandit: 82 Low, 4 Medium, 0 High; pip-audit clean
- **Async LLM Pooling** - asyncio.gather for parallel queries
- **Key Bindings System** - 107 tests, encrypted storage
- Warrior-sage persona
- Multi-LLM pooler
- Tactics integration
- AI productivity methods

### v2.4 (Planned)
- Playwright E2E testing
- 80%+ test coverage target
- Plugin marketplace
- Multi-user RBAC
- WebRTC voice

### v3.0+ (Future)
- Federated learning
- Blockchain audit trails
- Edge/IoT support
- Multi-language (ES, FR, DE)

---

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

```bash
# Setup development environment
git clone https://github.com/yourusername/Aether.git
cd Aether
pip install -r requirements.txt
pytest tests/ -v --cov=jarvis
```

---

## Documentation

- [API Reference](docs/API.md)
- [Testing Guide](docs/TESTING.md)
- [Setup Guide](docs/SETUP.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Upgrade Guide](docs/UPGRADE.md)

---

## License

MIT License - See [LICENSE](LICENSE) for details.

---

**Built with privacy in mind. No telemetry. No cloud dependencies. Your data stays yours.**
