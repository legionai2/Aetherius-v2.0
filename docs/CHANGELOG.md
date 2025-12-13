# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and [SemVer](https://semver.org/).

## [2.3.0] - 2025-12

### Added
- **VT320 Terminal UI Redesign** - Full modular CSS/JS architecture for retro terminal aesthetic
  - 6 CSS files: terminal-theme, sidebar, messages, command-bar, toast, responsive
  - 6 JS files: sidebar, keyboard-commands, toast, message-actions, rich-content, responsive
- **Responsive Sidebar Navigation** - Desktop: 80px collapsed / 240px expanded; Mobile: horizontal tabs
- **Keyboard Shortcuts** - Ctrl+B toggle sidebar, Ctrl+1-9 navigation, Ctrl+K command palette
- **Context Compression** - Token-aware sentence extraction preserving critical keywords
- **Query Complexity Analysis** - TF-IDF-inspired metrics (0.0-1.0 scoring)
- **Dynamic Threshold** - Adjusts similarity based on query complexity (0.10-0.30 bounds)
- **TacticalRAG Enhancements** - Hybrid search combining keyword + vector scores
- **VectorSearch Optimizations** - batch_add_conversations(), search_cached with LRU caching
- **Workflow Orchestration** - Multi-step AI workflows with retry logic and human-in-the-loop escalation
- **Pre-built Workflow Chains** - Research, Code Generation, Data Export chains
- **32 Performance Tests** - Comprehensive test coverage for context engineering features

### Changed
- **Mobile UI Fixes** - Single navigation bar, proper content padding (160px top)
- **App Header** - Hidden on mobile, visible on desktop
- **Input Buttons** - Larger touch targets (44px+) on mobile

### Fixed
- **Offline Mode Bug** - Fixed chat blueprint passing memory_store as offline_mode parameter

## [2.2.0] - 2025-12

### Added
- **3,067 Tests Collected** - Massive test suite expansion across all modules
- **274+ Core Tests Passing** - keybindings (107), blueprints, storage, encryption, handlers
- **5 Flask Blueprints** - auth, chat, tasks, projects, settings with dependency injection
- **New Comprehensive Test Files**:
  - test_handlers_comprehensive.py (140 tests)
  - test_vector_search_comprehensive.py (90+ tests)
  - test_voice_handler_comprehensive.py (50+ tests)
  - test_zip_handler_comprehensive.py (50+ tests)
  - test_unified_search_comprehensive.py (60+ tests)

### Security
- **Security Audit Clean** - Bandit: 82 Low, 4 Medium, 0 High
- **pip-audit** - 0 vulnerabilities
- **Stress Testing** - Locust: 1110 reqs, 37.47 RPS, 14ms avg, 382ms max (100 users)

### Changed
- **Async LLM Pooling** - asyncio.gather for parallel API calls
- **In-Memory Caching** - LRU cache with TTL for hot paths
- **Disk Caching** - Encrypted SQLite cache for persistent data

## [2.1.0] - 2025-11

### Added
- **Key Bindings System** - Customizable keyboard shortcuts with encrypted storage
- **Multi-Key Combos** - Ctrl+Shift+K, Alt+Ctrl+F, etc.
- **Encrypted Storage** - Bindings stored in `data/keybinds.enc`
- **Conflict Detection** - Visual popup warnings for binding conflicts
- **Import/Export** - Share bindings as JSON files
- **Real-Time Preview** - Test bindings without saving
- **Browser Safety** - Reserved shortcuts blocked (Ctrl+T, Ctrl+W, etc.)
- **20+ Default Bindings** - Ctrl+K quick chat, Ctrl+1-5 tabs, etc.

### API
- `GET/POST /api/settings/keybinds` - CRUD operations
- `POST /api/settings/keybinds/validate` - Validate binds
- `GET /api/settings/keybinds/export` - Export JSON
- `POST /api/settings/keybinds/import` - Import JSON

## [2.0.0] - 2025-11-29

### Added
- Simple Mode with AETHERIUS_SIMPLE_MODE toggle
- LLM Pooler for multi-provider aggregation (llm_pooler.py)
- Marcus Aurelius-Musashi warrior-sage persona
- Feature flags via environment variables
- Backward compatibility shims for v1.x APIs (jarvis/compat.py)
- AI Coding Assistance with CodeAssistant (dev_tools.py)
- AI Workflow Automation with WorkflowEngine (workflow.py)
- AI Knowledge Management with KnowledgeManager (knowledge.py)
- Small Unit Tactics dataset (50 entries from FM 3-21.8)
- Tactical RAG with rag_tactics() in notes.py
- Tactical quotes with get_tactical_quote() in philosophy.py
- Command shortcuts (q/p/t/n/w/walk) in shortcuts.py
- knowledge_block() integration in Dashboard and AetherShell

### Changed
- Condensed persona responses (20 → 7 lines)
- Usage logging moved to /tmp
- Replaced sklearn TF-IDF with native Counter

### Deprecated
- `get_ai_response()` → Use `query_ai()` (removal: v3.0)
- `old_storage_format` → Use `storage.save()` (removal: v3.0)

### Security
- Zero-trust API key handling via env vars only
- OODA-based strategic code review patterns

## [1.5.0] - 2025-11-28

### Added
- FTS5 conversation search
- Vision consent system
- Configurable wake words
