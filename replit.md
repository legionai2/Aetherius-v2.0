# Aetherius — Privacy-First AI Assistant with Local LLM Support

## Overview
Aetherius is an open-source, privacy-first AI assistant framework for developers, emphasizing data ownership and transparency. It offers encrypted local storage, production-grade security, and a modular architecture. Key features include support for x.ai Grok API and local Ollama models, 9 production-ready productivity tools, PWA support, and comprehensive hallucination detection. The project aims to deliver a cost-effective and secure AI solution, positioning itself as a leader in privacy-conscious AI development.

## Recent Changes (v2.3 Performance Optimization - December 2025)
- **Context Compression Optimization** - Refactored compress_context() for 69% speedup
  - Changed from runtime regex compilation to pre-compiled patterns
  - Frozenset keyword matching with proper word boundary detection
  - Results: 1.17ms → 365μs avg (well under 500μs target)
- **pytest-benchmark Integration** - 11 benchmark tests for key functions
  - OODA_loop: 4.4μs avg (227K ops/sec)
  - Query complexity: 13.8μs avg
  - Chat processing: 19.2μs avg
  - Guardrails check: 38.9μs avg
  - Workflow ChainNode: 248μs avg
  - Context compression: 365μs avg (optimized)
- **Locust Load Testing** - API stress testing with 50 users
  - Endpoints: /api/chat, /api/shell/execute, /api/settings/workflow/run
  - Metrics: RPS, latency (avg/95th), error rate
  - Run: `locust -f tests/locustfile.py --headless -u 50 -r 5 -t 60s --host=http://127.0.0.1:5000`
- **Run Commands**:
  - Benchmarks: `pytest tests/test_benchmarks.py --benchmark-only -v`
  - JSON report: `pytest tests/test_benchmarks.py --benchmark-only --benchmark-json=results.json`

## Previous Changes (v2.3 Streaming & Mini-Games - December 2025)
- **SSE Streaming Verbose Mode** - Real-time streaming of OODA phases and guardrail checks during chat
  - New `/api/chat/stream` endpoint with Server-Sent Events
  - Frontend progress div shows: Observe → Orient → Guardrails → Decide → Act phases
  - Toggleable via Settings > System Settings > Verbose Mode
- **Mini-Games Timer Fix** - Changed trigger from 10s to 60s for better UX
  - Added debug logging: `console.log('Buffer elapsed:', time)`
  - Games: VoidPup, Fishing, Galaga still functional
- **Coverage Configuration** - Created `.coveragerc` with proper settings
  - 113 tests passing, 12% baseline coverage
  - Parallel execution and multiprocessing support

## Previous Changes (v2.3 Test Coverage Expansion Phase 2 - December 2025)
- **test_vector_search_comprehensive.py** - 55 tests for vector search (SQLiteVectorFallback, TacticalRAG, VectorSearch, context compression)
- **test_reasoning_manager_comprehensive.py** - 57 tests for OODA reasoning (RiskLevel, ReasoningContext, assess_risk, OODA_loop, meta_prompt_refine)
- **test_api_endpoints.py** - 47 tests for API blueprints (auth, chat, tasks, security, XSS/SQL injection prevention)
- **test_api_integration.py** - 19 integration tests for cross-module workflows
- **353 Total Tests** - All passing with proper assertions and cleanup fixtures

## Previous Changes (v2.3 Test Coverage Expansion Phase 1 - December 2025)
- **test_key_manager_comprehensive.py** - 65 tests for encryption key management (generation, storage, rotation, PBKDF2, password encryption)
- **test_llm_pooler_comprehensive.py** - 46 tests for multi-LLM pooling (API calls, scoring, async operations, guardrails)
- **test_workflow_comprehensive.py** - 64 tests for workflow orchestration (ChainNode, WorkflowChain, OODA execution, escalation)

## Previous Changes (v2.3 Security Hardening - December 2025)
- **PBKDF2 Key Derivation** - Password-derived encryption with 600,000 iterations, 32-byte salt (OWASP 2023 compliant)
- **JWT Authentication** - Optional JWT tokens (15-min access, 7-day refresh), feature flag controlled
- **TOTP 2FA** - Two-factor authentication with pyotp, 10 single-use backup codes (bcrypt hashed)
- **RedactingFormatter** - Automatic PII/secret redaction in logs (passwords, API keys, emails, phone numbers)
- **Session Timeout** - 30-minute idle timeout with 1-minute warning, auto-logout
- **Security Headers** - X-Content-Type-Options, X-Frame-Options, X-XSS-Protection, Referrer-Policy, Cache-Control
- **CSP Headers** - Content Security Policy via Flask-Talisman (optional)
- **User-Based Rate Limiting** - Rate limits by username for authenticated users, IP for guests
- **Pydantic Validation** - Input validation models for all API endpoints
- **42 Security Tests** - Comprehensive test coverage for all security features

