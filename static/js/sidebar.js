/**
 * Sidebar Navigation Controller
 * Integrates with existing switchTab() function from index.html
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
      this.toggle.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        this.toggleExpanded();
      });
    }
    
    this.items.forEach(item => {
      item.addEventListener('click', (e) => this.handleNavigation(e, item));
    });
    
    const expanded = localStorage.getItem('sidebar-expanded') === 'true';
    if (expanded && this.sidebar) {
      this.sidebar.classList.add('expanded');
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
    const isExpanded = this.sidebar.classList.contains('expanded');
    localStorage.setItem('sidebar-expanded', isExpanded);
  }
  
  handleNavigation(e, item) {
    e.preventDefault();
    e.stopPropagation();
    
    const section = item.dataset.section;
    if (!section) return;
    
    this.navigateToSection(section);
  }
  
  navigateToSection(section) {
    this.items.forEach(i => i.classList.remove('active'));
    
    document.querySelectorAll(`.sidebar-item[data-section="${section}"]`).forEach(item => {
      item.classList.add('active');
    });
    
    if (typeof switchTab === 'function') {
      switchTab(section);
    } else {
      this.showSection(section);
    }
    
    this.currentSection = section;
    window.location.hash = section;
  }
  
  showSection(section) {
    document.querySelectorAll('[id^="content-"]').forEach(el => {
      el.classList.add('hidden');
    });
    
    const legacyTarget = document.getElementById(`content-${section}`);
    if (legacyTarget) {
      legacyTarget.classList.remove('hidden');
      legacyTarget.classList.add('fade-in');
    }
  }
  
  handleKeyboard(e) {
    if (window.innerWidth <= 768) return;
    
    const tabs = ['chat', 'tasks', 'notes', 'projects', 'shell', 'weather', 'habits', 'philosophy', 'settings'];
    
    if ((e.ctrlKey || e.metaKey) && e.key >= '1' && e.key <= '9') {
      e.preventDefault();
      const index = parseInt(e.key) - 1;
      if (index < tabs.length) {
        this.navigateToSection(tabs[index]);
      }
    }
    
    if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
      e.preventDefault();
      this.toggleExpanded();
    }
    
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      if (window.keyboardCommands && typeof window.keyboardCommands.togglePalette === 'function') {
        window.keyboardCommands.togglePalette();
      }
    }
  }
  
  setActiveSection(section) {
    this.navigateToSection(section);
  }
  
  getActiveSection() {
    return this.currentSection;
  }
}

window.toggleSidebar = function() {
  if (window.sidebarController) {
    window.sidebarController.toggleExpanded();
  }
};

window.updateSidebarActive = function(clickedItem) {
  if (window.sidebarController) {
    const section = clickedItem.dataset.section;
    if (section) {
      window.sidebarController.navigateToSection(section);
    }
  }
};

document.addEventListener('DOMContentLoaded', () => {
  window.sidebarController = new SidebarController();
});
