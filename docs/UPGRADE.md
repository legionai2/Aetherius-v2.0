# Upgrade Guide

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
