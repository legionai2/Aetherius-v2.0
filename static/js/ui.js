/**
 * Aetherius UI Controller
 * Theme Toggle, Onboarding, and Accessibility Features
 */

const AetheriusUI = {
  // Theme Management
  theme: {
    current: localStorage.getItem('aetherius-theme') || 'cyber',
    themes: ['cyber', 'purple', 'amber', 'dark', 'hacker'],
    legacyAliases: { 'tron': 'cyber' },  // Backwards compatibility
    themeNames: {
      'cyber': '🔵 Cyber',
      'purple': '🟣 Amethyst',
      'amber': '🟠 Retro',
      'dark': '⚫ Dark',
      'hacker': '⚡ Neon Hacker'
    },
    
    init() {
      // Handle legacy 'tron' theme stored in localStorage
      if (this.legacyAliases[this.current]) {
        this.current = this.legacyAliases[this.current];
        localStorage.setItem('aetherius-theme', this.current);
      }
      document.body.classList.add(`theme-${this.current}`);
      this.createToggleButton();
      this.updateButtonLabel();
    },
    
    toggle() {
      const currentIndex = this.themes.indexOf(this.current);
      this.current = this.themes[(currentIndex + 1) % this.themes.length];
      
      // Remove all theme classes
      this.themes.forEach(t => document.body.classList.remove(`theme-${t}`));
      document.body.classList.add(`theme-${this.current}`);
      
      // Persist to localStorage
      localStorage.setItem('aetherius-theme', this.current);
      
      // Update button label
      this.updateButtonLabel();
      
      console.log(`Theme switched to: ${this.current}`);
    },
    
    updateButtonLabel() {
      const btn = document.querySelector('.theme-toggle');
      if (btn) {
        btn.innerHTML = this.themeNames[this.current] || '🎨 Theme';
      }
    },
    
    setTheme(themeName) {
      if (this.themes.includes(themeName)) {
        this.themes.forEach(t => document.body.classList.remove(`theme-${t}`));
        this.current = themeName;
        document.body.classList.add(`theme-${this.current}`);
        localStorage.setItem('aetherius-theme', this.current);
        this.updateButtonLabel();
        console.log(`Theme set to: ${this.current}`);
      }
    },
    
    createToggleButton() {
      const btn = document.createElement('button');
      btn.className = 'theme-toggle';
      btn.innerHTML = '🎨 Theme';
      btn.onclick = () => this.toggle();
      this.getOrCreateContainer().appendChild(btn);
    },
    
    getOrCreateContainer() {
      let container = document.querySelector('.toggle-buttons-container');
      if (!container) {
        container = document.createElement('div');
        container.className = 'toggle-buttons-container';
        const chatForm = document.querySelector('#content-chat form');
        if (chatForm) {
          chatForm.parentNode.insertBefore(container, chatForm.nextSibling);
        } else {
          document.body.appendChild(container);
        }
      }
      return container;
    }
  },
  
  // Accessibility Features
  accessibility: {
    dyslexiaMode: localStorage.getItem('aetherius-dyslexia') === 'true',
    reducedMotion: window.matchMedia('(prefers-reduced-motion: reduce)').matches,
    
    init() {
      if (this.dyslexiaMode) {
        document.body.classList.add('dyslexia-friendly');
      }
      this.createToggleButton();
    },
    
    toggleDyslexiaMode() {
      this.dyslexiaMode = !this.dyslexiaMode;
      document.body.classList.toggle('dyslexia-friendly', this.dyslexiaMode);
      localStorage.setItem('aetherius-dyslexia', this.dyslexiaMode);
      console.log(`Dyslexia mode: ${this.dyslexiaMode ? 'enabled' : 'disabled'}`);
    },
    
    createToggleButton() {
      const btn = document.createElement('button');
      btn.className = 'accessibility-toggle';
      btn.innerHTML = '♿ A11Y';
      btn.onclick = () => this.toggleDyslexiaMode();
      AetheriusUI.theme.getOrCreateContainer().appendChild(btn);
    }
  },
  
  // AI-Guided Onboarding Tour
  onboarding: {
    steps: [
      {
        title: 'Welcome to Aetherius',
        message: 'Your privacy-first AI assistant is ready. Let me show you around!',
        target: null,
        position: 'center'
      },
      {
        title: 'Chat with Aether',
        message: 'Type your questions here. Aether uses Grok 4 AI to provide thoughtful responses.',
        target: '.chat-input, #message-input, input[type="text"]',
        position: 'bottom'
      },
      {
        title: 'Manage Tasks',
        message: 'Add, complete, and prioritize your tasks. AURA learns your patterns to suggest priorities.',
        target: '.tasks-panel, #tasks, .task-list',
        position: 'right'
      },
      {
        title: 'Explore Features',
        message: 'Notes, habits, weather, philosophy quotes, and more. All encrypted locally!',
        target: '.nav, .sidebar, .menu',
        position: 'left'
      },
      {
        title: 'You\'re All Set!',
        message: 'Enjoy Aetherius! Remember: your data stays private, encrypted on your device.',
        target: null,
        position: 'center'
      }
    ],
    
    currentStep: 0,
    
    init() {
      const completed = localStorage.getItem('aetherius-onboarding-complete') === 'true';
      if (!completed) {
        // Delay to let page load
        setTimeout(() => this.start(), 1000);
      }
    },
    
    start() {
      this.currentStep = 0;
      this.showStep();
    },
    
    showStep() {
      const step = this.steps[this.currentStep];
      if (!step) {
        this.complete();
        return;
      }
      
      // Create modal overlay
      this.removeModal();
      
      const overlay = document.createElement('div');
      overlay.id = 'onboarding-overlay';
      overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.8);
        z-index: 10000;
        display: flex;
        align-items: center;
        justify-content: center;
      `;
      
      const modal = document.createElement('div');
      modal.id = 'onboarding-modal';
      modal.style.cssText = `
        background: #0d1520;
        border: 2px solid #00d4ff;
        border-radius: 8px;
        padding: 30px;
        max-width: 400px;
        text-align: center;
        color: #e0f7ff;
        font-family: 'Orbitron', monospace;
        box-shadow: 0 0 30px rgba(0, 212, 255, 0.5);
      `;
      
      modal.innerHTML = `
        <h2 style="color: #00d4ff; margin-bottom: 15px; text-shadow: 0 0 10px rgba(0, 212, 255, 0.5);">
          ${step.title}
        </h2>
        <p style="margin-bottom: 25px; line-height: 1.6; color: #8ab4c4;">
          ${step.message}
        </p>
        <div style="display: flex; gap: 10px; justify-content: center;">
          <button id="onboarding-skip" style="
            background: transparent;
            border: 1px solid #666;
            color: #666;
            padding: 10px 20px;
            cursor: pointer;
            font-family: inherit;
          ">Skip Tour</button>
          <button id="onboarding-next" style="
            background: #00d4ff;
            border: none;
            color: #0a0e17;
            padding: 10px 25px;
            cursor: pointer;
            font-family: inherit;
            font-weight: bold;
          ">${this.currentStep === this.steps.length - 1 ? 'Get Started' : 'Next'}</button>
        </div>
        <p style="margin-top: 15px; font-size: 12px; color: #555;">
          Step ${this.currentStep + 1} of ${this.steps.length}
        </p>
      `;
      
      overlay.appendChild(modal);
      document.body.appendChild(overlay);
      
      // Highlight target element if exists
      if (step.target) {
        const targetEl = document.querySelector(step.target);
        if (targetEl) {
          targetEl.style.position = 'relative';
          targetEl.style.zIndex = '10001';
          targetEl.style.boxShadow = '0 0 20px #00d4ff';
        }
      }
      
      // Event listeners
      document.getElementById('onboarding-next').onclick = () => this.next();
      document.getElementById('onboarding-skip').onclick = () => this.complete();
    },
    
    next() {
      this.currentStep++;
      this.showStep();
    },
    
    removeModal() {
      const existing = document.getElementById('onboarding-overlay');
      if (existing) existing.remove();
      
      // Remove highlight from any elements
      document.querySelectorAll('[style*="z-index: 10001"]').forEach(el => {
        el.style.zIndex = '';
        el.style.boxShadow = '';
      });
    },
    
    complete() {
      this.removeModal();
      localStorage.setItem('aetherius-onboarding-complete', 'true');
      console.log('Onboarding complete!');
      
      // Notify backend
      fetch('/api/onboarding/progress', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'complete' })
      }).catch(() => {});
    },
    
    reset() {
      localStorage.removeItem('aetherius-onboarding-complete');
      this.start();
    }
  },
  
  // Aether Shell Terminal Emulator
  shell: {
    history: [],
    historyIndex: -1,
    
    async execute(command) {
      if (!command.trim()) return null;
      
      try {
        const response = await fetch('/api/shell/execute', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ command })
        });
        
        const result = await response.json();
        
        if (result.requires_confirmation) {
          return { 
            needsConfirm: true, 
            command: result.command,
            confirmationToken: result.confirmation_token
          };
        }
        
        this.history.push(command);
        this.historyIndex = this.history.length;
        
        return result;
      } catch (error) {
        return { error: error.message, success: false };
      }
    },
    
    async executeConfirmed(command, confirmationToken) {
      if (!confirmationToken) {
        return { error: 'Confirmation token required', success: false };
      }
      
      try {
        const response = await fetch('/api/shell/execute', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ command, confirmation_token: confirmationToken })
        });
        
        const result = await response.json();
        
        if (result.success) {
          this.history.push(command);
          this.historyIndex = this.history.length;
        }
        
        return result;
      } catch (error) {
        return { error: error.message, success: false };
      }
    },
    
    async validate(command) {
      try {
        const response = await fetch('/api/shell/validate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ command })
        });
        return await response.json();
      } catch (error) {
        return { is_safe: false, reason: error.message };
      }
    },
    
    async getPrompt() {
      try {
        const response = await fetch('/api/shell/cwd');
        if (!response.ok) return 'aether:~$ ';
        const data = await response.json();
        return data.prompt || 'aether:~$ ';
      } catch (error) {
        return 'aether:~$ ';
      }
    },
    
    async getWhitelist() {
      try {
        const response = await fetch('/api/shell/whitelist');
        if (!response.ok) return [];
        const data = await response.json();
        return data.whitelist || [];
      } catch (error) {
        return [];
      }
    },
    
    historyUp() {
      if (this.historyIndex > 0) {
        this.historyIndex--;
        return this.history[this.historyIndex];
      }
      return null;
    },
    
    historyDown() {
      if (this.historyIndex < this.history.length - 1) {
        this.historyIndex++;
        return this.history[this.historyIndex];
      }
      this.historyIndex = this.history.length;
      return '';
    },
    
    formatOutput(result) {
      if (result.error) {
        return `\x1b[31mError: ${result.error}\x1b[0m`;
      }
      
      let output = '';
      if (result.stdout) output += result.stdout;
      if (result.stderr) output += `\x1b[33m${result.stderr}\x1b[0m`;
      
      return output || '(no output)';
    }
  },
  
  // AURA Layout Suggestions (fetched from API)
  aura: {
    async fetchLayoutSuggestions() {
      try {
        const response = await fetch('/api/aura/layout-suggestions');
        if (!response.ok) return null;
        
        const data = await response.json();
        return data.suggestions || [];
      } catch (error) {
        console.log('AURA layout suggestions not available');
        return null;
      }
    },
    
    async applyLayoutSuggestions() {
      const suggestions = await this.fetchLayoutSuggestions();
      if (!suggestions || suggestions.length === 0) return;
      
      suggestions.forEach(suggestion => {
        const element = document.querySelector(suggestion.selector);
        if (element && suggestion.action === 'pin') {
          element.classList.add('aura-pinned');
          element.style.order = suggestion.priority || 0;
        }
        if (element && suggestion.action === 'highlight') {
          element.classList.add('aura-highlight');
        }
      });
      
      console.log('AURA layout suggestions applied');
    }
  },
  
  // Initialize all UI features
  init() {
    console.log('🚀 Aetherius UI initializing...');
    
    // Wait for DOM
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', () => this._initAll());
    } else {
      this._initAll();
    }
  },
  
  _initAll() {
    this.theme.init();
    this.accessibility.init();
    this.onboarding.init();
    this.aura.applyLayoutSuggestions();
    
    console.log('✅ Aetherius UI ready');
  }
};

// Chat Action Functions - Pending file attachments (up to 5)
window.pendingAttachments = [];
const MAX_ATTACHMENTS = 5;

function handleFileUpload(event) {
  const files = Array.from(event.target.files);
  const status = document.getElementById('file-status');
  const statusText = document.getElementById('file-status-text');
  const removeBtn = document.getElementById('file-remove-btn');
  
  if (!files.length) {
    if (statusText) statusText.textContent = '⚠️ No file selected';
    status.classList.remove('hidden');
    if (removeBtn) removeBtn.classList.add('hidden');
    return;
  }
  
  // Add new files up to max limit
  const remainingSlots = MAX_ATTACHMENTS - window.pendingAttachments.length;
  const filesToAdd = files.slice(0, remainingSlots);
  
  if (filesToAdd.length < files.length) {
    console.warn(`Only ${remainingSlots} slots available. Some files not added.`);
  }
  
  window.pendingAttachments.push(...filesToAdd);
  
  // Show pending status with remove button
  updateAttachmentStatus();
}

function updateAttachmentStatus() {
  const status = document.getElementById('file-status');
  const statusText = document.getElementById('file-status-text');
  const removeBtn = document.getElementById('file-remove-btn');
  
  if (window.pendingAttachments.length === 0) {
    if (status) status.classList.add('hidden');
    if (removeBtn) removeBtn.classList.add('hidden');
    return;
  }
  
  const names = window.pendingAttachments.map(f => f.name);
  const displayText = names.length === 1 
    ? `📎 Attached: ${names[0]}`
    : `📎 ${names.length} files: ${names.join(', ')}`;
  
  if (statusText) statusText.textContent = displayText;
  status.classList.remove('hidden');
  if (removeBtn) removeBtn.classList.remove('hidden');
}

// Upload all pending attachments
async function uploadPendingAttachments() {
  if (!window.pendingAttachments.length) return [];
  
  const results = [];
  
  for (const file of window.pendingAttachments) {
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const response = await fetch('/api/upload', { 
        method: 'POST', 
        body: formData, 
        credentials: 'include' 
      });
      
      if (!response.ok) {
        const data = await response.json();
        results.push({ success: false, filename: file.name, error: data.error || `HTTP ${response.status}` });
      } else {
        const data = await response.json();
        results.push({ success: true, filename: file.name, analysis: data.analysis });
      }
    } catch (err) {
      console.error('Upload error:', err);
      results.push({ success: false, filename: file.name, error: err.message || 'Upload failed' });
    }
  }
  
  return results;
}

// Remove all attachments
function removeAttachment() {
  const status = document.getElementById('file-status');
  const statusText = document.getElementById('file-status-text');
  const removeBtn = document.getElementById('file-remove-btn');
  const fileInput = document.getElementById('file-upload');
  
  // Clear all pending files
  window.pendingAttachments = [];
  
  // Clear the file input
  if (fileInput) fileInput.value = '';
  
  // Hide the status and remove button
  if (status) status.classList.add('hidden');
  if (statusText) statusText.textContent = '';
  if (removeBtn) removeBtn.classList.add('hidden');
}

function clearChat() {
  document.getElementById('message-input').value = '';
  removeAttachment();
  window.lastMessage = '';
}

// Feature Dropdown
const featureDropdown = {
  tools: ['Tasks', 'Notes', 'Weather', 'Habits', 'Timer', 'Shell'],
  create() {
    const nav = document.querySelector('nav .container .flex') || document.querySelector('nav .flex');
    if (!nav) return;
    const dd = document.createElement('select');
    dd.className = 'feature-dropdown bg-gray-800 text-gray-300 rounded px-3 py-2 ml-auto';
    dd.innerHTML = '<option value="">⚡ Quick Tools</option>' + 
      this.tools.map(t => `<option value="${t.toLowerCase()}">${t}</option>`).join('');
    dd.onchange = (e) => { if (e.target.value) { if (typeof switchTab === 'function') switchTab(e.target.value); e.target.value = ''; } };
    nav.appendChild(dd);
  }
};

// Auto-initialize
AetheriusUI.init();
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => featureDropdown.create());
} else {
  featureDropdown.create();
}

// Expose globally for debugging
window.AetheriusUI = AetheriusUI;
window.Aether = AetheriusUI; // Shorthand alias

// Guardrails UI Functions
function updateGuardrailSlider(type, value) {
  const valueSpan = document.getElementById(`guardrails-${type}-value`);
  if (valueSpan) {
    if (type === 'offtopic') {
      valueSpan.textContent = (value / 100).toFixed(2);
    } else if (type === 'hallucination') {
      valueSpan.textContent = `${value}%`;
    }
  }
}

function toggleStrictMode(enabled) {
  if (enabled) {
    document.getElementById('guardrails-hate-severity').value = 'zero_tolerance';
    document.getElementById('guardrails-pii-action').value = 'block';
    document.getElementById('guardrails-code-injection').checked = true;
    document.getElementById('guardrails-offtopic-threshold').value = 60;
    document.getElementById('guardrails-hallucination-threshold').value = 85;
    document.getElementById('guardrails-max-tokens').value = 1500;
    updateGuardrailSlider('offtopic', 60);
    updateGuardrailSlider('hallucination', 85);
  }
  saveGuardrailsConfig();
}

async function loadGuardrailsConfig() {
  try {
    const response = await fetch('/api/settings/guardrails/config');
    if (!response.ok) return;
    
    const data = await response.json();
    if (!data.success || !data.config) return;
    
    const config = data.config;
    
    document.getElementById('guardrails-strict-mode').checked = config.strict_mode || false;
    
    if (config.hate_speech) {
      const severity = config.hate_speech.zero_tolerance ? 'zero_tolerance' : 
                       (config.hate_speech.enabled ? config.hate_speech.severity : 'off');
      document.getElementById('guardrails-hate-severity').value = severity;
    }
    
    if (config.pii_detection) {
      const action = config.pii_detection.enabled ? config.pii_detection.action : 'off';
      document.getElementById('guardrails-pii-action').value = action;
    }
    
    if (config.code_injection) {
      document.getElementById('guardrails-code-injection').checked = config.code_injection.enabled;
    }
    
    if (config.profanity) {
      document.getElementById('guardrails-profanity').checked = config.profanity.enabled;
    }
    
    if (config.off_topic_threshold !== undefined) {
      const value = Math.round(config.off_topic_threshold * 100);
      document.getElementById('guardrails-offtopic-threshold').value = value;
      updateGuardrailSlider('offtopic', value);
    }
    
    if (config.hallucination_threshold !== undefined) {
      const value = Math.round(config.hallucination_threshold * 100);
      document.getElementById('guardrails-hallucination-threshold').value = value;
      updateGuardrailSlider('hallucination', value);
    }
    
    if (config.max_tokens) {
      document.getElementById('guardrails-max-tokens').value = config.max_tokens;
    }
    
    if (config.rate_limit) {
      document.getElementById('guardrails-rate-limit').value = config.rate_limit.max_queries_per_hour || 50;
    }
    
    loadGuardrailsStats();
  } catch (error) {
    console.error('Failed to load guardrails config:', error);
  }
}

async function saveGuardrailsConfig() {
  try {
    const strictMode = document.getElementById('guardrails-strict-mode').checked;
    
    const config = strictMode ? { strict_mode: true } : {
      hate_speech: {
        severity: document.getElementById('guardrails-hate-severity').value,
        enabled: document.getElementById('guardrails-hate-severity').value !== 'off'
      },
      pii_detection: {
        action: document.getElementById('guardrails-pii-action').value
      },
      code_injection: {
        enabled: document.getElementById('guardrails-code-injection').checked
      },
      profanity: {
        enabled: document.getElementById('guardrails-profanity').checked
      },
      off_topic_threshold: parseInt(document.getElementById('guardrails-offtopic-threshold').value) / 100,
      hallucination_threshold: parseInt(document.getElementById('guardrails-hallucination-threshold').value) / 100,
      max_tokens: parseInt(document.getElementById('guardrails-max-tokens').value),
      rate_limit: {
        max_queries_per_hour: parseInt(document.getElementById('guardrails-rate-limit').value)
      }
    };
    
    const response = await fetch('/api/settings/guardrails/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config)
    });
    
    if (response.ok) {
      showToast('Guardrails settings saved!', 'success');
    } else {
      showToast('Failed to save guardrails settings', 'error');
    }
  } catch (error) {
    console.error('Failed to save guardrails config:', error);
    showToast('Failed to save guardrails settings', 'error');
  }
}

async function testGuardrails() {
  const input = document.getElementById('guardrails-test-input');
  const resultDiv = document.getElementById('guardrails-test-result');
  
  if (!input.value.trim()) {
    showToast('Please enter test text', 'error');
    return;
  }
  
  try {
    const response = await fetch('/api/settings/guardrails/test', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: input.value })
    });
    
    const data = await response.json();
    
    resultDiv.classList.remove('hidden');
    
    if (data.blocked) {
      resultDiv.innerHTML = `<div class="bg-red-900/30 border border-red-500 rounded p-3">
        <span class="text-red-400 font-bold">BLOCKED</span>
        <span class="text-gray-400"> - Flagged: ${data.flagged.join(', ')}</span>
        <div class="text-xs text-gray-500 mt-1">Processing time: ${data.processing_time_ms.toFixed(2)}ms</div>
      </div>`;
    } else if (data.flagged.length > 0) {
      resultDiv.innerHTML = `<div class="bg-yellow-900/30 border border-yellow-500 rounded p-3">
        <span class="text-yellow-400 font-bold">FLAGGED</span>
        <span class="text-gray-400"> - Issues: ${data.flagged.join(', ')}</span>
        <div class="text-xs text-gray-500 mt-1">Modified: ${data.modified_response}</div>
        <div class="text-xs text-gray-500">Processing time: ${data.processing_time_ms.toFixed(2)}ms</div>
      </div>`;
    } else {
      resultDiv.innerHTML = `<div class="bg-green-900/30 border border-green-500 rounded p-3">
        <span class="text-green-400 font-bold">PASSED</span>
        <span class="text-gray-400"> - Content is safe</span>
        <div class="text-xs text-gray-500 mt-1">Processing time: ${data.processing_time_ms.toFixed(2)}ms</div>
      </div>`;
    }
    
    loadGuardrailsStats();
  } catch (error) {
    console.error('Failed to test guardrails:', error);
    showToast('Failed to test guardrails', 'error');
  }
}

async function loadGuardrailsStats() {
  try {
    const response = await fetch('/api/settings/guardrails/stats');
    if (!response.ok) return;
    
    const data = await response.json();
    if (!data.success || !data.stats) return;
    
    document.getElementById('stats-total-checks').textContent = data.stats.total_checks || 0;
    document.getElementById('stats-flagged').textContent = data.stats.flagged || 0;
    document.getElementById('stats-blocked').textContent = data.stats.blocked || 0;
  } catch (error) {
    console.error('Failed to load guardrails stats:', error);
  }
}

document.addEventListener('DOMContentLoaded', () => {
  setTimeout(loadGuardrailsConfig, 500);
});

window.updateGuardrailSlider = updateGuardrailSlider;
window.toggleStrictMode = toggleStrictMode;
window.loadGuardrailsConfig = loadGuardrailsConfig;
window.saveGuardrailsConfig = saveGuardrailsConfig;
window.testGuardrails = testGuardrails;
window.loadGuardrailsStats = loadGuardrailsStats;
