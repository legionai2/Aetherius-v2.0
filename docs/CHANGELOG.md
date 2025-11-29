# Changelog

All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and [SemVer](https://semver.org/).

## [2.0.0] - 2025-11-29

### Added
- Simple Mode with AETHERIUS_SIMPLE_MODE toggle
- LLM Pooler for multi-provider aggregation
- Marcus Aurelius-Musashi warrior-sage persona
- Feature flags via environment variables
- Backward compatibility shims for v1.x APIs

### Changed
- Condensed persona responses (20 → 7 lines)
- Usage logging moved to /tmp

### Deprecated
- `get_ai_response()` → Use `query_ai()` (removal: v3.0)
- `old_storage_format` → Use `storage.save()` (removal: v3.0)

### Security
- Zero-trust API key handling via env vars only

## [1.5.0] - 2025-11-28

### Added
- FTS5 conversation search
- Vision consent system
- Configurable wake words
