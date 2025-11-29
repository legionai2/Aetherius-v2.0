# Aetherius Setup & Developer Guide

**Complete guide to installing, customizing, and extending Aetherius AI Assistant**

---

## Video Tutorials

| Topic | Link |
|-------|------|
| Quick Setup (2 min) | [Coming Soon](#) |
| First Commands | [Coming Soon](#) |
| Web App Tour | [Coming Soon](#) |
| Mobile PWA Install | [Coming Soon](#) |

---

## 🚀 Quick Start (One-Command Install)

### Shell Script (Linux/macOS/Windows WSL)

```bash
./install.sh
```

### Python Setup

```bash
python setup_script.py
```

The installer will:
- ✅ Check Python 3.10+ is installed
- ✅ Install all dependencies from requirements.txt
- ✅ Create .env configuration template
- ✅ Verify all core files are present
- ✅ Display next steps

### Manual Setup

If you prefer manual installation:

```bash
# 1. Clone or download the project
git clone <your-repo-url>
cd atherius

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
nano .env  # Edit with your credentials

# 4. Run the app
python main.py  # CLI mode
python app.py   # Web mode
```

---

## ⚙️ Configuration

### Environment Variables

Edit `.env` file with your settings:

```bash
# Required: x.ai Grok API Key
XAI_API_KEY=your-api-key-from-xai

# Required: Web Authentication
JARVIS_USERNAME=your-username
JARVIS_PASSWORD=your-secure-password

# Optional: Cloud Backup
BACKUP_WEBHOOK_URL=https://your-webhook.com/upload

# Optional: Flask Secret (auto-generated if not set)
FLASK_SECRET_KEY=random-secret-key
```

**Get your Grok API key:** https://x.ai/api

### Configuration File

Atherius supports runtime configuration via `atherius_config.json`:

```json
{
  "llm": {
    "provider": "grok",
    "model": "grok-3",
    "temperature": 0.7,
    "max_tokens": 1000
  },
  "features": {
    "voice_enabled": true,
    "offline_mode": false,
    "auto_backup": true,
    "analytics": true
  },
  "ui": {
    "theme": "retro_amber",
    "show_onboarding": true,
    "compact_mode": false
  }
}
```

**CLI Commands:**
```bash
config show                    # View all settings
config get llm.model           # Get specific value
config update llm.model grok-3 # Update value
```

---

## 🎯 First 5 Minutes - Interactive Tour

### CLI Mode

```bash
python main.py
```

**Try these commands in order:**

1. **Get Stoic Wisdom**
   ```
   You: quote
   Atherius: "You have power over your mind..."
   ```

2. **Add Your First Task**
   ```
   You: task add Buy groceries
   Atherius: ✅ Added task #1...
   ```

3. **Check the Weather**
   ```
   You: weather
   Atherius: 🌤️ Current weather...
   ```

4. **Start a Habit**
   ```
   You: habit add Morning meditation
   Atherius: ✅ Created habit...
   ```

5. **Get Creative**
   ```
   You: curiosity
   Atherius: 💭 What if Marcus Aurelius ran a VPN company?
   ```

6. **Chat with AI**
   ```
   You: What makes a good life according to Stoics?
   Atherius: According to Stoic philosophy...
   ```

**Or use the guided tour:**
```
You: sample tour
Atherius: [Shows 6-step interactive tutorial]
```

### Web Mode

```bash
python app.py
```

1. Open browser to `http://localhost:5000`
2. Login with credentials from `.env`
3. Try the interactive onboarding tour
4. Explore tabs: Chat, Tasks, Notes, Weather, Habits
5. Test voice input (mobile supported!)

### Mobile Setup (PWA)

1. Open the web app on your phone's browser
2. **iOS:** Tap Share > "Add to Home Screen"
3. **Android:** Tap Menu > "Install App"
4. The app works offline for tasks, notes, and habits
5. Voice input requires microphone permission

---

## 🔌 Developer Customization

### Swapping LLM Providers

Atherius supports multiple LLM backends:

**1. Using Grok (default)**
```bash
config update llm.provider grok
config update llm.model grok-3
```

**2. Using Ollama (local)**
```bash
config update llm.provider ollama
config update llm.model llama2
```

Then modify `jarvis/utils.py`:

```python
def ask_grok(prompt, context, config_mgr):
    llm_config = config_mgr.get_llm_config()
    
    if llm_config['provider'] == 'ollama':
        return use_ollama(prompt, llm_config['model'])
    elif llm_config['provider'] == 'openai':
        return use_openai(prompt, llm_config['model'])
    else:
        # Default Grok implementation
        return ask_grok_api(prompt, context)
```

**3. Using OpenAI**
```bash
config update llm.provider openai
config update llm.model gpt-4
```

Add to `.env`:
```bash
OPENAI_API_KEY=your-openai-key
```

### Creating Plugins

Create `plugins/my_plugin.py`:

```python
class MyPlugin:
    def __init__(self):
        self.name = "My Plugin"
    
    def process(self, command):
        if 'myplugin' in command.lower():
            return "Plugin response!"
        return None

# Register in jarvis/handlers.py
def handle_command(command, **kwargs):
    # Load enabled plugins
    from plugins.my_plugin import MyPlugin
    plugin = MyPlugin()
    
    response = plugin.process(command)
    if response:
        return response
    # ... rest of handler
```

Enable the plugin:
```bash
config update plugins.enabled '["my_plugin"]'
```

### Adding Custom Modules

**1. Create new module:**
```bash
touch jarvis/classes/my_feature.py
```

**2. Implement class:**
```python
# jarvis/classes/my_feature.py
class MyFeature:
    def __init__(self):
        self.data = []
    
    def do_something(self):
        return "Feature result"
```

**3. Add to handlers:**
```python
# jarvis/handlers.py
elif 'myfeature' in lower_cmd:
    feature = kwargs.get('my_feature')
    result = feature.do_something()
    return result
```

**4. Initialize in main:**
```python
# main.py
from jarvis.classes.my_feature import MyFeature
my_feature = MyFeature()

# Pass to handler
response = handle_command(command, ..., my_feature=my_feature)
```

---

## 📊 Architecture

```
Atherius v2.0 Architecture
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────┐         ┌─────────────────┐
│   CLI (main.py) │         │  Web (app.py)   │
│   User Input    │         │  Flask Server   │
└────────┬────────┘         └────────┬────────┘
         │                           │
         └──────────┬────────────────┘
                    │
         ┌──────────▼──────────┐
         │  handlers.py        │
         │  Command Router     │
         └──────────┬──────────┘
                    │
         ┌──────────▼──────────────────────────┐
         │  jarvis/classes/ (41 Modules)       │
         │  ├─ philosophy.py  (Stoic wisdom)   │
         │  ├─ aura.py        (Context AI)     │
         │  ├─ tasks.py       (Todo manager)   │
         │  ├─ habits.py      (Streak tracker) │
         │  ├─ curiosity.py   (Creative AI)    │
         │  ├─ analytics.py   (Usage stats)    │
         │  ├─ samples.py     (Onboarding)     │
         │  ├─ config.py      (Settings)       │
         │  └─ ... (33 more modules)           │
         └──────────┬──────────────────────────┘
                    │
         ┌──────────▼──────────┐
         │  utils.py           │
         │  ├─ Grok API        │
         │  ├─ Encryption      │
         │  └─ Memory Storage  │
         └──────────┬──────────┘
                    │
         ┌──────────▼──────────┐
         │  Encrypted Files    │
         │  *.enc, *.json      │
         └─────────────────────┘
```

---

## 🛠️ Troubleshooting

### Common Issues

**1. "XAI_API_KEY not set"**
```bash
# Solution: Add your API key to .env
echo "XAI_API_KEY=your-key-here" >> .env
```

**2. "Module not found"**
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**3. "Login failed" (Web mode)**
```bash
# Solution: Check credentials in .env
cat .env | grep JARVIS
# Make sure JARVIS_USERNAME and JARVIS_PASSWORD are set
```

**4. "Port 5000 already in use"**
```bash
# Solution: Change port or kill existing process
kill $(lsof -ti:5000)
# Or edit app.py to use different port
```

**5. Voice input not working (web)**
- Check browser console for errors
- Ensure HTTPS or localhost (Web Speech API requirement)
- Verify microphone permissions granted

**6. Offline features not available**
```bash
# Solution: Enable offline mode in config
config update features.offline_mode true
```

**7. PWA not installing**
- Must be served over HTTPS (or localhost)
- Check service worker registration in browser DevTools
- Clear cache and reload

### Debug Mode

Enable detailed error messages:

```python
# app.py
app.debug = True  # Development only!
```

View logs:
```bash
# CLI mode
python main.py 2>&1 | tee debug.log

# Web mode
python app.py 2>&1 | tee web_debug.log
```

### Health Check

Test if Atherius is running correctly:

```bash
# CLI
curl http://localhost:5000/health

# Expected response:
{
  "status": "OK",
  "version": "2.0",
  "modules": 41,
  "features": {...}
}
```

---

## 🔐 Security Best Practices

### Production Deployment

**1. Secure Credentials**
```bash
# Use strong passwords
JARVIS_PASSWORD=$(openssl rand -base64 32)

# Never commit .env to git
echo ".env" >> .gitignore
```

**2. Enable HTTPS**
```python
# app.py - Use production WSGI server
# gunicorn --certfile=cert.pem --keyfile=key.pem app:app
```

**3. Rate Limiting**
Already configured in app.py:
- 200 requests/day per IP
- 50 requests/hour per IP
- 5 login attempts max

**4. Input Validation**
All user inputs are sanitized with Bleach library.

**5. Encrypted Storage**
All sensitive data uses Fernet encryption (jarvis_*.enc files).

See `SECURITY.md` for full security documentation.

---

## 📦 Self-Hosting Options

### Option 1: Replit (Easiest)

1. Fork this Repl
2. Set environment secrets
3. Click "Run"
4. Your app is live!

### Option 2: Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt

ENV XAI_API_KEY=""
ENV JARVIS_USERNAME="admin"
ENV JARVIS_PASSWORD="changeme"

EXPOSE 5000

CMD ["python", "app.py"]
```

Build and run:
```bash
docker build -t atherius .
docker run -p 5000:5000 --env-file .env atherius
```

### Option 3: VPS (DigitalOcean, AWS, etc.)

```bash
# 1. SSH into server
ssh user@your-server.com

# 2. Clone repository
git clone <your-repo>
cd atherius

# 3. Setup
python3 setup_script.py

# 4. Use systemd for auto-start
sudo nano /etc/systemd/system/atherius.service
```

Systemd service file:
```ini
[Unit]
Description=Atherius AI Assistant
After=network.target

[Service]
User=www-data
WorkingDirectory=/opt/atherius
Environment="XAI_API_KEY=your-key"
ExecStart=/usr/bin/python3 /opt/atherius/app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable:
```bash
sudo systemctl enable atherius
sudo systemctl start atherius
```

---

## 📈 Feature Version Matrix

| Feature | CLI | Web API | Mobile PWA | Offline |
|---------|-----|---------|------------|---------|
| AI Chat | ✅ | ✅ | ✅ | ❌ |
| Tasks | ✅ | ✅ | ✅ | ✅ |
| Notes | ✅ | ✅ | ✅ | ✅ |
| Habits | ✅ | ✅ | ✅ | ✅ |
| Weather | ✅ | ✅ | ✅ | ❌ |
| Voice Input | ❌ | ✅ | ✅ | ❌ |
| Philosophy | ✅ | ✅ | ✅ | ✅ |
| Curiosity | ✅ | ✅ | ✅ | ✅ |
| Analytics | ✅ | ✅ | ✅ | ✅ |
| Backup | ✅ | ✅ | ✅ | ✅ (local) |
| Samples | ✅ | ✅ | ✅ | ✅ |
| Config | ✅ | ✅ | ✅ | ✅ |

**Python Required:** 3.10+  
**Supported Browsers:** Chrome 90+, Safari 14+, Firefox 88+, Edge 90+

---

## 🎓 Learning Resources

### Example Conversations

Try these prompts to explore Atherius:

**Philosophy:**
- "Explain Stoicism in simple terms"
- "What would Marcus Aurelius say about procrastination?"
- "Give me a quote about resilience"

**Productivity:**
- "How can I build better habits?"
- "What's the Pomodoro technique?"
- "Help me plan my day"

**Creative:**
- "Generate curiosity spark about AI ethics"
- "What if Plato designed a social network?"
- "Give me a thought experiment"

**Technical:**
- "How does encryption work in Atherius?"
- "What's the difference between free and premium?"
- "Show me my usage analytics"

### Interactive Tour

```bash
sample tour    # Get 6-step guided tutorial
sample random  # Get random sample command
```

---

## 🚦 Getting Help

### Documentation
- `README.md` - Feature overview
- `SETUP.md` - This file
- `SECURITY.md` - Security guide
- `replit.md` - Project memory

### Commands
```bash
help              # Full command list
sample tour       # Interactive tutorial
config show       # View all settings
```

### API Documentation
Visit `/api/version` for endpoint list when server is running.

---

## 🎨 Customization Ideas

- **Theme:** Change colors in `static/css/` files
- **Personality:** Modify prompts in `jarvis/utils.py`
- **Add modules:** Follow pattern in `jarvis/classes/`
- **Custom commands:** Extend `jarvis/handlers.py`
- **Web UI:** Edit `templates/index.html`
- **Plugins:** Create in `plugins/` directory

**Happy building! 🚀**
