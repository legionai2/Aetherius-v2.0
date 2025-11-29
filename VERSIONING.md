# Aetherius Versioning Policy

## Semantic Versioning (SemVer 2.0.0)

Format: `MAJOR.MINOR.PATCH[-PRERELEASE]`

| Type | Trigger | Example |
|------|---------|---------|
| **MAJOR** | Breaking API changes, removed features | 2.0.0 → 3.0.0 |
| **MINOR** | New features (backward-compatible) | 2.0.0 → 2.1.0 |
| **PATCH** | Bug fixes, security patches | 2.0.0 → 2.0.1 |
| **PRERELEASE** | Beta/RC testing | 2.1.0-beta.1 |

## Commit Convention

Use conventional commits for auto-versioning:

- `feat:` → Minor bump (new feature)
- `fix:` → Patch bump (bug fix)
- `BREAKING CHANGE:` → Major bump
- `docs:`, `chore:`, `test:` → No version change

## Deprecation Policy

1. **Warning Phase**: 2 minor releases with `DeprecationWarning`
2. **Removal**: Next major release after warning phase
3. **Documentation**: All deprecations listed in CHANGELOG.md

## For Forks

When forking Aetherius:
1. Keep `__version__` in `jarvis/__init__.py` updated
2. Use `AETHERIUS_COMPAT_MODE=1` for legacy API support
3. Run `pytest tests/test_compat.py` before releasing
