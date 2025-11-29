# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and [SemVer](https://semver.org/).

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
