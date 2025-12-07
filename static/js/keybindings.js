/**
 * Key Bindings Manager - Frontend
 * Handles keyboard shortcuts, recording, and runtime execution
 * Supports multi-key combos (Ctrl+Shift+K), conflict popups, real-time previews
 */

const KeyBindingsManager = {
    bindings: {},
    categories: {},
    enabled: false,
    recording: false,
    recordingTarget: null,
    recordedKeys: [],
    actionLog: [],
    debugMode: false,
    
    log(message, data = null) {
        const timestamp = new Date().toISOString();
        const logEntry = { timestamp, message, data };
        this.actionLog.push(logEntry);
        if (this.actionLog.length > 100) this.actionLog.shift();
        if (this.debugMode) {
            console.log(`[KeyBindings ${timestamp}]`, message, data || '');
        }
    },
    
    getActionLog() {
        return [...this.actionLog];
    },
    
    clearActionLog() {
        this.actionLog = [];
    },
    
    async init() {
        try {
            const response = await fetch('/api/settings/keybinds', {
                credentials: 'include'
            });
            
            if (!response.ok) {
                console.log('[KeyBindings] Feature disabled or error');
                return;
            }
            
            const data = await response.json();
            this.bindings = data.bindings || {};
            this.categories = data.categories || {};
            this.enabled = data.enabled || false;
            
            if (this.enabled) {
                this.attachGlobalListener();
                console.log('[KeyBindings] Initialized with', Object.keys(this.bindings).length, 'bindings');
            }
        } catch (error) {
            console.error('[KeyBindings] Init error:', error);
        }
    },
    
    attachGlobalListener() {
        document.addEventListener('keydown', (e) => this.handleKeyDown(e));
    },
    
    handleKeyDown(e) {
        if (this.recording) {
            this.recordKey(e);
            return;
        }
        
        if (this.isInputFocused()) {
            return;
        }
        
        const bind = this.eventToBind(e);
        const action = this.getActionForBind(bind);
        
        if (action) {
            e.preventDefault();
            e.stopPropagation();
            this.executeAction(action);
        }
    },
    
    isInputFocused() {
        const active = document.activeElement;
        if (!active) return false;
        
        const tag = active.tagName.toLowerCase();
        const isEditable = active.getAttribute('contenteditable') === 'true';
        
        return tag === 'input' || tag === 'textarea' || tag === 'select' || isEditable;
    },
    
    eventToBind(e) {
        const parts = [];
        
        if (e.ctrlKey || e.metaKey) parts.push('ctrl');
        if (e.altKey) parts.push('alt');
        if (e.shiftKey) parts.push('shift');
        
        const key = e.key.toLowerCase();
        const keyMap = {
            'control': null,
            'alt': null,
            'shift': null,
            'meta': null,
            ' ': 'space',
            'arrowup': 'arrowup',
            'arrowdown': 'arrowdown',
            'arrowleft': 'arrowleft',
            'arrowright': 'arrowright'
        };
        
        const mappedKey = keyMap.hasOwnProperty(key) ? keyMap[key] : key;
        if (mappedKey) {
            parts.push(mappedKey);
        }
        
        return parts.join('+');
    },
    
    getActionForBind(bind) {
        for (const [actionId, binding] of Object.entries(this.bindings)) {
            if (binding.bind === bind) {
                return actionId;
            }
        }
        return null;
    },
    
    showConflictPopup(conflicts, onConfirm, onCancel) {
        const existingPopup = document.getElementById('keybind-conflict-popup');
        if (existingPopup) existingPopup.remove();
        
        const conflictList = conflicts.map(c => 
            `<li class="text-yellow-400">${c.action}: ${c.description || 'No description'}</li>`
        ).join('');
        
        const popup = document.createElement('div');
        popup.id = 'keybind-conflict-popup';
        popup.className = 'fixed inset-0 bg-black/80 flex items-center justify-center z-[100]';
        popup.innerHTML = `
            <div class="bg-gray-900 border border-yellow-500/50 rounded-lg p-6 max-w-md shadow-lg shadow-yellow-500/20">
                <h3 class="text-xl font-bold text-yellow-400 mb-3">Binding Conflict Detected</h3>
                <p class="text-gray-300 mb-3">This key binding conflicts with:</p>
                <ul class="list-disc list-inside mb-4 space-y-1">${conflictList}</ul>
                <p class="text-gray-400 text-sm mb-4">Override will clear the conflicting bindings.</p>
                <div class="flex justify-end gap-3">
                    <button id="conflict-cancel" class="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded">Cancel</button>
                    <button id="conflict-override" class="px-4 py-2 bg-yellow-600 hover:bg-yellow-500 text-white rounded">Override</button>
                </div>
            </div>
        `;
        document.body.appendChild(popup);
        
        document.getElementById('conflict-cancel').onclick = () => {
            popup.remove();
            if (onCancel) onCancel();
        };
        document.getElementById('conflict-override').onclick = () => {
            popup.remove();
            if (onConfirm) onConfirm();
        };
        
        this.log('Conflict popup shown', { conflicts: conflicts.map(c => c.action) });
    },
    
    showPreviewToast(message, type = 'info') {
        const existingToast = document.getElementById('keybind-preview-toast');
        if (existingToast) existingToast.remove();
        
        const colors = {
            info: 'bg-blue-600',
            success: 'bg-green-600',
            error: 'bg-red-600',
            warning: 'bg-yellow-600'
        };
        
        const toast = document.createElement('div');
        toast.id = 'keybind-preview-toast';
        toast.className = `fixed bottom-4 right-4 ${colors[type]} text-white px-4 py-2 rounded-lg shadow-lg z-50 animate-pulse`;
        toast.textContent = message;
        document.body.appendChild(toast);
        
        setTimeout(() => toast.remove(), 2000);
    },
    
    async testBindPreview(bind, actionId) {
        this.log('Testing bind preview', { bind, actionId });
        this.showPreviewToast(`Testing: ${bind} → ${actionId}`, 'info');
        
        await new Promise(resolve => setTimeout(resolve, 500));
        this.executeAction(actionId, true);
        
        this.showPreviewToast(`Executed: ${actionId}`, 'success');
        return true;
    },
    
    formatBindDisplay(bind) {
        if (!bind) return 'Not set';
        return bind.split('+').map(key => {
            const keyMap = {
                'ctrl': '⌃',
                'alt': '⌥',
                'shift': '⇧',
                'meta': '⌘',
                'arrowup': '↑',
                'arrowdown': '↓',
                'arrowleft': '←',
                'arrowright': '→',
                'enter': '↵',
                'escape': 'Esc',
                'backspace': '⌫',
                'delete': '⌦',
                'space': '␣'
            };
            return `<kbd class="bg-gray-700 px-1.5 py-0.5 rounded text-xs">${keyMap[key] || key.toUpperCase()}</kbd>`;
        }).join(' + ');
    },
    
    executeAction(actionId, isPreview = false) {
        const binding = this.bindings[actionId];
        const bindKey = binding ? binding.bind : 'unknown';
        const logPrefix = isPreview ? '[PREVIEW]' : '[ACTION]';
        
        this.log(`${logPrefix} Executing: ${actionId}`, { bind: bindKey, preview: isPreview });
        console.log(`[KeyBindings] ${logPrefix} Executing:`, actionId, 'via', bindKey);
        
        if (!isPreview) {
            this.showPreviewToast(`${bindKey} → ${actionId}`, 'success');
        }
        
        const actions = {
            'quick_chat': () => {
                if (typeof switchTab === 'function') switchTab('chat');
                const input = document.getElementById('message-input');
                if (input) input.focus();
                this.log('Opened Chat tab, focused message input');
            },
            'open_tasks': () => {
                if (typeof switchTab === 'function') switchTab('tasks');
                this.log('Opened Tasks tab');
            },
            'open_notes': () => {
                if (typeof switchTab === 'function') switchTab('notes');
                this.log('Opened Notes tab');
            },
            'open_settings': () => {
                if (typeof switchTab === 'function') switchTab('settings');
                this.log('Opened Settings tab');
            },
            'open_shell': () => {
                if (typeof switchTab === 'function') switchTab('shell');
                this.log('Opened Shell tab');
            },
            'open_projects': () => {
                if (typeof switchTab === 'function') switchTab('projects');
                this.log('Opened Projects tab');
            },
            'toggle_sidebar': () => {
                const sidebar = document.querySelector('.sidebar, #sidebar');
                if (sidebar) {
                    sidebar.classList.toggle('hidden');
                }
            },
            'search': () => {
                const searchInput = document.querySelector('#search-input, [data-search]');
                if (searchInput) searchInput.focus();
            },
            'new_task': () => {
                if (typeof switchTab === 'function') switchTab('tasks');
                const addBtn = document.querySelector('#add-task-btn, [data-add-task]');
                if (addBtn) addBtn.click();
            },
            'new_note': () => {
                if (typeof switchTab === 'function') switchTab('notes');
                const addBtn = document.querySelector('#add-note-btn, [data-add-note]');
                if (addBtn) addBtn.click();
            },
            'run_ooda': () => {
                if (typeof runOODAAnalysis === 'function') {
                    runOODAAnalysis();
                }
            },
            'voice_input': () => {
                if (typeof toggleVoiceInput === 'function') {
                    toggleVoiceInput();
                    this.log('Toggled voice input');
                }
            },
            'clear_chat': () => {
                const chatMessages = document.getElementById('chat-messages');
                if (chatMessages) {
                    chatMessages.innerHTML = '<div class="text-center text-gray-400 mt-20"><p class="text-xl mb-2">Chat cleared</p></div>';
                    this.log('Cleared chat history');
                }
            },
            'send_message': () => {
                const form = document.querySelector('form[onsubmit*="sendMessage"]');
                if (form) {
                    form.dispatchEvent(new Event('submit', { cancelable: true }));
                    this.log('Sent message');
                }
            },
            'focus_input': () => {
                const input = document.getElementById('message-input');
                if (input) {
                    input.focus();
                    this.log('Focused message input');
                }
            }
        };
        
        if (actions[actionId]) {
            actions[actionId]();
        } else {
            console.log('[KeyBindings] Unknown action:', actionId);
        }
    },
    
    startRecording(targetElement, actionId) {
        this.recording = true;
        this.recordingTarget = targetElement;
        this.recordingActionId = actionId;
        this.recordedKeys = [];
        
        targetElement.classList.add('recording');
        targetElement.textContent = 'Press keys...';
        targetElement.dataset.originalBind = targetElement.textContent;
    },
    
    recordKey(e) {
        e.preventDefault();
        e.stopPropagation();
        
        if (e.key === 'Escape') {
            this.cancelRecording();
            return;
        }
        
        const bind = this.eventToBind(e);
        
        if (bind && !['ctrl', 'alt', 'shift', 'meta'].includes(bind)) {
            this.finishRecording(bind);
        }
    },
    
    async finishRecording(bind) {
        this.recording = false;
        
        if (!this.recordingTarget || !this.recordingActionId) {
            return;
        }
        
        const validation = await this.validateBind(bind, this.recordingActionId);
        
        if (!validation.valid) {
            this.recordingTarget.classList.remove('recording');
            this.recordingTarget.classList.add('error');
            this.recordingTarget.textContent = validation.error;
            
            setTimeout(() => {
                this.recordingTarget.classList.remove('error');
                this.recordingTarget.textContent = this.bindings[this.recordingActionId]?.bind || 'Click to bind';
            }, 2000);
            return;
        }
        
        if (validation.conflicts && validation.conflicts.length > 0) {
            const conflicts = validation.conflicts;
            const target = this.recordingTarget;
            const actionId = this.recordingActionId;
            
            this.showConflictPopup(
                conflicts,
                async () => {
                    const success = await this.updateBinding(actionId, bind, true);
                    if (success) {
                        target.classList.remove('recording');
                        target.textContent = validation.normalized;
                        target.classList.add('success');
                        setTimeout(() => target.classList.remove('success'), 1000);
                        this.log('Binding updated with force override', { actionId, bind });
                    }
                },
                () => {
                    this.cancelRecording();
                }
            );
            return;
        }
        
        const success = await this.updateBinding(this.recordingActionId, bind, false);
        
        if (success) {
            this.recordingTarget.classList.remove('recording');
            this.recordingTarget.textContent = validation.normalized;
            this.recordingTarget.classList.add('success');
            
            setTimeout(() => {
                this.recordingTarget.classList.remove('success');
            }, 1000);
        } else {
            this.cancelRecording();
        }
        
        this.recordingTarget = null;
        this.recordingActionId = null;
    },
    
    cancelRecording() {
        this.recording = false;
        
        if (this.recordingTarget) {
            this.recordingTarget.classList.remove('recording');
            this.recordingTarget.textContent = this.bindings[this.recordingActionId]?.bind || 'Click to bind';
        }
        
        this.recordingTarget = null;
        this.recordingActionId = null;
    },
    
    async validateBind(bind, excludeAction) {
        try {
            const response = await fetch('/api/settings/keybinds/validate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({ bind, exclude_action: excludeAction })
            });
            
            return await response.json();
        } catch (error) {
            return { valid: false, error: 'Validation failed' };
        }
    },
    
    async updateBinding(actionId, bind, force = false) {
        try {
            const response = await fetch(`/api/settings/keybinds/${actionId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({ bind, force })
            });
            
            if (response.ok) {
                this.bindings[actionId] = {
                    ...this.bindings[actionId],
                    bind
                };
                return true;
            }
            return false;
        } catch (error) {
            console.error('[KeyBindings] Update error:', error);
            return false;
        }
    },
    
    async createBinding(actionId, bind, description, category) {
        try {
            const response = await fetch('/api/settings/keybinds', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({ action_id: actionId, bind, description, category })
            });
            
            if (response.ok) {
                await this.init();
                return true;
            }
            return false;
        } catch (error) {
            console.error('[KeyBindings] Create error:', error);
            return false;
        }
    },
    
    async deleteBinding(actionId) {
        try {
            const response = await fetch(`/api/settings/keybinds/${actionId}`, {
                method: 'DELETE',
                credentials: 'include'
            });
            
            if (response.ok) {
                await this.init();
                return true;
            }
            return false;
        } catch (error) {
            console.error('[KeyBindings] Delete error:', error);
            return false;
        }
    },
    
    async resetAll() {
        try {
            const response = await fetch('/api/settings/keybinds/reset', {
                method: 'POST',
                credentials: 'include'
            });
            
            if (response.ok) {
                await this.init();
                return true;
            }
            return false;
        } catch (error) {
            console.error('[KeyBindings] Reset error:', error);
            return false;
        }
    },
    
    async exportBindings() {
        try {
            const response = await fetch('/api/settings/keybinds/export', {
                credentials: 'include'
            });
            
            if (response.ok) {
                const blob = await response.blob();
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'keybindings.json';
                a.click();
                URL.revokeObjectURL(url);
                return true;
            }
            return false;
        } catch (error) {
            console.error('[KeyBindings] Export error:', error);
            return false;
        }
    },
    
    async importBindings(jsonStr, merge = false) {
        try {
            const response = await fetch('/api/settings/keybinds/import', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({ json: jsonStr, merge })
            });
            
            if (response.ok) {
                await this.init();
                return true;
            }
            return false;
        } catch (error) {
            console.error('[KeyBindings] Import error:', error);
            return false;
        }
    },
    
    renderSettingsUI(container) {
        if (!container) return;
        
        const categoryGroups = {};
        
        for (const [actionId, binding] of Object.entries(this.bindings)) {
            const cat = binding.category || 'custom';
            if (!categoryGroups[cat]) {
                categoryGroups[cat] = [];
            }
            categoryGroups[cat].push({ actionId, ...binding });
        }
        
        let html = `
            <div class="keybindings-header flex justify-between items-center mb-4">
                <div class="text-sm text-gray-400">
                    Click on a binding to record a new shortcut. Press Escape to cancel. Multi-key combos supported (Ctrl+Shift+K).
                </div>
                <div class="flex gap-2 flex-wrap">
                    <button onclick="KeyBindingsManager.showAddModal()" class="bg-green-500/20 hover:bg-green-500/30 text-green-400 px-3 py-1 rounded text-sm">+ Add Custom</button>
                    <button onclick="KeyBindingsManager.exportBindings()" class="bg-blue-500/20 hover:bg-blue-500/30 text-blue-400 px-3 py-1 rounded text-sm">Export</button>
                    <button onclick="document.getElementById('keybind-import-file').click()" class="bg-purple-500/20 hover:bg-purple-500/30 text-purple-400 px-3 py-1 rounded text-sm">Import</button>
                    <button onclick="KeyBindingsManager.showActionLog()" class="bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-400 px-3 py-1 rounded text-sm">View Log</button>
                    <button onclick="KeyBindingsManager.confirmReset()" class="bg-red-500/20 hover:bg-red-500/30 text-red-400 px-3 py-1 rounded text-sm">Reset All</button>
                    <input type="file" id="keybind-import-file" accept=".json" class="hidden" onchange="KeyBindingsManager.handleImportFile(event)">
                </div>
            </div>
        `;
        
        for (const [category, catBindings] of Object.entries(categoryGroups)) {
            const categoryName = this.categories[category] || category;
            
            html += `
                <div class="keybindings-category mb-4">
                    <h4 class="text-sm font-bold text-gray-300 mb-2 uppercase tracking-wider">${categoryName}</h4>
                    <div class="grid gap-2">
            `;
            
            for (const binding of catBindings) {
                const isCustom = binding.custom ? true : false;
                
                html += `
                    <div class="keybinding-row flex items-center justify-between bg-gray-800/50 rounded px-3 py-2 hover:bg-gray-800/70 transition-colors group">
                        <div class="flex-1">
                            <span class="text-white">${binding.description || binding.actionId}</span>
                            <span class="text-gray-500 text-xs ml-2">${binding.actionId}</span>
                        </div>
                        <div class="flex items-center gap-2">
                            <button 
                                class="keybind-button bg-gray-700 hover:bg-gray-600 px-3 py-1 rounded text-sm font-mono min-w-[100px] text-center transition-all"
                                onclick="KeyBindingsManager.startRecording(this, '${binding.actionId}')"
                                title="Click to record new shortcut"
                            >${binding.bind || 'Not set'}</button>
                            <button 
                                onclick="KeyBindingsManager.testBindPreview('${binding.bind}', '${binding.actionId}')"
                                class="opacity-0 group-hover:opacity-100 text-blue-400 hover:text-blue-300 text-sm px-2 transition-opacity"
                                title="Test this binding"
                            >Test</button>
                            ${isCustom ? `
                                <button onclick="KeyBindingsManager.deleteBinding('${binding.actionId}')" class="text-red-400 hover:text-red-300 text-sm px-2">Delete</button>
                            ` : ''}
                        </div>
                    </div>
                `;
            }
            
            html += `
                    </div>
                </div>
            `;
        }
        
        container.innerHTML = html;
    },
    
    showAddModal() {
        const modal = document.createElement('div');
        modal.id = 'keybind-add-modal';
        modal.className = 'fixed inset-0 bg-black/70 flex items-center justify-center z-50';
        modal.innerHTML = `
            <div class="aetherius-card rounded-lg p-6 w-full max-w-md">
                <h3 class="text-xl font-bold text-blue-400 mb-4">Add Custom Binding</h3>
                <div class="space-y-4">
                    <div>
                        <label class="block text-gray-400 text-sm mb-1">Action ID</label>
                        <input type="text" id="new-action-id" class="w-full bg-gray-900/50 border border-blue-400/30 rounded px-3 py-2 text-white" placeholder="my_custom_action">
                    </div>
                    <div>
                        <label class="block text-gray-400 text-sm mb-1">Description</label>
                        <input type="text" id="new-action-desc" class="w-full bg-gray-900/50 border border-blue-400/30 rounded px-3 py-2 text-white" placeholder="What this shortcut does">
                    </div>
                    <div>
                        <label class="block text-gray-400 text-sm mb-1">Key Binding</label>
                        <input type="text" id="new-action-bind" class="w-full bg-gray-900/50 border border-blue-400/30 rounded px-3 py-2 text-white font-mono" placeholder="ctrl+shift+x" readonly>
                        <button onclick="KeyBindingsManager.recordInModal()" class="mt-2 text-sm text-blue-400 hover:text-blue-300">Click to record</button>
                    </div>
                    <div>
                        <label class="block text-gray-400 text-sm mb-1">Category</label>
                        <select id="new-action-category" class="w-full bg-gray-900/50 border border-blue-400/30 rounded px-3 py-2 text-white">
                            ${Object.entries(this.categories).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}
                        </select>
                    </div>
                </div>
                <div class="flex justify-end gap-2 mt-6">
                    <button onclick="KeyBindingsManager.closeAddModal()" class="px-4 py-2 rounded bg-gray-700 hover:bg-gray-600 text-white">Cancel</button>
                    <button onclick="KeyBindingsManager.saveNewBinding()" class="px-4 py-2 rounded bg-blue-500 hover:bg-blue-600 text-white">Save</button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
    },
    
    closeAddModal() {
        const modal = document.getElementById('keybind-add-modal');
        if (modal) modal.remove();
    },
    
    recordInModal() {
        const input = document.getElementById('new-action-bind');
        if (!input) return;
        
        input.value = 'Press keys...';
        input.classList.add('recording');
        
        const handler = (e) => {
            e.preventDefault();
            
            if (e.key === 'Escape') {
                input.value = '';
                input.classList.remove('recording');
                document.removeEventListener('keydown', handler);
                return;
            }
            
            const bind = this.eventToBind(e);
            if (bind && !['ctrl', 'alt', 'shift', 'meta'].includes(bind)) {
                input.value = bind;
                input.classList.remove('recording');
                document.removeEventListener('keydown', handler);
            }
        };
        
        document.addEventListener('keydown', handler);
    },
    
    async saveNewBinding() {
        const actionId = document.getElementById('new-action-id')?.value.trim();
        const description = document.getElementById('new-action-desc')?.value.trim();
        const bind = document.getElementById('new-action-bind')?.value.trim();
        const category = document.getElementById('new-action-category')?.value || 'custom';
        
        if (!actionId || !bind) {
            alert('Action ID and binding are required');
            return;
        }
        
        const success = await this.createBinding(actionId, bind, description, category);
        
        if (success) {
            this.closeAddModal();
            this.renderSettingsUI(document.getElementById('keybindings-container'));
        } else {
            alert('Failed to create binding');
        }
    },
    
    confirmReset() {
        if (confirm('Reset all key bindings to defaults? This cannot be undone.')) {
            this.resetAll().then(() => {
                this.renderSettingsUI(document.getElementById('keybindings-container'));
            });
        }
    },
    
    showActionLog() {
        const logs = this.getActionLog();
        const existingModal = document.getElementById('keybind-log-modal');
        if (existingModal) existingModal.remove();
        
        const logHtml = logs.length > 0 
            ? logs.slice(-20).map(l => `<div class="text-xs text-gray-300 py-1 border-b border-gray-700"><span class="text-gray-500">${l.timestamp.split('T')[1].split('.')[0]}</span> ${l.message}</div>`).join('')
            : '<div class="text-gray-500 text-center py-4">No actions logged yet. Use keyboard shortcuts to see logs.</div>';
        
        const modal = document.createElement('div');
        modal.id = 'keybind-log-modal';
        modal.className = 'fixed inset-0 bg-black/70 flex items-center justify-center z-50';
        modal.innerHTML = `
            <div class="aetherius-card rounded-lg p-6 w-full max-w-lg max-h-[80vh] overflow-hidden flex flex-col">
                <div class="flex justify-between items-center mb-4">
                    <h3 class="text-xl font-bold text-cyan-400">Action Log</h3>
                    <span class="text-gray-500 text-sm">${logs.length} entries</span>
                </div>
                <div class="flex-1 overflow-y-auto bg-gray-900/50 rounded p-3 max-h-[50vh]">${logHtml}</div>
                <div class="flex justify-end gap-2 mt-4">
                    <button onclick="KeyBindingsManager.clearActionLog(); KeyBindingsManager.showActionLog();" class="px-4 py-2 rounded bg-red-700 hover:bg-red-600 text-white text-sm">Clear</button>
                    <button onclick="document.getElementById('keybind-log-modal').remove()" class="px-4 py-2 rounded bg-gray-700 hover:bg-gray-600 text-white">Close</button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        this.log('Opened action log viewer');
    },
    
    async handleImportFile(event) {
        const file = event.target.files[0];
        if (!file) return;
        
        const reader = new FileReader();
        reader.onload = async (e) => {
            const merge = confirm('Merge with existing bindings? (Cancel to replace all)');
            const success = await this.importBindings(e.target.result, merge);
            
            if (success) {
                this.renderSettingsUI(document.getElementById('keybindings-container'));
                alert('Bindings imported successfully');
            } else {
                alert('Failed to import bindings');
            }
        };
        reader.readAsText(file);
        
        event.target.value = '';
    }
};

document.addEventListener('DOMContentLoaded', () => {
    KeyBindingsManager.init();
});
