/**
 * Toast Notification System
 */

class ToastController {
  constructor() {
    this.container = null;
    this.toasts = [];
    this.maxToasts = 5;
    this.defaultDuration = 5000;
    
    this.init();
  }
  
  init() {
    this.container = document.createElement('div');
    this.container.className = 'toast-container';
    this.container.setAttribute('role', 'alert');
    this.container.setAttribute('aria-live', 'polite');
    document.body.appendChild(this.container);
  }
  
  show(options) {
    const toast = this.createToast(options);
    
    if (this.toasts.length >= this.maxToasts) {
      const oldest = this.toasts.shift();
      this.removeToast(oldest);
    }
    
    this.container.appendChild(toast.element);
    this.toasts.push(toast);
    
    requestAnimationFrame(() => {
      toast.element.style.opacity = '1';
    });
    
    if (toast.duration > 0) {
      toast.timeout = setTimeout(() => {
        this.dismiss(toast.id);
      }, toast.duration);
    }
    
    return toast.id;
  }
  
  createToast(options) {
    const id = `toast-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
    const type = options.type || 'info';
    const title = options.title || '';
    const message = options.message || '';
    const duration = options.duration !== undefined ? options.duration : this.defaultDuration;
    const actions = options.actions || [];
    
    const element = document.createElement('div');
    element.className = `toast ${type}`;
    element.id = id;
    element.setAttribute('role', 'alert');
    
    const icon = this.getIcon(type);
    
    element.innerHTML = `
      <div class="toast-icon">${icon}</div>
      <div class="toast-content">
        ${title ? `<div class="toast-title">${title}</div>` : ''}
        ${message ? `<div class="toast-message">${message}</div>` : ''}
        ${actions.length > 0 ? `
          <div class="toast-actions">
            ${actions.map((action, index) => `
              <button class="toast-action ${action.primary ? 'primary' : ''}" data-action-index="${index}">
                ${action.label}
              </button>
            `).join('')}
          </div>
        ` : ''}
      </div>
      <button class="toast-close" aria-label="Close notification">&times;</button>
      ${duration > 0 ? `<div class="toast-progress" style="animation-duration: ${duration}ms"></div>` : ''}
    `;
    
    element.querySelector('.toast-close').addEventListener('click', () => {
      this.dismiss(id);
    });
    
    actions.forEach((action, index) => {
      const btn = element.querySelector(`[data-action-index="${index}"]`);
      if (btn && action.onClick) {
        btn.addEventListener('click', () => {
          action.onClick();
          if (action.dismissOnClick !== false) {
            this.dismiss(id);
          }
        });
      }
    });
    
    return { id, element, duration, timeout: null };
  }
  
  getIcon(type) {
    const icons = {
      success: '✓',
      error: '✕',
      warning: '⚠',
      info: 'ℹ'
    };
    return icons[type] || icons.info;
  }
  
  dismiss(id) {
    const index = this.toasts.findIndex(t => t.id === id);
    if (index === -1) return;
    
    const toast = this.toasts[index];
    
    if (toast.timeout) {
      clearTimeout(toast.timeout);
    }
    
    toast.element.classList.add('exiting');
    
    setTimeout(() => {
      this.removeToast(toast);
      this.toasts.splice(index, 1);
    }, 250);
  }
  
  removeToast(toast) {
    if (toast.element && toast.element.parentNode) {
      toast.element.parentNode.removeChild(toast.element);
    }
  }
  
  dismissAll() {
    [...this.toasts].forEach(toast => {
      this.dismiss(toast.id);
    });
  }
  
  success(message, title = 'Success') {
    return this.show({ type: 'success', title, message });
  }
  
  error(message, title = 'Error') {
    return this.show({ type: 'error', title, message, duration: 8000 });
  }
  
  warning(message, title = 'Warning') {
    return this.show({ type: 'warning', title, message });
  }
  
  info(message, title = '') {
    return this.show({ type: 'info', title, message });
  }
  
  confirm(message, options = {}) {
    return new Promise((resolve) => {
      this.show({
        type: options.type || 'warning',
        title: options.title || 'Confirm',
        message,
        duration: 0,
        actions: [
          {
            label: options.cancelLabel || 'Cancel',
            onClick: () => resolve(false)
          },
          {
            label: options.confirmLabel || 'Confirm',
            primary: true,
            onClick: () => resolve(true)
          }
        ]
      });
    });
  }
  
  loading(message, title = 'Loading') {
    const id = this.show({
      type: 'info',
      title,
      message: `<span class="loading"></span> ${message}`,
      duration: 0
    });
    
    return {
      id,
      update: (newMessage) => {
        const toast = this.toasts.find(t => t.id === id);
        if (toast) {
          const msgEl = toast.element.querySelector('.toast-message');
          if (msgEl) {
            msgEl.innerHTML = `<span class="loading"></span> ${newMessage}`;
          }
        }
      },
      success: (successMessage) => {
        this.dismiss(id);
        this.success(successMessage);
      },
      error: (errorMessage) => {
        this.dismiss(id);
        this.error(errorMessage);
      },
      dismiss: () => this.dismiss(id)
    };
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.toastController = new ToastController();
  
  window.showToast = (type, message, title) => {
    if (window.toastController[type]) {
      return window.toastController[type](message, title);
    }
    return window.toastController.show({ type, message, title });
  };
});
