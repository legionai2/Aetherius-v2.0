# Upgrade Guide

## v2.2 → v2.3

### New Features

#### VT320 Terminal UI Redesign
Complete modular CSS/JS architecture for retro terminal aesthetic.

**Files Added:**
- CSS: terminal-theme.css, sidebar.css, messages.css, command-bar.css, toast.css, responsive.css
- JS: sidebar.js, keyboard-commands.js, toast.js, message-actions.js, rich-content.js, responsive.js

**Migration:**
No migration needed. New UI loads automatically.

#### Context Engineering
Advanced context compression and query complexity analysis.

**New Functions:**
- `compress_context()` - Token-aware sentence extraction
- `compute_query_complexity()` - TF-IDF-inspired metrics
- `dynamic_threshold()` - Adjusts similarity based on query complexity

**Environment Variables:**
```bash
AETHERIUS_DYNAMIC_THRESHOLD=true  # Enable (default)
AETHERIUS_DYNAMIC_THRESHOLD=false # Disable
```

#### Workflow Orchestration
Multi-step AI workflows with retry logic and human-in-the-loop escalation.

**API Endpoints:**
- `GET /api/settings/workflow/config`
- `GET /api/settings/workflow/chains`
- `POST /api/settings/workflow/run`
- `GET /api/settings/workflow/escalations`
- `POST /api/settings/workflow/approve`
- `POST /api/settings/workflow/deny`

---

## v2.1 → v2.2

### New Features

#### Comprehensive Testing
3,067 tests collected with comprehensive coverage across all modules.

**New Test Files:**
- test_handlers_comprehensive.py (140 tests)
- test_vector_search_comprehensive.py (90+ tests)
- test_voice_handler_comprehensive.py (50+ tests)
- test_zip_handler_comprehensive.py (50+ tests)
- test_unified_search_comprehensive.py (60+ tests)

**Run Tests:**
```bash
pytest tests/ -v
```

#### Flask Blueprints
5 modular blueprints with dependency injection.

**Blueprints:**
- auth_bp - Authentication routes
- chat_bp - Chat and AI routes
- tasks_bp - Task management routes
- projects_bp - Project management routes
- settings_bp - Settings and configuration routes

#### Performance Optimizations

**Async LLM Pooling:**
```python
from jarvis.classes.llm_pooler import pool_llms_async
responses = await pool_llms_async(prompt, providers=['grok', 'ollama'])
```

**Caching:**
```python
from jarvis.utils.cache import cached_query
result = cached_query(key, ttl=300)  # 5-minute TTL
```

---

## v2.0 → v2.1

### New Features

#### Key Bindings System
Customizable keyboard shortcuts with encrypted storage.

**Setup:**
```bash
# Enable (default)
export AETHERIUS_KEYBINDS_ENABLED=1

# Disable if needed
export AETHERIUS_KEYBINDS_ENABLED=0
```

**Default Shortcuts:**
| Binding | Action |
|---------|--------|
| Ctrl+K | Quick chat (focus input) |
| Ctrl+1-5 | Switch tabs |
| Ctrl+Shift+T | New task |
| Ctrl+Shift+N | New note |
| Ctrl+M | Voice input |
| Ctrl+Enter | Send message |

**API Endpoints:**
- `GET/POST /api/settings/keybinds` - CRUD operations
- `POST /api/settings/keybinds/validate` - Validate binds
- `GET /api/settings/keybinds/export` - Export JSON
- `POST /api/settings/keybinds/import` - Import JSON

**Migration:**
No migration needed. Key bindings initialize with safe defaults on first use.

---

## v1.x → v2.0

### Breaking Changes
None for standard usage. Advanced API users see below.

### Environment Variable Renames
The following variables have been renamed for branding consistency:

| Old Name | New Name | Status |
|----------|----------|--------|
| `JARVIS_USERNAME` | `AETHERIUS_USERNAME` | Deprecated (works with warning) |
| `JARVIS_PASSWORD` | `AETHERIUS_PASSWORD` | Deprecated (works with warning) |

**Migration:**
```bash
# Old (deprecated, still works)
export JARVIS_USERNAME="admin"
export JARVIS_PASSWORD="secret"

# New (recommended)
export AETHERIUS_USERNAME="admin"
export AETHERIUS_PASSWORD="secret"
```

### Migration Steps

1. **Environment Variables**
   ```bash
   # New in v2.0
   export AETHERIUS_SIMPLE_MODE=true  # Default, safe for most users
   export AETHERIUS_COMPAT_MODE=1     # Enable v1.x API shims
   ```

2. **Deprecated Functions**
   ```python
   # Old (v1.x) - still works with COMPAT_MODE=1
   from jarvis.utils import get_ai_response
   
   # New (v2.0+) - preferred
   from jarvis.utils import query_ai
   ```

3. **Storage Format**
   - Automatic migration on first run
   - Backup created at `data/backup_v1/`

### For Fork Maintainers

```bash
# Test compatibility before merging upstream
pytest tests/test_compat.py -v

# Check for deprecation warnings
python -W default::DeprecationWarning -c "import jarvis"
```
