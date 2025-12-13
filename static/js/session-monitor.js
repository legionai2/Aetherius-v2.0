const SessionMonitor = {
    TIMEOUT_MS: 30 * 60 * 1000,
    WARNING_MS: 29 * 60 * 1000,
    CHECK_INTERVAL_MS: 60 * 1000,
    
    lastActivity: Date.now(),
    warningShown: false,
    intervalId: null,
    warningModal: null,
    
    init() {
        this.lastActivity = Date.now();
        this.setupActivityListeners();
        this.startMonitoring();
        this.createWarningModal();
    },
    
    setupActivityListeners() {
        const events = ['mousedown', 'mousemove', 'keydown', 'scroll', 'touchstart', 'click'];
        events.forEach(event => {
            document.addEventListener(event, () => this.recordActivity(), { passive: true });
        });
    },
    
    recordActivity() {
        this.lastActivity = Date.now();
        if (this.warningShown) {
            this.hideWarning();
        }
    },
    
    startMonitoring() {
        this.intervalId = setInterval(() => this.checkSession(), this.CHECK_INTERVAL_MS);
    },
    
    stopMonitoring() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
        }
    },
    
    checkSession() {
        const elapsed = Date.now() - this.lastActivity;
        
        if (elapsed >= this.TIMEOUT_MS) {
            this.handleTimeout();
        } else if (elapsed >= this.WARNING_MS && !this.warningShown) {
            this.showWarning();
        }
    },
    
    createWarningModal() {
        const modal = document.createElement('div');
        modal.id = 'session-warning-modal';
        modal.style.cssText = `
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.8);
            z-index: 10000;
            justify-content: center;
            align-items: center;
        `;
        modal.innerHTML = `
            <div style="background: var(--surface-color, #1a1a2e); padding: 2rem; border-radius: 8px; border: 1px solid var(--accent-color, #f97316); max-width: 400px; text-align: center;">
                <h3 style="color: var(--accent-color, #f97316); margin-bottom: 1rem;">Session Expiring Soon</h3>
                <p style="color: var(--text-color, #fff); margin-bottom: 1.5rem;">Your session will expire in <span id="session-countdown">60</span> seconds due to inactivity.</p>
                <button id="session-extend-btn" style="background: var(--accent-color, #f97316); color: #000; padding: 0.75rem 2rem; border: none; border-radius: 4px; cursor: pointer; font-weight: bold;">
                    Stay Logged In
                </button>
            </div>
        `;
        document.body.appendChild(modal);
        this.warningModal = modal;
        
        document.getElementById('session-extend-btn').addEventListener('click', () => {
            this.recordActivity();
            this.refreshSession();
        });
    },
    
    showWarning() {
        this.warningShown = true;
        if (this.warningModal) {
            this.warningModal.style.display = 'flex';
            this.startCountdown();
        }
    },
    
    hideWarning() {
        this.warningShown = false;
        if (this.warningModal) {
            this.warningModal.style.display = 'none';
        }
        if (this.countdownInterval) {
            clearInterval(this.countdownInterval);
        }
    },
    
    startCountdown() {
        let seconds = 60;
        const countdownEl = document.getElementById('session-countdown');
        
        this.countdownInterval = setInterval(() => {
            seconds--;
            if (countdownEl) {
                countdownEl.textContent = seconds;
            }
            if (seconds <= 0) {
                clearInterval(this.countdownInterval);
            }
        }, 1000);
    },
    
    async refreshSession() {
        try {
            const response = await fetch('/api/auth/status', {
                credentials: 'include'
            });
            if (response.ok) {
                this.lastActivity = Date.now();
            }
        } catch (error) {
            console.error('Session refresh failed:', error);
        }
    },
    
    async handleTimeout() {
        this.hideWarning();
        this.stopMonitoring();
        
        try {
            await fetch('/api/auth/logout', {
                method: 'POST',
                credentials: 'include'
            });
        } catch (error) {
            console.error('Logout request failed:', error);
        }
        
        if (typeof showToast === 'function') {
            showToast('Session expired due to inactivity', 'warning');
        }
        
        setTimeout(() => {
            window.location.reload();
        }, 2000);
    },
    
    destroy() {
        this.stopMonitoring();
        this.hideWarning();
        if (this.warningModal && this.warningModal.parentNode) {
            this.warningModal.parentNode.removeChild(this.warningModal);
        }
    }
};

if (typeof window !== 'undefined') {
    window.SessionMonitor = SessionMonitor;
}
