/**
 * Sidebar Navigation Controller
 */

class SidebarController {
  constructor() {
    this.sidebar = document.getElementById('sidebar');
    this.toggle = document.getElementById('sidebar-toggle');
    this.items = document.querySelectorAll('.sidebar-item');
    this.currentSection = 'chat';
    
    this.init();
  }
  
  init() {
    if (this.toggle) {
      this.toggle.addEventListener('click', () => this.toggleExpanded());
    }
    
    this.items.forEach(item => {
      item.addEventListener('click', (e) => this.handleNavigation(e, item));
    });
    
    const expanded = localStorage.getItem('sidebar-expanded') === 'true';
    if (expanded && this.sidebar) {
      this.sidebar.classList.add('expanded');
      document.body.classList.add('sidebar-expanded');
    }
    
    document.addEventListener('keydown', (e) => this.handleKeyboard(e));
    
    const hash = window.location.hash.slice(1);
    if (hash) {
      this.navigateToSection(hash);
    }
  }
  
  toggleExpanded() {
    if (!this.sidebar) return;
    
    this.sidebar.classList.toggle('expanded');
    document.body.classList.toggle('sidebar-expanded');
    const isExpanded = this.sidebar.classList.contains('expanded');
    localStorage.setItem('sidebar-expanded', isExpanded);
  }
  
  handleNavigation(e, item) {
    e.preventDefault();
    
    const section = item.dataset.section;
    if (!section) return;
    
    this.navigateToSection(section);
  }
  
  navigateToSection(section) {
    if (section === this.currentSection) return;
    
    this.items.forEach(i => i.classList.remove('active'));
    
    const targetItem = document.querySelector(`.sidebar-item[data-section="${section}"]`);
    if (targetItem) {
      targetItem.classList.add('active');
    }
    
    this.showSection(section);
    this.currentSection = section;
    
    window.location.hash = section;
    
    if (window.toastController) {
      window.toastController.show({
        type: 'info',
        title: 'Navigation',
        message: `Switched to ${section}`,
        duration: 2000
      });
    }
  }
  
  showSection(section) {
    document.querySelectorAll('[data-section-content]').forEach(el => {
      el.style.display = 'none';
      el.classList.remove('fade-in');
    });
    
    const target = document.querySelector(`[data-section-content="${section}"]`);
    if (target) {
      target.style.display = 'block';
      requestAnimationFrame(() => {
        target.classList.add('fade-in');
      });
    }
    
    const legacyTarget = document.getElementById(`content-${section}`);
    if (legacyTarget && !target) {
      document.querySelectorAll('[id^="content-"]').forEach(el => {
        el.classList.add('hidden');
      });
      legacyTarget.classList.remove('hidden');
      legacyTarget.classList.add('fade-in');
    }
  }
  
  handleKeyboard(e) {
    if (window.innerWidth <= 768) return;
    
    if ((e.ctrlKey || e.metaKey) && e.key >= '1' && e.key <= '9') {
      e.preventDefault();
      const index = parseInt(e.key) - 1;
      const item = this.items[index];
      if (item) {
        const section = item.dataset.section;
        if (section) {
          this.navigateToSection(section);
        }
      }
    }
    
    if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
      e.preventDefault();
      this.toggleExpanded();
    }
  }
  
  setActiveSection(section) {
    this.navigateToSection(section);
  }
  
  getActiveSection() {
    return this.currentSection;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.sidebarController = new SidebarController();
});
