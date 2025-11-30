# Aetherius — Privacy-First AI Assistant with Local LLM Support

## Overview
Aetherius is a privacy-first AI assistant framework designed for developers, emphasizing data ownership and open-source transparency. It features encrypted local storage, production-grade security, a modular architecture, and supports both x.ai Grok API and local Ollama models for offline AI capabilities. The project includes 9 production-ready productivity tools, Progressive Web App (PWA) support, and comprehensive hallucination detection.

## User Preferences
- Presentation-ready: Code and documentation prepared for developer pitches
- Privacy-focused: All sensitive data encrypted and gitignored
- Cost-conscious: Optimized for minimal API costs (~$0.0024 per conversation)

## System Architecture
Aetherius is built with a modular Python architecture, utilizing a CLI and a Flask-based PWA web interface with a retro terminal aesthetic.

### UI/UX Decisions
- **Themes:** Retro terminal (amber/orange), Neon Purple (Amethyst), and Cyber (neon cyan/blue), with a 4-theme rotation.
- **Visuals:** Monospace fonts, glow effects, rich terminal dashboard, and a holographic split-pane UI.
- **Accessibility:** OpenDyslexic font, reduced motion queries, high contrast support, and an AI-guided onboarding tour.

### Technical Implementations
- **Data Security:** Fernet encryption for sensitive user data, bcrypt password hashing, 2FA/TOTP support, HMAC integrity checks, XSS/CSRF protection, secure file permissions, and advanced privacy controls including secure data wiping.
- **AI Integration:** Supports Grok API (configurable model) and local Ollama models. Features an AI Personality (Marcus Aurelius-Musashi fusion warrior-sage) and proactive AI capabilities like "AURA" for context-aware learning and "ProactiveRoutine" for scheduled briefings.
- **Memory Management:** Encrypted conversation history, personalized context storage, and vector database (ChromaDB) for semantic conversation search.
- **Modularity:** Organized into a `jarvis` package with core functionalities in `utils.py`, command routing in `handlers.py`, and feature modules in `classes/`.
- **PWA Features:** Offline support via service worker caching, mobile voice input, and installable manifest.
- **System Features:** Local backups with optional webhook-based cloud sync, sandboxed terminal emulator with command whitelisting, IoT control (simulation), vision system (screenshot OCR, image analysis), and system monitoring.
- **Deployment:** Production-ready Dockerfile and docker-compose.yml with multi-stage builds.

### Feature Specifications
- **Core AI:** Interactive chatbot, encrypted memory, conversation history, personalized context.
- **Productivity Tools:** Task, notes, password, clipboard managers, timer, weather, habit tracker, file/web search, document summarizer, memory search, daily briefing, email digest, GitHub manager.
- **Advanced AI/System:** AI Personality, proactive routines, rich terminal dashboard, multi-tasking holographic UI, IoT control (simulation), vision system (screenshot OCR, image analysis), system monitoring.

## Recent Changes
- 2025-11-30: **MULTIPROCESSING FOR CPU TASKS**
  - CPU Pool: Shared ProcessPoolExecutor with min(4, cpu_count) workers
  - Vision OCR: Runs pytesseract in separate process (30s timeout)
  - Notes Search: Parallel TF-IDF scoring for 50+ notes
  - Vector Search: Batch similarity computation for 100+ documents
  - Graceful Fallback: All modules fall back to single-threaded on errors
  - Privacy Safe: Only decrypted slices leave main process during queries
  - Tests: 19 tests in test_multiprocessing.py (18 passed, 1 skipped)
  - Env Vars: AETHERIUS_CPU_TIMEOUT (default 30s)
  - Total: ~180 lines (cpu_pool.py + module updates)

- 2025-11-29: **AUTO-SAVE FEATURE**
  - SaveManager: Background thread for automatic saves every 5 mins (configurable)
  - Fernet Encryption: All saves encrypted with AES-128-CBC in data/autosave.enc
  - Env Vars: AETHERIUS_AUTO_SAVE (enable/disable), AETHERIUS_AUTO_SAVE_INTERVAL (seconds)
  - Singleton: get_save_manager() with auto_save()/auto_load() helpers
  - OODA Retry: Uses @ooda_retry for reliable saves with exponential backoff
  - Callbacks: on_save() hooks for post-save actions
  - **Crash Recovery**: Lock file detection, backup rotation (3 backups), user confirmation
  - **OODA Recovery Cycle**: Observe (check lock), Orient (find backup), Decide (confirm), Act (restore)
  - Tests: 18 tests in test_auto_save.py, 92% module coverage
  - Documentation: SETUP.md auto-save guide, TESTING.md test suite section
  - Total: ~145 lines (save_manager.py + tests)

- 2025-11-29: **BUG-CATCHING SPIDERWEBS (ERROR HANDLING & LOGGING)**
  - Enhanced Logger: jarvis/logger.py with AETHERIUS_LOG_LEVEL env var (DEBUG/INFO/WARNING/ERROR)
  - Fernet Encryption: EncryptedFileHandler with privacy-first encrypted logs
  - OODA Retry: @ooda_retry decorator with exponential backoff (Observe->Orient->Decide->Act)
  - Safe Execute: safe_execute() wrapper returns (success, result_or_error) tuples
  - LLM Pooler Update: Added OODA logging + offline fallback detection to llm_pooler.py
  - Tests: 18 tests in test_error_handling.py (logger, retry, safe_execute, offline)
  - Documentation: SETUP.md logging guide, TESTING.md error handling section
  - Total: ~140 lines, 82% logger.py coverage

