/**
 * Keyboard Commands Handler
 * Global keyboard shortcuts for Aetherius
 */

class KeyboardCommands {
  constructor() {
    this.commands = new Map();
    this.commandPaletteOpen = false;
    this.selectedIndex = 0;
    
    this.registerDefaultCommands();
    this.init();
  }
  
  init() {
    document.addEventListener('keydown', (e) => this.handleGlobalKeydown(e));
  }
  
  registerDefaultCommands() {
    this.register({
      id: 'toggle-command-palette',
      keys: ['ctrl+k', 'cmd+k'],
      label: 'Open Command Palette',
      icon: '⌘',
      action: () => this.toggleCommandPalette()
    });
    
    this.register({
      id: 'focus-chat',
      keys: ['ctrl+/', 'cmd+/'],
      label: 'Focus Chat Input',
      icon: '💬',
      action: () => this.focusChatInput()
    });
    
    this.register({
      id: 'new-chat',
      keys: ['ctrl+n', 'cmd+n'],
      label: 'New Conversation',
      icon: '➕',
      action: () => this.newConversation()
    });
    
    this.register({
      id: 'toggle-sidebar',
      keys: ['ctrl+b', 'cmd+b'],
      label: 'Toggle Sidebar',
      icon: '◧',
      action: () => {
        if (window.sidebarController) {
          window.sidebarController.toggleExpanded();
        }
      }
    });
    
    this.register({
      id: 'escape',
      keys: ['escape'],
      label: 'Close / Cancel',
      icon: '✕',
      action: () => this.handleEscape()
    });
    
    this.register({
      id: 'go-to-chat',
      keys: ['g c'],
      label: 'Go to Chat',
      icon: '💬',
      action: () => this.navigateTo('chat')
    });
    
    this.register({
      id: 'go-to-tasks',
      keys: ['g t'],
      label: 'Go to Tasks',
      icon: '✓',
      action: () => this.navigateTo('tasks')
    });
    
    this.register({
      id: 'go-to-notes',
      keys: ['g n'],
      label: 'Go to Notes',
      icon: '📝',
      action: () => this.navigateTo('notes')
    });
    
    this.register({
      id: 'go-to-settings',
      keys: ['g s'],
      label: 'Go to Settings',
      icon: '⚙️',
      action: () => this.navigateTo('settings')
    });
    
    this.register({
      id: 'copy-last-response',
      keys: ['ctrl+shift+c', 'cmd+shift+c'],
      label: 'Copy Last Response',
      icon: '📋',
      action: () => this.copyLastResponse()
    });
    
    this.register({
      id: 'toggle-voice',
      keys: ['ctrl+m', 'cmd+m'],
      label: 'Toggle Voice Input',
      icon: '🎤',
      action: () => this.toggleVoice()
    });
  }
  
  register(command) {
    this.commands.set(command.id, command);
  }
  
  unregister(id) {
    this.commands.delete(id);
  }
  
  handleGlobalKeydown(e) {
    if (this.isInputFocused() && !this.commandPaletteOpen) {
      if (e.key === 'Escape') {
        e.target.blur();
      }
      return;
    }
    
    const keyCombo = this.getKeyCombo(e);
    
    for (const command of this.commands.values()) {
      if (command.keys.includes(keyCombo)) {
        e.preventDefault();
        command.action();
        return;
      }
    }
  }
  
  getKeyCombo(e) {
    const parts = [];
    
    if (e.ctrlKey) parts.push('ctrl');
    if (e.metaKey) parts.push('cmd');
    if (e.altKey) parts.push('alt');
    if (e.shiftKey) parts.push('shift');
    
    const key = e.key.toLowerCase();
    if (!['control', 'meta', 'alt', 'shift'].includes(key)) {
      parts.push(key);
    }
    
    return parts.join('+');
  }
  
  isInputFocused() {
    const active = document.activeElement;
    if (!active) return false;
    
    const tagName = active.tagName.toLowerCase();
    return tagName === 'input' || tagName === 'textarea' || active.isContentEditable;
  }
  
  toggleCommandPalette() {
    const palette = document.getElementById('command-palette');
    if (!palette) {
      this.createCommandPalette();
      return;
    }
    
    this.commandPaletteOpen = !this.commandPaletteOpen;
    palette.classList.toggle('active', this.commandPaletteOpen);
    
    if (this.commandPaletteOpen) {
      const input = palette.querySelector('.command-palette-input');
      if (input) {
        input.value = '';
        input.focus();
        this.updatePaletteResults('');
      }
    }
  }
  