## Previous Changes (v2.3 Mobile UI Fixes - December 2025)
- **Mobile Navigation Fix** - Removed duplicate nav-tabs on mobile, single navigation bar now shows
- **Mobile Header Cleanup** - App header hidden on mobile, mobile tabs serve as primary navigation
- **Mobile Input Buttons** - Improved touch target sizes (44px+) and button positioning
- **Mobile Layout Padding** - Main content area properly padded for fixed mobile navigation (120px top)

## Previous Changes (v2.3 Context Engineering - December 2025)
- **Context Compression** - compress_context() function with token-aware sentence extraction, preserves critical keywords
- **Query Complexity Analysis** - compute_query_complexity() with TF-IDF-inspired metrics (0.0-1.0 scoring)
- **Dynamic Threshold** - dynamic_threshold() adjusts similarity based on query complexity (0.10-0.30 bounds, can be disabled via AETHERIUS_DYNAMIC_THRESHOLD=false)
- **TacticalRAG Enhancements** - hybrid_search combining keyword + vector scores, batch_add_tactics for bulk operations, search() returns threshold_used and query_complexity
- **VectorSearch Optimizations** - batch_add_conversations(), search_cached with LRU caching, parallel_similarity_search() with multiprocessing
- **32 Tests** - Comprehensive test coverage for context engineering features

## Previous Changes (v2.3 Workflow Orchestration - December 2025)
- **Workflow Orchestration with Chaining** - Multi-step AI workflows with retry logic and human-in-the-loop escalation
  - NodeStatus enum: PENDING, RUNNING, SUCCESS, FAILED, ESCALATED
  - ChainNode class: Retry logic with exponential backoff, escalation support
  - WorkflowChain class: Node chaining with history tracking, escalation callbacks
  - OrchestrationEngine: Pre-built chains and escalation queue management
- **Pre-built Workflow Chains**:
  - Research: RAG Search → Generate → Fact Check → Summarize
  - Code Generation: Generate → Validate → Add Tests
  - Data Export: Validate → Backup → Approve (HITL) → Encrypt → Export
- **Backend API Routes** (/api/settings/workflow/*): config, chains, run, escalations, approve/deny
- **Frontend Settings UI**: Orchestration settings panel with escalation modal
- **52 Tests**: Comprehensive test coverage for workflow orchestration

## Previous Changes (v2.3 UI Redesign - December 2025)
- **VT320 Terminal UI Redesign Complete** - Full modular CSS/JS architecture for retro terminal aesthetic
  - 6 CSS files: terminal-theme.css, sidebar.css, messages.css, command-bar.css, toast.css, responsive.css
  - 6 JS files: sidebar.js, keyboard-commands.js, toast.js, message-actions.js, rich-content.js, responsive.js, workflow.js
- **Responsive Sidebar Navigation** - Desktop: 80px collapsed / 240px expanded vertical sidebar; Mobile: horizontal top tabs
- **Keyboard Shortcuts** - Ctrl+B toggle sidebar, Ctrl+1-9 section navigation, Ctrl+K command palette
- **SidebarController Integration** - Seamless integration with existing switchTab() function

## Previous Changes (v2.2 Full Audit - December 2025)
- **3067 Tests Collected** - Test suite expanded with comprehensive test files for all zero-coverage modules
- **Flask Blueprint Integration Complete** - 5 blueprints (auth, chat, tasks, projects, settings) fully integrated with proper dependency injection
- **Security Audit Clean** - Bandit: 82 Low, 4 Medium, 0 High; pip-audit: 0 vulnerabilities
- **New Comprehensive Test Files**:
  - test_handlers_comprehensive.py (140 tests) - handlers.py at 59% coverage
  - test_vector_search_comprehensive.py (90+ tests)
  - test_voice_handler_comprehensive.py (50+ tests)
  - test_zip_handler_comprehensive.py (50+ tests)
  - test_unified_search_comprehensive.py (60+ tests)
- **274+ Core Tests Passing** - keybindings, blueprints, storage, aura, encryption, handlers all passing
- **Async Optimization** - pool_llms_async() with asyncio.gather for parallel LLM queries
- **Locust Stress Test (100 users)** - 1110 reqs, 37.47 RPS, 14ms avg, 10ms median, 382ms max

## Next Steps
- Continue increasing test coverage from 11% toward 80% target
- Add integration tests for end-to-end workflows
- Consider Playwright E2E testing for web interface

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