# Aetherius Web API Documentation

## Overview
Aetherius provides a RESTful API for interacting with your AI assistant via HTTP requests. All endpoints require authentication via session cookies.

**Base URL:** `http://localhost:5000` (Development)  
**Authentication:** Session-based (login required)  
**Rate Limiting:** 200 requests/day, 50 requests/hour

---

## Authentication

### POST /login
Login to establish an authenticated session.

**Request Body:**
```json
{
  "username": "your_username",
  "password": "your_password"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Login successful"
}
```

**Response (401 Unauthorized):**
```json
{
  "error": "Invalid credentials"
}
```

---

## Chat & AI

### POST /api/chat
Send a message to Aetherius AI.

**Headers:** `Content-Type: application/json`

**Request Body:**
```json
{
  "message": "What's the weather like?"
}
```

**Response (200 OK):**
```json
{
  "response": "I'd be delighted to check the weather for you, Sir..."
}
```

**Response (429 Too Many Requests):**
```json
{
  "error": "Rate limit exceeded. Please try again later."
}
```

---

## Task Management

### GET /api/tasks
Get all tasks.

**Response (200 OK):**
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Buy groceries",
      "done": false,
      "priority": "high",
      "created": "2025-11-22T10:30:00Z"
    }
  ]
}
```

### POST /api/tasks/add
Create a new task.

**Request Body:**
```json
{
  "title": "Buy groceries",
  "priority": "high"
}
```

**Response (200 OK):**
```json
{
  "message": "Task added successfully",
  "task_id": 1
}
```

### POST /api/tasks/done
Mark a task as complete.

**Request Body:**
```json
{
  "task_id": 1
}
```

**Response (200 OK):**
```json
{
  "message": "Task marked as complete"
}
```

---

## Notes Management

### GET /api/notes
Get all notes.

**Response (200 OK):**
```json
{
  "notes": [
    {
      "id": 1,
      "content": "Meeting notes from today...",
      "timestamp": "2025-11-22T14:30:00Z",
      "tags": ["work", "important"]
    }
  ]
}
```

### POST /api/notes/add
Create a new note.

**Request Body:**
```json
{
  "content": "Meeting notes from today...",
  "tags": ["work", "important"]
}
```

**Response (200 OK):**
```json
{
  "message": "Note saved successfully",
  "note_id": 1
}
```

---

## Weather

### GET /api/weather
Get current weather forecast.

**Query Parameters:**
- `location` (optional): City name or coordinates

**Response (200 OK):**
```json
{
  "location": "San Francisco, CA",
  "temperature": "68°F",
  "condition": "Partly Cloudy",
  "forecast": "Sunny throughout the week..."
}
```

---

## Habits

### POST /api/habits/check
Check off a habit for today.

**Request Body:**
```json
{
  "habit": "exercise"
}
```

**Response (200 OK):**
```json
{
  "message": "Habit 'exercise' checked for today!",
  "streak": 5
}
```

### GET /api/habits/stats
Get habit statistics.

**Response (200 OK):**
```json
{
  "habits": [
    {
      "name": "exercise",
      "current_streak": 5,
      "best_streak": 12,
      "completion_rate": 0.83
    }
  ]
}
```

---

## Timer & Pomodoro

### POST /api/timer/start
Start a timer session.

**Request Body:**
```json
{
  "minutes": 25
}
```

**Response (200 OK):**
```json
{
  "message": "⏲️ Timer started for 25 minutes!"
}
```

### GET /api/timer/status
Get current timer status.

**Response (200 OK):**
```json
{
  "active": true,
  "remaining": 1200,
  "type": "pomodoro"
}
```

---

## Analytics

### GET /api/analytics/dashboard
Get analytics dashboard data.

**Response (200 OK):**
```json
{
  "total_messages": 156,
  "tasks_completed": 42,
  "habits_tracked": 8,
  "productivity_score": 87,
  "top_topics": ["coding", "productivity", "weather"],
  "insights": "Your productivity peaks at 10 AM..."
}
```

---

## Settings

### POST /api/theme/toggle
Toggle between light/dark theme.

**Request Body:**
```json
{}
```

**Response (200 OK):**
```json
{
  "success": true,
  "theme": "dark",
  "message": "Theme changed to dark"
}
```

### GET /api/onboarding/progress
Get onboarding progress.

**Response (200 OK):**
```json
{
  "completed": false,
  "current_step": 2,
  "total": 3,
  "steps": ["Welcome", "Setup Profile", "Learn Features"]
}
```

### POST /api/onboarding/progress
Update onboarding progress.

**Request Body:**
```json
{
  "action": "complete"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Onboarding completed!"
}
```

---

## Key Bindings (v2.1)

Customizable keyboard shortcuts with encrypted storage, conflict detection, and import/export.

### GET /api/settings/keybinds
Get all key bindings.

**Response:**
```json
{
  "bindings": {
    "quick_chat": {
      "action": "quick_chat",
      "bind": "ctrl+k",
      "description": "Open chat and focus input",
      "category": "navigation"
    }
  },
  "categories": {
    "navigation": "Navigation",
    "actions": "Actions",
    "custom": "Custom"
  },
  "enabled": true
}
```

### POST /api/settings/keybinds
Create a new key binding.

**Request Body:**
```json
{
  "action_id": "my_action",
  "bind": "ctrl+shift+m",
  "description": "My custom action",
  "category": "custom"
}
```

### PUT /api/settings/keybinds/:action_id
Update an existing binding.

**Request Body:**
```json
{
  "bind": "ctrl+shift+n",
  "force": false
}
```

### DELETE /api/settings/keybinds/:action_id
Delete a binding (defaults reset to original).

### POST /api/settings/keybinds/validate
Validate a bind without saving.

**Request Body:**
```json
{
  "bind": "ctrl+shift+k",
  "exclude_action": "quick_chat"
}
```

**Response:**
```json
{
  "valid": true,
  "normalized": "ctrl+shift+k",
  "conflicts": []
}
```

### POST /api/settings/keybinds/reset
Reset all bindings to defaults.

### GET /api/settings/keybinds/export
Export bindings as JSON file.

### POST /api/settings/keybinds/import
Import bindings from JSON.

**Request Body:**
```json
{
  "json": "{\"bindings\": {...}}",
  "merge": true
}
```

### Default Key Bindings

| Action | Default Binding | Description |
|--------|-----------------|-------------|
| quick_chat | Ctrl+K | Open chat, focus input |
| open_tasks | Ctrl+1 | Switch to Tasks tab |
| open_notes | Ctrl+2 | Switch to Notes tab |
| open_settings | Ctrl+3 | Switch to Settings tab |
| open_shell | Ctrl+4 | Switch to Shell tab |
| open_projects | Ctrl+5 | Switch to Projects tab |
| search | Ctrl+/ | Focus search input |
| new_task | Ctrl+Shift+T | Create new task |
| new_note | Ctrl+Shift+N | Create new note |
| voice_input | Ctrl+M | Toggle voice input |
| send_message | Ctrl+Enter | Send chat message |

### Reserved Browser Shortcuts

Blocked to prevent browser interference:
- `ctrl+t/n/w` - Tab/window management
- `ctrl+c/v/x/z` - Clipboard operations
- `ctrl+p/s/r` - Print/save/refresh
- `f5/f11/f12` - Refresh/fullscreen/devtools

### Feature Flag

```bash
AETHERIUS_KEYBINDS_ENABLED=0  # Disable
AETHERIUS_KEYBINDS_ENABLED=1  # Enable (default)
```

---

## Advanced Features (v2.0)

### VPN Control

**POST /api/vpn/connect**
```json
{
  "server": "US-East"
}
```

**POST /api/vpn/disconnect**
```json
{}
```

### Unified Feed

**GET /api/feed**  
Get aggregated content from multiple sources.

**POST /api/feed/refresh**  
Refresh all feed sources.

### Profile Sync

**GET /api/profile**  
Get synchronized profile data.

**POST /api/profile/sync**  
Sync profile across devices.

### Quick Share

**POST /api/share**
```json
{
  "content": "Check out this article...",
  "platform": "twitter"
}
```

### Backup & Sync

**POST /api/backup/create**  
Create encrypted backup.

**POST /api/backup/restore**
```json
{
  "backup_id": "backup_20251122_143000"
}
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Authentication required |
| 403 | Forbidden - Access denied |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |

