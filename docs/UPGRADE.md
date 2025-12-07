# Upgrade Guide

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
