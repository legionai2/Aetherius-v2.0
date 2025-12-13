/**
 * Responsive Design Utilities
 * Handles responsive behavior and viewport changes
 */

class ResponsiveController {
  constructor() {
    this.breakpoints = {
      mobile: 768,
      tablet: 1024,
      desktop: 1280
    };
    
    this.currentBreakpoint = null;
    this.listeners = new Map();
    
    this.init();
  }
  
  init() {
    this.updateBreakpoint();
    
    window.addEventListener('resize', this.debounce(() => {
      this.handleResize();
    }, 100));
    
    window.addEventListener('orientationchange', () => {
      setTimeout(() => this.handleResize(), 100);
    });
    
    if ('visualViewport' in window) {
      window.visualViewport.addEventListener('resize', () => {
        this.handleViewportChange();
      });
    }
    
    this.setupMobileOptimizations();
  }
  
  updateBreakpoint() {
    const width = window.innerWidth;
    let newBreakpoint;
    
    if (width <= this.breakpoints.mobile) {
      newBreakpoint = 'mobile';
    } else if (width <= this.breakpoints.tablet) {
      newBreakpoint = 'tablet';
    } else {
      newBreakpoint = 'desktop';
    }
    
    if (newBreakpoint !== this.currentBreakpoint) {
      const oldBreakpoint = this.currentBreakpoint;
      this.currentBreakpoint = newBreakpoint;
      
      document.body.dataset.breakpoint = newBreakpoint;
      
      this.notifyListeners('breakpointChange', { 
        from: oldBreakpoint, 
        to: newBreakpoint 
      });
    }
    
    return this.currentBreakpoint;
  }
  
  handleResize() {
    this.updateBreakpoint();
    this.notifyListeners('resize', { 
      width: window.innerWidth, 
      height: window.innerHeight 
    });
  }
  
  handleViewportChange() {
    const vh = window.visualViewport?.height || window.innerHeight;
    document.documentElement.style.setProperty('--vh', `${vh * 0.01}px`);
    
    const isKeyboardOpen = window.innerHeight > vh * 1.1;
    document.body.classList.toggle('keyboard-open', isKeyboardOpen);
    
    this.notifyListeners('viewportChange', { 
      height: vh, 
      keyboardOpen: isKeyboardOpen 
    });
  }
  
  setupMobileOptimizations() {
    if (this.isTouchDevice()) {
      document.body.classList.add('touch-device');
      
      this.setupTouchFeedback();
      
      this.preventDoubleTapZoom();
    }
    
    this.preventOverscroll();
    
    this.setupSafeAreas();
  }
  
  setupTouchFeedback() {
    document.addEventListener('touchstart', (e) => {
      const target = e.target.closest('button, a, .clickable');
      if (target) {
        target.classList.add('touch-active');
      }
    }, { passive: true });
    
    document.addEventListener('touchend', () => {
      document.querySelectorAll('.touch-active').forEach(el => {
        el.classList.remove('touch-active');
      });
    }, { passive: true });
  }
  
  preventDoubleTapZoom() {
    let lastTouchEnd = 0;
    document.addEventListener('touchend', (e) => {
      const now = Date.now();
      if (now - lastTouchEnd <= 300) {
        e.preventDefault();
      }
      lastTouchEnd = now;
    }, { passive: false });
  }
  
  preventOverscroll() {
    document.body.style.overscrollBehavior = 'none';
  }
  
  setupSafeAreas() {
    const root = document.documentElement;
    
    if (CSS.supports('padding-bottom: env(safe-area-inset-bottom)')) {
      root.style.setProperty('--safe-area-top', 'env(safe-area-inset-top)');
      root.style.setProperty('--safe-area-bottom', 'env(safe-area-inset-bottom)');
      root.style.setProperty('--safe-area-left', 'env(safe-area-inset-left)');
      root.style.setProperty('--safe-area-right', 'env(safe-area-inset-right)');
    }
  }
  
  isTouchDevice() {
    return 'ontouchstart' in window || 
           navigator.maxTouchPoints > 0 || 
           navigator.msMaxTouchPoints > 0;
  }
  
  isMobile() {
    return this.currentBreakpoint === 'mobile';
  }
  
  isTablet() {
    return this.currentBreakpoint === 'tablet';
  }
  
  isDesktop() {
    return this.currentBreakpoint === 'desktop';
  }
  
  getBreakpoint() {
    return this.currentBreakpoint;
  }
  
  on(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event).add(callback);
    
    return () => this.off(event, callback);
  }
  
  off(event, callback) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).delete(callback);
    }
  }
  
  notifyListeners(event, data) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).forEach(callback => {
        try {
          callback(data);
        } catch (err) {
          console.error('Responsive listener error:', err);
        }
      });
    }
  }
  
  debounce(func, wait) {
    let timeout;
    return (...args) => {
      clearTimeout(timeout);
      timeout = setTimeout(() => func.apply(this, args), wait);
    };
  }
  
  matchMedia(query) {
    return window.matchMedia(query).matches;
  }
  
  prefersDarkMode() {
    return this.matchMedia('(prefers-color-scheme: dark)');
  }
  
  prefersReducedMotion() {
    return this.matchMedia('(prefers-reduced-motion: reduce)');
  }
  
  prefersHighContrast() {
    return this.matchMedia('(prefers-contrast: high)');
  }
}

const responsiveStyles = document.createElement('style');
responsiveStyles.textContent = `
  .touch-device button:active,
  .touch-device a:active,
  .touch-device .clickable:active,
  .touch-active {
    opacity: 0.7;
    transform: scale(0.98);
  }
  
  .keyboard-open .command-bar-container {
    position: fixed;
    bottom: 0;
  }
  
  .keyboard-open .sidebar {
    display: none;
  }
  
  @media (max-width: 768px) {
    .hide-on-keyboard.keyboard-open {
      display: none !important;
    }
  }
  
  :root {
    --vh: 1vh;
  }
  
  .full-height {
    height: 100vh;
    height: calc(var(--vh, 1vh) * 100);
  }
`;
document.head.appendChild(responsiveStyles);

document.addEventListener('DOMContentLoaded', () => {
  window.responsiveController = new ResponsiveController();
});