- 2025-11-29: **CROSS-PLATFORM AUTO-SETUP**
  - OS Detection: detect_os() for macOS/Linux/Windows via sys.platform (offline-first)
  - Package Managers: Linux detection for apt/dnf/yum/pacman/zypper
  - Platform Hints: brew (macOS), apt (Linux), winget (Windows) install commands
  - Security Warnings: sudo for Linux, Homebrew for macOS
  - OODA Resolution: Observe/Orient/Decide/Act workflow for missing tools
  - AETHERIUS_PLATFORM: Env var override in auto_setup.py and install.sh
  - Tests: 34 tests (15 cross-platform + 19 auto-setup), 83% module coverage
  - Documentation: SETUP.md platform table, TESTING.md cross-platform section
  - Total: ~200 lines (within 250 budget)

- 2025-11-29: **HIGH-PRIORITY AI PRODUCTIVITY METHODS**
  - AI Coding Assistance: dev_tools.py with CodeAssistant using Ollama + OODA tactics (100 lines)
  - AI Workflow Automation: workflow.py with WorkflowEngine async node-based flows (156 lines)
  - AI Knowledge Management: knowledge.py with KnowledgeManager SQLite + RAG (158 lines)
  - UX Integration: knowledge_block() added to Dashboard and AetherShell
  - Tests: 20 pytest tests covering all features (tests/test_ai_productivity.py)

- 2025-11-29: **SMALL UNIT TACTICS INTEGRATION**
  - Tactics Dataset: 50 examples from US Army FM 3-21.8 / USMC MCDP-1 (OODA, bounding overwatch, patrol formations, ambush techniques)
  - Fine-Tuning: load_tactics_dataset() and finetune_with_tactics() in learning.py
  - Tactical RAG: rag_tactics() for semantic strategy query retrieval in notes.py
  - Philosophy: 10 tactical_wisdom quotes with get_tactical_quote() method
  - Shortcuts: 'tactics' and 'tac' commands for quick tactical wisdom
  - Tests: 10 pytest tests covering dataset, fine-tuning, RAG, philosophy, shortcuts

- 2025-11-29: **BACKWARD COMPATIBILITY MITIGATIONS**
  - SemVer Enforcement: VERSIONING.md with semantic versioning rules
  - GitHub Actions: .github/workflows/version-check.yml for conventional commits
  - Deprecation Layer: jarvis/compat.py with @deprecated decorator, query_ai() shim
  - Feature Flags: AETHERIUS_COMPAT_MODE, AETHERIUS_EXPERIMENTAL env toggles
  - Documentation: CHANGELOG.md, UPGRADE.md with v1.x→v2.0 migration guide
  - Compatibility Tests: tests/test_compat.py (11 tests) for fork scenarios
  - Core Modules: Added warnings import and COMPAT_MODE to utils.py, storage.py
  - Community: Updated CONTRIBUTING.md with conventional commits guidelines

- 2025-11-29: **SIMPLIFICATION PASS**
  - Simple Mode: AETHERIUS_SIMPLE_MODE env var (defaults true) gates all advanced features
  - Shortcuts: shortcuts.py (~165 lines) with q/p/t/n/w/walk aliases
  - Command Gating: 50+ advanced keywords blocked (github, dashboard, iot, vision, shell, etc.)
  - First Run: Auto-shows welcome + quick-start guide for new users
  - Walkthrough: Interactive 'walk' command with step-by-step tutorial
  - Pool/Sim Gating: LLM pooler and sim reflection blocked in simple mode
  - Dynamic Help: Shows only available commands based on mode
  - Condensed Persona: Reduced from 20 to 7 lines for faster responses
  - Usage Logging: Moved to /tmp for zero repo pollution

- 2025-11-29: **LLM POOLER PROTOTYPE**
  - Multi-LLM Aggregation: llm_pooler.py for parallel querying OpenAI, Anthropic, Grok, Gemini
  - Scoring System: Ranks responses by length, keyword matches, structure
  - Zero-Trust Keys: API keys via env vars only (OPENAI_API_KEY, ANTHROPIC_API_KEY, XAI_API_KEY, GEMINI_API_KEY)
  - Parallel Execution: ThreadPoolExecutor for concurrent API calls
  - Usage: pool_llms(prompt, providers=['grok']) returns ranked responses with metrics
  - 84 lines total, no new dependencies

- 2025-11-29: **AURELIUS-MUSASHI PERSONA**
  - Warrior-Sage Persona: Replaced British butler with Marcus Aurelius-Musashi fusion
  - Persona Traits: Stoic composure, no-mind (mushin), strategic flow, direct speech
  - Fusion Quotes: 25 new quotes covering mastery, discipline, resilience, action
  - Philosophy: Added get_fusion_quote() + Book of Five Rings to philosophy.py
  - ~75 lines changed, all 21 tests passing