  createCommandPalette() {
    const palette = document.createElement('div');
    palette.id = 'command-palette';
    palette.className = 'command-palette';
    palette.innerHTML = `
      <div class="command-palette-inner">
        <input type="text" class="command-palette-input" placeholder="Type a command...">
        <div class="command-palette-results"></div>
      </div>
    `;
    
    document.body.appendChild(palette);
    
    const input = palette.querySelector('.command-palette-input');
    const results = palette.querySelector('.command-palette-results');
    
    input.addEventListener('input', (e) => {
      this.updatePaletteResults(e.target.value);
    });
    
    input.addEventListener('keydown', (e) => {
      this.handlePaletteKeydown(e);
    });
    
    palette.addEventListener('click', (e) => {
      if (e.target === palette) {
        this.toggleCommandPalette();
      }
    });
    
    this.commandPaletteOpen = true;
    palette.classList.add('active');
    input.focus();
    this.updatePaletteResults('');
  }
  
  updatePaletteResults(query) {
    const results = document.querySelector('.command-palette-results');
    if (!results) return;
    
    const filtered = Array.from(this.commands.values()).filter(cmd => {
      if (!query) return true;
      return cmd.label.toLowerCase().includes(query.toLowerCase());
    });
    
    results.innerHTML = filtered.map((cmd, index) => `
      <div class="command-palette-item ${index === this.selectedIndex ? 'selected' : ''}" data-command-id="${cmd.id}">
        <span class="icon">${cmd.icon}</span>
        <span class="label">${cmd.label}</span>
        <span class="shortcut">${this.formatShortcut(cmd.keys[0])}</span>
      </div>
    `).join('');
    
    results.querySelectorAll('.command-palette-item').forEach(item => {
      item.addEventListener('click', () => {
        const cmdId = item.dataset.commandId;
        const cmd = this.commands.get(cmdId);
        if (cmd) {
          this.toggleCommandPalette();
          cmd.action();
        }
      });
    });
    
    this.selectedIndex = 0;
  }
  
  handlePaletteKeydown(e) {
    const items = document.querySelectorAll('.command-palette-item');
    
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      this.selectedIndex = Math.min(this.selectedIndex + 1, items.length - 1);
      this.updateSelectedItem(items);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      this.selectedIndex = Math.max(this.selectedIndex - 1, 0);
      this.updateSelectedItem(items);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const selected = items[this.selectedIndex];
      if (selected) {
        selected.click();
      }
    } else if (e.key === 'Escape') {
      this.toggleCommandPalette();
    }
  }
  
  updateSelectedItem(items) {
    items.forEach((item, index) => {
      item.classList.toggle('selected', index === this.selectedIndex);
    });
    
    const selected = items[this.selectedIndex];
    if (selected) {
      selected.scrollIntoView({ block: 'nearest' });
    }
  }
  
  formatShortcut(shortcut) {
    return shortcut
      .replace('ctrl', '⌃')
      .replace('cmd', '⌘')
      .replace('alt', '⌥')
      .replace('shift', '⇧')
      .replace('+', ' ')
      .toUpperCase();
  }
  
  focusChatInput() {
    const input = document.getElementById('message-input') || 
                  document.querySelector('.command-input');
    if (input) {
      input.focus();
    }
  }
  
  newConversation() {
    if (typeof clearChat === 'function') {
      clearChat();
    }
    
    if (window.toastController) {
      window.toastController.show({
        type: 'success',
        title: 'New Conversation',
        message: 'Started a new conversation',
        duration: 2000
      });
    }
  }
  
  handleEscape() {
    if (this.commandPaletteOpen) {
      this.toggleCommandPalette();
      return;
    }
    
    const modal = document.querySelector('.modal.active');
    if (modal) {
      modal.classList.remove('active');
    }
  }
  
  navigateTo(section) {
    if (window.sidebarController) {
      window.sidebarController.navigateToSection(section);
    } else {
      if (typeof switchTab === 'function') {
        switchTab(section);
      }
    }
  }
  
  copyLastResponse() {
    const messages = document.querySelectorAll('.message-card.ai-message, .ai-message');
    const lastMessage = messages[messages.length - 1];
    
    if (lastMessage) {
      const content = lastMessage.querySelector('.message-content')?.textContent || 
                      lastMessage.textContent;
      navigator.clipboard.writeText(content.trim()).then(() => {
        if (window.toastController) {
          window.toastController.show({
            type: 'success',
            title: 'Copied',
            message: 'Response copied to clipboard',
            duration: 2000
          });
        }
      });
    }
  }
  
  toggleVoice() {
    if (typeof toggleVoiceInput === 'function') {
      toggleVoiceInput();
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.keyboardCommands = new KeyboardCommands();
});
