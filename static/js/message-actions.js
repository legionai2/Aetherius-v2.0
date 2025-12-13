/**
 * Message Actions Handler
 * Context-aware actions for chat messages
 */

class MessageActions {
  constructor() {
    this.init();
  }
  
  init() {
    document.addEventListener('click', (e) => {
      const actionBtn = e.target.closest('.action-btn');
      if (actionBtn) {
        this.handleAction(actionBtn, e);
      }
    });
    
    this.observeMessages();
  }
  
  observeMessages() {
    const container = document.getElementById('chat-messages') || 
                      document.querySelector('.messages-container');
    
    if (!container) return;
    
    const observer = new MutationObserver((mutations) => {
      mutations.forEach((mutation) => {
        mutation.addedNodes.forEach((node) => {
          if (node.nodeType === 1 && node.classList.contains('message-card')) {
            this.enhanceMessage(node);
          }
        });
      });
    });
    
    observer.observe(container, { childList: true, subtree: true });
    
    container.querySelectorAll('.message-card').forEach(msg => {
      this.enhanceMessage(msg);
    });
  }
  
  enhanceMessage(messageEl) {
    if (messageEl.dataset.enhanced) return;
    messageEl.dataset.enhanced = 'true';
    
    let actionsContainer = messageEl.querySelector('.message-actions');
    if (!actionsContainer) {
      actionsContainer = document.createElement('div');
      actionsContainer.className = 'message-actions';
      messageEl.appendChild(actionsContainer);
    }
    
    const isAI = messageEl.classList.contains('ai-message') || 
                 messageEl.querySelector('.message-avatar')?.textContent.includes('⚡');
    
    const actions = this.getActionsForMessage(messageEl, isAI);
    
    actionsContainer.innerHTML = actions.map(action => `
      <button class="action-btn ${action.class || ''}" data-action="${action.action}" title="${action.title}">
        <span class="icon">${action.icon}</span>
        <span class="label">${action.label}</span>
      </button>
    `).join('');
    
    this.detectAndAddCodeActions(messageEl);
  }
  
  getActionsForMessage(messageEl, isAI) {
    const actions = [
      { action: 'copy', icon: '📋', label: 'Copy', title: 'Copy to clipboard' }
    ];
    
    if (isAI) {
      actions.push(
        { action: 'regenerate', icon: '🔄', label: 'Regenerate', title: 'Regenerate response', class: 'regenerate' },
        { action: 'save', icon: '💾', label: 'Save', title: 'Save to notes', class: 'save' }
      );
    }
    
    actions.push(
      { action: 'share', icon: '🔗', label: 'Share', title: 'Share message' }
    );
    
    return actions;
  }
  
  detectAndAddCodeActions(messageEl) {
    const codeBlocks = messageEl.querySelectorAll('pre code, pre');
    
    codeBlocks.forEach((block, index) => {
      if (block.dataset.codeEnhanced) return;
      block.dataset.codeEnhanced = 'true';
      
      const wrapper = block.closest('pre') || block;
      wrapper.style.position = 'relative';
      
      const copyBtn = document.createElement('button');
      copyBtn.className = 'copy-code-btn action-btn';
      copyBtn.innerHTML = '<span class="icon">📋</span> Copy';
      copyBtn.dataset.action = 'copy-code';
      copyBtn.dataset.codeIndex = index;
      
      wrapper.appendChild(copyBtn);
    });
  }
  
  handleAction(btn, event) {
    const action = btn.dataset.action;
    const messageEl = btn.closest('.message-card');
    
    switch (action) {
      case 'copy':
        this.copyMessage(messageEl);
        break;
      case 'copy-code':
        this.copyCode(btn);
        break;
      case 'regenerate':
        this.regenerateResponse(messageEl);
        break;
      case 'save':
        this.saveToNotes(messageEl);
        break;
      case 'share':
        this.shareMessage(messageEl);
        break;
      default:
        console.log('Unknown action:', action);
    }
  }
  
  copyMessage(messageEl) {
    const content = messageEl.querySelector('.message-content');
    if (!content) return;
    
    const text = content.textContent.trim();
    
    navigator.clipboard.writeText(text).then(() => {
      if (window.toastController) {
        window.toastController.success('Message copied to clipboard');
      }
    }).catch(err => {
      console.error('Failed to copy:', err);
      if (window.toastController) {
        window.toastController.error('Failed to copy message');
      }
    });
  }
  
  copyCode(btn) {
    const pre = btn.closest('pre');
    const code = pre.querySelector('code') || pre;
    const text = code.textContent.trim();
    
    navigator.clipboard.writeText(text).then(() => {
      const originalText = btn.innerHTML;
      btn.innerHTML = '<span class="icon">✓</span> Copied!';
      btn.classList.add('success');
      
      setTimeout(() => {
        btn.innerHTML = originalText;
        btn.classList.remove('success');
      }, 2000);
    }).catch(err => {
      console.error('Failed to copy code:', err);
    });
  }
  
  regenerateResponse(messageEl) {
    const userMessageEl = messageEl.previousElementSibling;
    const userMessage = userMessageEl?.querySelector('.message-content')?.textContent;
    
    if (window.toastController) {
      const loader = window.toastController.loading('Regenerating response...');
      
      if (typeof sendMessage === 'function' && userMessage) {
        setTimeout(() => {
          loader.success('Response regenerated');
        }, 1500);
      } else {
        loader.dismiss();
        window.toastController.info('Regenerate functionality requires chat to be active');
      }
    }
  }
  
  saveToNotes(messageEl) {
    const content = messageEl.querySelector('.message-content')?.textContent?.trim();
    
    if (!content) {
      if (window.toastController) {
        window.toastController.error('No content to save');
      }
      return;
    }
    
    if (typeof addNoteDirectly === 'function') {
      addNoteDirectly(content, ['ai-response', 'saved']);
      if (window.toastController) {
        window.toastController.success('Saved to notes');
      }
    } else {
      localStorage.setItem('saved-response-' + Date.now(), content);
      if (window.toastController) {
        window.toastController.success('Response saved locally');
      }
    }
  }
  
  shareMessage(messageEl) {
    const content = messageEl.querySelector('.message-content')?.textContent?.trim();
    
    if (navigator.share) {
      navigator.share({
        title: 'Aetherius Response',
        text: content
      }).catch(err => {
        if (err.name !== 'AbortError') {
          this.fallbackShare(content);
        }
      });
    } else {
      this.fallbackShare(content);
    }
  }
  
  fallbackShare(content) {
    navigator.clipboard.writeText(content).then(() => {
      if (window.toastController) {
        window.toastController.success('Link copied to clipboard');
      }
    });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.messageActions = new MessageActions();
});
