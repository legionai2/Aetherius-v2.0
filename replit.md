# Aetherius — Privacy-First AI Assistant with Local LLM Support

## Overview
Aetherius is an open-source, privacy-first AI assistant framework designed for developers, emphasizing data ownership, transparency, and production-grade security. It provides encrypted local storage, supports x.ai Grok API and local Ollama models, and includes a suite of 9 productivity tools. The project aims to offer a cost-effective and secure AI solution, integrating PWA support and comprehensive hallucination detection to lead in privacy-conscious AI development.

## Recent Changes (v2.3 Multi-Language IDE - December 2025)
- **Multi-Language IDE Support** - Dyad IDE now supports Python, JavaScript, Java, TypeScript
  - Language auto-detection from prompts (flask→Python, nodejs→JS, spring→Java)
  - Coding style options: functional, imperative, mixed
  - OODA trace includes language/style in observe and decide stages
  - API endpoints: GET /api/projects/languages, /styles, POST /generate
  - Offline runtime detection for local code execution
  - New tests in `tests/test_ide_multilang.py`
  - New benchmarks for language detection and code generation
- **Safety Instructions Layer** - Grok-style highest-authority safety enforcement via `jarvis/classes/safety_instructions.py`
  - Categories: violence, hacking, exploitation, illegal, harmful, weapons, substances
  - Jailbreak detection with compiled regex patterns
  - Integrated into `guardrails.py` (first check) and `workflow.py` (recursive text extraction)
  - Educational context exceptions for security awareness
- **GitHub Actions Workflow** - `.github/workflows/ci.yml` with lint, test, benchmark jobs
- **Ruff Linter** - Python linting via `ruff.toml` config
- **Coverage Enforcement** - `--cov-fail-under=60` threshold in CI
- **Codecov Integration** - Automatic coverage reporting on PRs
- **60% Test Coverage** - 1708+ tests, 11058 statements covered
- **Benchmark Results** (latest):
  - OODA_loop: 4.7μs avg (213K ops/sec)
  - Query complexity: 21.3μs avg
  - Guardrails check: 55.2μs avg
  - Encryption: 79.4μs avg
  - Decryption: 19.5μs avg
  - Context compression: 531μs avg
  - Language detection: ~20μs avg (new)
  - Code generation: ~100μs avg (new)
- **Run Commands**:
  - Lint: `ruff check . --fix && ruff format .`
  - Test: `pytest tests/ --cov=jarvis --cov-fail-under=60 -q`
  - Benchmarks: `pytest tests/test_benchmarks.py --benchmark-only -v`

## User Preferences
- Presentation-ready: Code and documentation prepared for developer pitches
- Privacy-focused: All sensitive data encrypted and gitignored
- Cost-conscious: Optimized for minimal API costs (~$0.0024 per conversation)

## System Architecture
Aetherius features a modular Python architecture, incorporating a Command Line Interface (CLI) and a Flask-based Progressive Web App (PWA).

### UI/UX Decisions
- **Themes:** Retro terminal (amber/orange), Neon Purple (Amethyst), and Cyber (neon cyan/blue) with a 4-theme rotation.
- **Visuals:** Monospace fonts, glow effects, rich terminal dashboard, and a holographic split-pane UI.
- **Accessibility:** OpenDyslexic font support, reduced motion queries, high contrast, and AI-guided onboarding.

### Technical Implementations
- **Data Security:** Fernet encryption, bcrypt password hashing, 2FA/TOTP, HMAC integrity checks, XSS/CSRF protection, secure file permissions, and advanced privacy controls.
- **AI Integration:** Configurable Grok API and local Ollama models, "Marcus Aurelius-Musashi" AI Personality, proactive AI features like "AURA" and "ProactiveRoutine".
- **Memory Management:** Encrypted conversation history, personalized context storage, and ChromaDB for semantic search.
- **Modularity:** Core functionalities within the `jarvis` package; command routing and feature modules in `classes/`.
- **PWA Features:** Offline support via service worker, mobile voice input, and installable manifest.
- **System Features:** Local backups with optional webhook-based cloud sync, sandboxed terminal, simulated IoT control, vision system (screenshot OCR, image analysis), and system monitoring.
- **Deployment:** Production-ready Dockerfile and `docker-compose.yml` with multi-stage builds.
- **Error Handling:** Enhanced logging with encrypted logs, OODA Retry decorator, and `safe_execute()`.
- **Cross-Platform Setup:** Automatic OS detection and platform-specific hints.
- **Multi-threading/Multi-processing:** `ProcessPoolExecutor` for CPU-bound tasks with graceful fallback.
- **LLM Pooling:** `llm_pooler.py` for parallel querying and scoring from multiple LLMs.
- **Simplified Mode:** `AETHERIUS_SIMPLE_MODE` environment variable for a streamlined experience.
- **Workflow Orchestration:** Multi-step AI workflows with retry logic and human-in-the-loop escalation, including pre-built chains for research, code generation, and data export.
- **Context Engineering:** `compress_context()` with token-aware sentence extraction, `compute_query_complexity()` with TF-IDF metrics, and dynamic similarity thresholds.

### Feature Specifications
- **Key Bindings System:** Customizable keyboard shortcuts with encrypted storage, conflict detection, browser shortcut blocking, and import/export functionality.
- **Core AI:** Interactive chatbot, encrypted memory, conversation history, personalized context.
- **Productivity Tools:** Task, notes, password, clipboard managers, timer, weather, habit tracker, file/web search, document summarizer, memory search, daily briefing, email digest, GitHub manager.
- **Advanced AI/System:** AI Personality, proactive routines, rich terminal dashboard, multi-tasking holographic UI, simulated IoT control, vision system, system monitoring.
- **AI Productivity Methods:** AI Coding Assistance, AI Workflow Automation (async node-based flows), and AI Knowledge Management (SQLite + RAG).

## External Dependencies
- **requests**: HTTP client for API interactions.
- **cryptography**: For Fernet encryption.
- **ollama**: For local LLM support.
- **PyGithub**: For GitHub API integration.
- **chromadb**: Vector database for semantic conversation search.
- **SpeechRecognition & PyAudio**: For voice command processing.
- **rich & textual**: For enhanced terminal UI.
- **psutil**: For real-time system monitoring.
- **pillow & pytesseract**: For image processing and OCR.
- **bcrypt & pyotp**: For password hashing and 2FA/TOTP support.
- **flask**: Web server for the PWA.
- **Open-Meteo**: Weather forecasts.
- **DuckDuckGo**: Web search instant answers.
- **Frankfurter/ExchangeRate-API**: Currency conversion.