- 2025-11-29: **UI/UX FIXES**
  - Keyboard Zoom: viewport meta prevents zoom on mobile input focus
  - File Upload: /api/upload endpoint with allowed extensions validation
  - Chat Buttons: Send/Cancel/Retry with setLastMessage wiring
  - Session Logs: log_session() + get_session_logs() for analytics
  - Neon Hacker Theme: Blue neon + orange cyberpunk unified theme
  - Feature Dropdown: Quick Tools dropdown menu in navigation
  - New Tests: 11 tests in tests/test_uiux_fixes.py

- 2025-11-29: **v2.0 INTEGRATIONS**
  - RAG for Notes: rag_notes() with semantic search + Ollama generation
  - Fine-Tuning UI: Enhanced finetune_form() with metrics logging and status panel
  - Datasette-like Queries: query_db() with zero-trust strict regex parsing
  - Security: Blocks UNION/OR/AND/DROP/etc, validates field-op-value patterns only
  - New Tests: 11 integration tests in tests/test_v20_integrations.py

- 2025-11-29: **AURA/CURIOSITY STABILITY**
  - AURA Chains: run_chain() for multi-step workflows with error recovery
  - Curiosity Guards: calculate_confidence() + guarded_spark() with thresholds
  - Fine-Tuning Hooks: ollama_finetune() with zero-trust data handling
  - Dashboard UI: finetune_form() hook for local model tweaks
  - New Tests: 10 integration tests in tests/test_aura_curiosity.py

- 2025-11-29: **DEPENDENCY REDUCTION**
  - Replaced sklearn TF-IDF with native collections.Counter in notes.py
  - Removed scikit-learn (~150MB) from requirements.txt
  - Created install.sh one-click setup (Linux/macOS/Windows WSL)
  - Enhanced SETUP.md with video placeholders, mobile PWA setup

- 2025-11-29: **SIMULATED NON-ROADMAP FEATURES**
  - Tron Mode: Enhanced grid animation with pulse effects in theme.css
  - Neon Purple: Amethyst haze overlay, existing accessibility support
  - Void Pup Errors: Meme error messages by severity in utils_error.py
  - Self-Build Meta: SHELL_EXAMPLES.md with git/pytest automation
  - Research Mode: research_handler.py for interactive curation
  - New Tests: 13 integration tests in tests/test_nonroadmap_features.py

- 2025-11-29: **v3.0+ FUTURE VISION FEATURES**
  - Federated Learning: learning.py with differential privacy, OpenMined sim
  - Blockchain Audit: audit.py with WORM append-only logs, chain verification
  - Edge/IoT Support: iot_handler.py with Home Assistant API, voice commands
  - Multi-Language: i18n.py + locale/ (Spanish, French, German translations)
  - Enterprise SaaS: saas.py with multi-tenancy, pricing tiers, workspaces
  - New Tests: 23 integration tests in tests/test_v30_features.py

- 2025-11-29: **v2.0 PLANNED FEATURES FOUNDATION**
  - Plugin Marketplace: plugin_manager.py with sandboxed execution, security scans
  - Multi-User RBAC: auth.py with admin/user/guest roles, workspace isolation
  - Kubernetes Deployment: deploy/helm/ and deploy/k8s/ manifests with Redis fallback
  - React Native Apps: mobile/ with Capacitor config for iOS/Android
  - WebRTC Voice: voice_handler.py with local STT/TTS, VAD for pause/resume
  - Email Integration: email_integration.py with OAuth stubs, offline queue
  - Analytics Dashboard: Enhanced analytics.py with patterns, summaries, AI recs
  - New Tests: 26 integration tests in tests/test_v20_features.py (40 total v1.5+v2.0)

- 2025-11-29: **v1.5 IN-PROGRESS FEATURES FOUNDATION**
  - FTS5 Search: `search_conversations()` with text search in storage.py
  - Conversation Archiving: `archive_old_conversations()` for old data management
  - Vision Consent: `give_consent()`/`revoke_consent()` for privacy-first AI
  - Configurable Wake Words: ["aetherius", "aether", "jarvis"] with helpers
  - New Tests: 14 integration tests in tests/test_v15_features.py

## External Dependencies
- **requests**: HTTP client for API interactions (Grok, Open-Meteo, GitHub).
- **cryptography**: For Fernet encryption.
- **ollama**: For local LLM support.
- **PyGithub**: For GitHub API integration.
- **chromadb**: Vector database for semantic conversation search.
- **SpeechRecognition & PyAudio**: For voice command processing.
- **rich & textual**: For enhanced terminal UI and TUI capabilities.
- **psutil**: For real-time system monitoring.
- **pillow & pytesseract**: For image processing and OCR.
- **bcrypt & pyotp**: For password hashing and 2FA/TOTP support.
- **flask**: Web server for the PWA.
- **Open-Meteo**: Weather forecasts (free API).
- **DuckDuckGo**: Web search instant answers (free API).
- **Frankfurter/ExchangeRate-API**: Currency conversion (free API).