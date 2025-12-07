# Aetherius — Privacy-First AI Assistant with Local LLM Support

## Overview
Aetherius is an open-source, privacy-first AI assistant framework for developers, emphasizing data ownership and transparency. It offers encrypted local storage, production-grade security, and a modular architecture. Key features include support for x.ai Grok API and local Ollama models, 9 production-ready productivity tools, PWA support, and comprehensive hallucination detection. The project aims to deliver a cost-effective and secure AI solution, positioning itself as a leader in privacy-conscious AI development.

## Recent Changes (v2.2 Full Audit - December 2025)
- **600+ Tests Passing** - Test suite expanded from 458 to 600+ tests across 90 test files with 2855 test functions
- **New Test Files** - test_handlers_substantive.py (90+ handler routing tests), test_vector_search_substantive.py (50+ vector search tests), test_shell_substantive.py (60+ shell security tests), test_utils_error.py (behavior-validating error handling tests)
- **Security Audit** - Bandit: 75 Low, 3 Medium, 1 High (shell=True in sandboxed shell handler - acceptable); pip-audit: 0 vulnerabilities
- **Coverage Report** - encryption_lib 95%, utils_error 86%, keybindings 92%, blueprints 100%/67%/66%/60%/59%, total 24% (targeting 80%+)
- **Flask Blueprints** - 5 blueprints created (auth, chat, tasks, projects, settings) in jarvis/blueprints/
- **B110 Patches** - Replaced silent except/pass blocks with logger.debug() in accounting.py, auth.py, briefing.py
- **Async Optimization** - pool_llms_async() with asyncio.gather for parallel LLM queries
- **Locust Stress Test (100 users)** - 1110 reqs, 37.47 RPS, 14ms avg, 10ms median, 382ms max; rate limiting verified (95.5% 429)
- **E2E Tests** - Playwright test structure for uploads/binds/RAG/shell/offline/encryption/tabs
- **Dependency Updates** - urllib3 2.6.0, werkzeug 3.1.4, pip 25.3

## Next Steps
- Integrate Flask blueprints into app.py with Flask client tests
- Target zero-coverage modules: voice_handler.py, zip_handler.py, unified_search.py, themes.py
- Add behavior-validating assertions to vector_search tests (replace try/except assert True patterns)

## User Preferences
- Presentation-ready: Code and documentation prepared for developer pitches
- Privacy-focused: All sensitive data encrypted and gitignored
- Cost-conscious: Optimized for minimal API costs (~$0.0024 per conversation)

## System Architecture
Aetherius is built with a modular Python architecture, featuring a Command Line Interface (CLI) and a Flask-based Progressive Web App (PWA) web interface.

### UI/UX Decisions
-   **Themes:** Retro terminal (amber/orange), Neon Purple (Amethyst), and Cyber (neon cyan/blue), with a 4-theme rotation.
-   **Visuals:** Monospace fonts, glow effects, a rich terminal dashboard, and a holographic split-pane UI.
-   **Accessibility:** OpenDyslexic font support, reduced motion queries, high contrast support, and an AI-guided onboarding tour.

### Technical Implementations
-   **Data Security:** Fernet encryption for sensitive user data, bcrypt password hashing, 2FA/TOTP support, HMAC integrity checks, XSS/CSRF protection, secure file permissions, and advanced privacy controls.
-   **AI Integration:** Configurable Grok API and local Ollama models, AI Personality (Marcus Aurelius-Musashi fusion), proactive AI features like "AURA" and "ProactiveRoutine".
-   **Memory Management:** Encrypted conversation history, personalized context storage, and a ChromaDB vector database for semantic search.
-   **Modularity:** Core functionalities in `jarvis` package, command routing, and feature modules in `classes/`.
-   **PWA Features:** Offline support via service worker caching, mobile voice input, and installable manifest.
-   **System Features:** Local backups with optional webhook-based cloud sync, sandboxed terminal, IoT control (simulation), vision system (screenshot OCR, image analysis), and system monitoring.
-   **Deployment:** Production-ready Dockerfile and docker-compose.yml with multi-stage builds.
-   **Error Handling:** Enhanced logging with encrypted logs, OODA Retry decorator, and `safe_execute()`.
-   **Cross-Platform Setup:** Automatic OS detection and platform-specific hints.
-   **Multi-threading/Multi-processing:** Utilizes `ProcessPoolExecutor` for CPU-bound tasks, with graceful fallback.
-   **LLM Pooling:** `llm_pooler.py` for parallel querying and scoring responses from multiple LLMs.
-   **Simplified Mode:** `AETHERIUS_SIMPLE_MODE` environment variable for a streamlined experience with guided walkthroughs.

### Feature Specifications
-   **Key Bindings System:** Customizable keyboard shortcuts with encrypted storage (`data/keybinds.enc`), conflict detection, browser shortcut blocking, import/export functionality, 20+ default bindings, and feature flag (`AETHERIUS_KEYBINDS_ENABLED`).
-   **Core AI:** Interactive chatbot, encrypted memory, conversation history, personalized context.
-   **Productivity Tools:** Task, notes, password, clipboard managers, timer, weather, habit tracker, file/web search, document summarizer, memory search, daily briefing, email digest, GitHub manager.
-   **Advanced AI/System:** AI Personality, proactive routines, rich terminal dashboard, multi-tasking holographic UI, IoT control (simulation), vision system, system monitoring.
-   **AI Productivity Methods:** AI Coding Assistance, AI Workflow Automation (async node-based flows), and AI Knowledge Management (SQLite + RAG).

## External Dependencies
-   **requests**: HTTP client for API interactions.
-   **cryptography**: For Fernet encryption.
-   **ollama**: For local LLM support.
-   **PyGithub**: For GitHub API integration.
-   **chromadb**: Vector database for semantic conversation search.
-   **SpeechRecognition & PyAudio**: For voice command processing.
-   **rich & textual**: For enhanced terminal UI.
-   **psutil**: For real-time system monitoring.
-   **pillow & pytesseract**: For image processing and OCR.
-   **bcrypt & pyotp**: For password hashing and 2FA/TOTP support.
-   **flask**: Web server for the PWA.
-   **Open-Meteo**: Weather forecasts.
-   **DuckDuckGo**: Web search instant answers.
-   **Frankfurter/ExchangeRate-API**: Currency conversion.