---

## Rate Limiting

Default limits:
- **200 requests per day** per IP address
- **50 requests per hour** per IP address

When rate limit is exceeded, the API returns:
```json
{
  "error": "Rate limit exceeded. Please try again later."
}
```
HTTP Status: 429

---

## Security Best Practices

1. **Always use HTTPS in production**
2. **Store credentials in environment variables**
3. **Enable 2FA/TOTP for sensitive operations**
4. **Never commit API keys or passwords to version control**
5. **Regularly rotate encryption keys**

---

## Example Usage

### Python (requests)
```python
import requests

# Login
session = requests.Session()
session.post('http://localhost:5000/login', json={
    'username': 'your_username',
    'password': 'your_password'
})

# Send chat message
response = session.post('http://localhost:5000/api/chat', json={
    'message': 'Hello JARVIS'
})
print(response.json())
```

### JavaScript (fetch)
```javascript
// Login
await fetch('http://localhost:5000/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    username: 'your_username',
    password: 'your_password'
  }),
  credentials: 'include'
});

// Send chat message
const response = await fetch('http://localhost:5000/api/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  credentials: 'include',
  body: JSON.stringify({ message: 'Hello JARVIS' })
});
const data = await response.json();
console.log(data.response);
```

### cURL
```bash
# Login
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"your_username","password":"your_password"}' \
  -c cookies.txt

# Send chat message
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"message":"Hello JARVIS"}'
```

