# Aetherius v2.0

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-93%2F93-brightgreen.svg)](docs/TESTING.md)
[![Coverage](https://img.shields.io/badge/Coverage-83%25_auto__setup-blue.svg)](docs/TESTING.md)
[![Security](https://img.shields.io/badge/security-hardened-blue.svg)](SECURITY.md)

---

## Mission Statement

**Aetherius empowers developers with complete control over their AI interactions.** Privacy is a fundamental right, not a premium feature. By combining end-to-end encryption with production-grade security and open-source transparency, Aetherius delivers enterprise-level AI assistance without compromising data sovereignty.

---

**Privacy-first AI assistant with encrypted local storage, x.ai Grok API integration, and 100% offline AI via Ollama.** Features a Marcus Aurelius-Musashi warrior-sage persona, multi-LLM feedback aggregation, small unit tactics integration, and 9 production-ready productivity tools.

**Key Differentiators:** Zero-trust architecture | Local-first data | Docker-ready | WCAG 2.1 AA accessible | PWA support | Offline AI with Ollama

---

## What's New in v2.0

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
- **Offline Mode** - Skips network operations when disconnected
- **Usage:** Set `AUTO_SETUP=1` and run `./install.sh`

---

## Features

### Security & Privacy
- **End-to-End Encryption** - Fernet AES-128 for all local data
- **Production Security** - bcrypt hashing, rate limiting, XSS/CSRF protection
- **Offline-First** - Complete functionality without network
- **Data Sovereignty** - All data local with secure file permissions

### AI Capabilities
- **Grok-3 Integration** - x.ai API with hallucination detection
- **Local LLM Support** - Ollama for 100% offline AI
- **Tactical RAG** - Small unit tactics semantic retrieval
- **Warrior-Sage Persona** - Stoic + samurai wisdom fusion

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
- Retro terminal UI with 4-theme rotation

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

> **Migration Note:** `JARVIS_USERNAME` and `JARVIS_PASSWORD` are deprecated. See [UPGRADE.md](docs/UPGRADE.md).

---

## Architecture

| Component | Technology |
|-----------|-----------|
| AI Engine | Grok-3 API / Ollama |
| Encryption | Fernet AES-128 |
| Web Framework | Flask 3.0 |
| Authentication | bcrypt + TOTP |
| Storage | Encrypted SQLite/JSON |
| UI (CLI) | Rich + Textual |
| UI (Web) | PWA + Service Worker |
| Testing | pytest (93 tests) |

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=jarvis --cov-report=html

# Run specific suites
pytest tests/test_high_priority_integration.py -v
pytest tests/test_tactics.py -v
pytest tests/test_cross_platform.py -v
```

**Current Coverage:** 83% (auto_setup) | **Target:** 60%+

---

## Roadmap

### v2.0 (Current)
- Warrior-sage persona
- Multi-LLM pooler
- Tactics integration
- AI productivity methods
- Backward compatibility
- Cross-platform auto-setup

### v2.1 (Planned)
- Plugin marketplace
- Multi-user RBAC
- Enhanced analytics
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
pytest tests/ -v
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
