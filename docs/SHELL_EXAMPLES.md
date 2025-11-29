# Aether Shell Examples

Self-modification and automation examples for Aetherius.

## Self-Update Commands

```bash
# Pull latest updates
shell git pull origin main

# Update dependencies
shell pip install -r requirements.txt --upgrade

# Run tests after update
shell pytest tests/ -q
```

## Code Generation

```bash
# Generate new module template
shell python -c "print('# New Module\nclass NewFeature:\n    pass')" > jarvis/classes/new_feature.py

# Add to __init__.py
shell echo "from .new_feature import NewFeature" >> jarvis/classes/__init__.py
```

## Database Operations

```bash
# Backup database
shell cp data/jarvis.db data/jarvis_backup_$(date +%Y%m%d).db

# Vacuum database
shell sqlite3 data/jarvis.db "VACUUM;"
```

## Monitoring

```bash
# Check disk usage
shell df -h .

# Memory status
shell free -h

# Process list
shell ps aux | grep python
```

## Security Note

Aether Shell uses command whitelisting for safety. Only approved commands execute.