---

## Progressive Web App (PWA)

Aetherius supports PWA functionality:
- **Offline mode** via service worker caching
- **Installable** on mobile devices
- **Push notifications** for timers and reminders
- **Voice input** on supported browsers

### Service Worker Endpoints

**GET /service-worker.js**  
Service worker registration script.

**GET /manifest.json**  
PWA manifest with app metadata.

---

## Backward Compatibility (v2.0)

### Feature Flags

| Flag | Default | Description |
|------|---------|-------------|
| `AETHERIUS_SIMPLE_MODE` | `true` | Gates advanced features |
| `AETHERIUS_COMPAT_MODE` | `false` | Enables v1.x API shims |
| `AETHERIUS_DEBUG` | `false` | Verbose logging |

### Deprecated Functions

| Old Function | Replacement | Removal |
|-------------|-------------|---------|
| `get_ai_response()` | `query_ai()` | v3.0.0 |
| `jarvis_memory.enc` | `aetherius_memory.enc` | v3.0.0 |

### For Forks

```python
from jarvis import __version__, MIN_COMPAT_VERSION
from jarvis.compat import check_compat_version, query_ai

if not check_compat_version(MIN_COMPAT_VERSION, __version__):
    raise RuntimeError("Upgrade required")

response = query_ai("Hello")
```

---

## Changelog

### v2.0.0 (Current)
- ✅ Simple Mode for everyday users
- ✅ LLM Pooler for multi-provider aggregation
- ✅ Backward compatibility layer with deprecation warnings
- ✅ Feature flags for experimental features
- ✅ Conventional commits for auto-versioning

### v1.5.0
- ✅ FTS5 conversation search
- ✅ Vision consent system
- ✅ Configurable wake words

---

## Support

For issues or questions:
- **GitHub Issues:** [Create an issue](https://github.com/yourusername/aetherius/issues)
- **Documentation:** See README.md and CONTRIBUTING.md
- **Security Issues:** See SECURITY.md

---

*Last Updated: November 22, 2025*
