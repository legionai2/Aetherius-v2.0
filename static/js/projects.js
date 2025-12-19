/**
 * Aetherius Projects Manager - Enhanced UI
 * Replit-style file tree, editor, progress bars, and RAG integration
 */

const ProjectsManager = {
  currentProject: null,
  currentFile: null,
  projects: [],
  isEditing: false,
  
  async init() {
    await this.loadProjects();
    this.setupEventListeners();
  },
  
  setupEventListeners() {
    const searchInput = document.getElementById('project-search');
    if (searchInput) {
      searchInput.addEventListener('input', (e) => this.filterProjects(e.target.value));
    }
    
    const fileSearchInput = document.getElementById('project-file-search');
    if (fileSearchInput) {
      fileSearchInput.addEventListener('input', (e) => this.searchFiles(e.target.value));
    }
  },
  
  async loadProjects() {
    try {
      const response = await fetch('/api/projects', { credentials: 'include' });
      if (!response.ok) return;
      
      const data = await response.json();
      this.projects = data.projects || [];
      this.renderProjectsList();
    } catch (error) {
      console.error('Failed to load projects:', error);
    }
  },
  
  renderProjectsList() {
    const container = document.getElementById('projects-list');
    if (!container) return;
    
    if (this.projects.length === 0) {
      container.innerHTML = '<div class="text-center text-gray-500 py-8 col-span-2">No projects yet. Create one or upload a ZIP file.</div>';
      return;
    }
    
    container.innerHTML = this.projects.map(project => `
      <div class="aetherius-card rounded-lg p-4 cursor-pointer hover:border-green-400/50 transition-all project-card" data-id="${project.id}">
        <div class="flex justify-between items-start mb-2">
          <h3 class="font-bold text-green-400 truncate">${this.escapeHtml(project.name)}</h3>
          <span class="text-xs text-gray-500">${project.files_count || 0} files</span>
        </div>
        <p class="text-sm text-gray-400 line-clamp-2 mb-3">${this.escapeHtml(project.description || 'No description')}</p>
        <div class="flex justify-between items-center">
          <span class="text-xs text-gray-500">${this.formatDate(project.updated_at)}</span>
          <div class="flex gap-1">
            <button onclick="event.stopPropagation(); ProjectsManager.deleteProject('${project.id}')" class="text-red-400 hover:text-red-300 text-xs px-2 py-1 rounded border border-red-400/30 hover:border-red-400/50">Delete</button>
          </div>
        </div>
      </div>
    `).join('');
    
    container.querySelectorAll('.project-card').forEach(card => {
      card.addEventListener('click', () => this.openProject(card.dataset.id));
    });
  },
  
  filterProjects(query) {
    const filtered = query.trim()
      ? this.projects.filter(p => 
          p.name.toLowerCase().includes(query.toLowerCase()) ||
          (p.description || '').toLowerCase().includes(query.toLowerCase())
        )
      : this.projects;
    
    const container = document.getElementById('projects-list');
    if (!container) return;
    
    if (filtered.length === 0) {
      container.innerHTML = '<div class="text-center text-gray-500 py-8 col-span-2">No projects match your search.</div>';
      return;
    }
    
    const originalProjects = this.projects;
    this.projects = filtered;
    this.renderProjectsList();
    this.projects = originalProjects;
  },
  
  async openProject(projectId) {
    try {
      const response = await fetch(`/api/projects/${projectId}`, { credentials: 'include' });
      if (!response.ok) throw new Error('Project not found');
      
      const data = await response.json();
      this.currentProject = data.project;
      this.currentFile = null;
      this.isEditing = false;
      
      this.renderProjectViewer();
    } catch (error) {
      console.error('Failed to open project:', error);
      this.showNotification('Failed to open project', 'error');
    }
  },
  
  renderProjectViewer() {
    const projectsList = document.getElementById('projects-list');
    const headerCard = projectsList?.previousElementSibling;
    const viewer = document.getElementById('project-viewer');
    
    if (projectsList) projectsList.classList.add('hidden');
    if (headerCard) headerCard.classList.add('hidden');
    if (viewer) viewer.classList.remove('hidden');
    
    document.getElementById('project-viewer-title').textContent = this.currentProject.name;
    
    this.renderFileTree();
    this.renderDocViewer();
  },
  
  renderFileTree() {
    const container = document.getElementById('project-files-list');
    if (!container) return;
    
    const files = this.currentProject.files || [];
    
    if (files.length === 0) {
      container.innerHTML = '<div class="text-gray-500 text-xs">No files yet</div>';
      return;
    }
    
    const grouped = this.groupFilesByType(files);
    
    container.innerHTML = Object.entries(grouped).map(([type, typeFiles]) => `
      <div class="mb-2">
        <div class="text-xs text-gray-500 uppercase mb-1">${type}</div>
        ${typeFiles.map(f => `
          <div class="file-item flex items-center gap-2 px-2 py-1 rounded cursor-pointer hover:bg-gray-800/50 ${this.currentFile === f.name ? 'bg-green-900/30 border-l-2 border-green-400' : ''}" data-file="${f.name}">
            <span class="file-icon">${this.getFileIcon(f.name)}</span>
            <span class="truncate flex-1 text-sm ${this.currentFile === f.name ? 'text-green-400' : 'text-gray-300'}">${f.name}</span>
            <span class="text-xs text-gray-600">${this.formatSize(f.size)}</span>
          </div>
        `).join('')}
      </div>
    `).join('');
    
    container.querySelectorAll('.file-item').forEach(item => {
      item.addEventListener('click', () => this.openFile(item.dataset.file));
    });
  },
  
  groupFilesByType(files) {
    const groups = { 'Docs': [], 'Code': [], 'Config': [], 'Other': [] };
    
    files.forEach(f => {
      const ext = f.name.split('.').pop()?.toLowerCase() || '';
      if (['md', 'txt', 'rst'].includes(ext)) groups['Docs'].push(f);
      else if (['py', 'js', 'ts', 'html', 'css', 'sql'].includes(ext)) groups['Code'].push(f);
      else if (['json', 'yaml', 'yml', 'toml', 'ini', 'cfg', 'env'].includes(ext)) groups['Config'].push(f);
      else groups['Other'].push(f);
    });
    
    return Object.fromEntries(Object.entries(groups).filter(([_, v]) => v.length > 0));
  },
  
  getFileIcon(filename) {
    const ext = filename.split('.').pop()?.toLowerCase() || '';
    const icons = {
      'md': '📄', 'txt': '📄', 'rst': '📄',
      'py': '🐍', 'js': '🟨', 'ts': '🔷', 'html': '🌐', 'css': '🎨',
      'json': '📋', 'yaml': '📋', 'yml': '📋', 'toml': '⚙️',
      'sql': '🗃️', 'sh': '💻', 'log': '📜'
    };
    return icons[ext] || '📁';
  },
  
  async openFile(filename) {
    try {
      const response = await fetch(`/api/projects/${this.currentProject.id}/files/${encodeURIComponent(filename)}`, { credentials: 'include' });
      if (!response.ok) throw new Error('File not found');
      
      const data = await response.json();
      this.currentFile = filename;
      this.isEditing = false;
      
      this.renderFileTree();
      this.renderDocViewer(data.content);
    } catch (error) {
      console.error('Failed to open file:', error);
      this.showNotification('Failed to open file', 'error');
    }
  },
  
  renderDocViewer(content = null) {
    const viewer = document.getElementById('project-doc-viewer');
    if (!viewer) return;
    
    if (!this.currentFile) {
      viewer.innerHTML = `
        <div class="text-center text-gray-500 py-12">
          <div class="text-4xl mb-4">📂</div>
          <p>Select a file to view its contents</p>
          <p class="text-xs mt-2">Or use the search to find specific content</p>
        </div>
      `;
      return;
    }
    
    const ext = this.currentFile.split('.').pop()?.toLowerCase() || '';
    const isMarkdown = ['md', 'txt', 'rst'].includes(ext);
    const isJson = ext === 'json';
    
    let formattedContent = this.escapeHtml(content || '');
    
    if (isJson) {
      try {
        formattedContent = this.escapeHtml(JSON.stringify(JSON.parse(content), null, 2));
      } catch {}
    }
    
    viewer.innerHTML = `
      <div class="flex justify-between items-center mb-3 pb-2 border-b border-gray-700">
        <div class="flex items-center gap-2">
          <span>${this.getFileIcon(this.currentFile)}</span>
          <span class="font-mono text-green-400">${this.currentFile}</span>
        </div>
        <div class="flex gap-2">
          ${!this.isEditing ? `
            <button onclick="ProjectsManager.startEditing()" class="text-xs px-2 py-1 bg-blue-500 hover:bg-blue-600 rounded">Edit</button>
          ` : `
            <button onclick="ProjectsManager.saveFile()" class="text-xs px-2 py-1 bg-green-500 hover:bg-green-600 rounded">Save</button>
            <button onclick="ProjectsManager.cancelEditing()" class="text-xs px-2 py-1 bg-gray-600 hover:bg-gray-500 rounded">Cancel</button>
          `}
          <button onclick="ProjectsManager.deleteFile('${this.currentFile}')" class="text-xs px-2 py-1 bg-red-500/20 hover:bg-red-500/40 rounded text-red-400">Delete</button>
        </div>
      </div>
      <div id="file-content-area" class="font-mono text-sm leading-relaxed">
        ${this.isEditing ? `
          <textarea id="file-editor" class="w-full h-96 bg-gray-900 text-gray-200 p-2 rounded border border-gray-700 focus:border-green-400 outline-none resize-none font-mono text-sm">${this.escapeHtml(content || '')}</textarea>
        ` : `
          <pre class="whitespace-pre-wrap">${formattedContent || '<span class="text-gray-500">(empty file)</span>'}</pre>
        `}
      </div>
    `;
  },
  
  startEditing() {
    this.isEditing = true;
    this.openFile(this.currentFile);
  },
  
  cancelEditing() {
    this.isEditing = false;
    this.openFile(this.currentFile);
  },
  
  async saveFile() {
    const editor = document.getElementById('file-editor');
    if (!editor) return;
    
    try {
      const response = await fetch(`/api/projects/${this.currentProject.id}/files/${encodeURIComponent(this.currentFile)}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: editor.value }),
        credentials: 'include'
      });
      
      if (!response.ok) throw new Error('Failed to save');
      
      this.isEditing = false;
      this.showNotification('File saved', 'success');
      this.openFile(this.currentFile);
    } catch (error) {
      console.error('Save failed:', error);
      this.showNotification('Failed to save file', 'error');
    }
  },
  
  async deleteFile(filename) {
    if (!confirm(`Delete "${filename}"?`)) return;
    
    try {
      const response = await fetch(`/api/projects/${this.currentProject.id}/files/${encodeURIComponent(filename)}`, {
        method: 'DELETE',
        credentials: 'include'
      });
      
      if (!response.ok) throw new Error('Failed to delete');
      
      this.showNotification('File deleted', 'success');
      this.currentFile = null;
      await this.openProject(this.currentProject.id);
    } catch (error) {
      console.error('Delete failed:', error);
      this.showNotification('Failed to delete file', 'error');
    }
  },
  
  async deleteProject(projectId) {
    if (!confirm('Delete this project and all its files?')) return;
    
    try {
      const response = await fetch(`/api/projects/${projectId}`, {
        method: 'DELETE',
        credentials: 'include'
      });
      
      if (!response.ok) throw new Error('Failed to delete');
      
      this.showNotification('Project deleted', 'success');
      await this.loadProjects();
    } catch (error) {
      console.error('Delete failed:', error);
      this.showNotification('Failed to delete project', 'error');
    }
  },
  
  async searchFiles(query) {
    if (!this.currentProject || !query.trim()) return;
    
    try {
      const response = await fetch(`/api/projects/${this.currentProject.id}/search?q=${encodeURIComponent(query)}`, { credentials: 'include' });
      if (!response.ok) return;
      
      const data = await response.json();
      this.renderSearchResults(data.results);
    } catch (error) {
      console.error('Search failed:', error);
    }
  },
  
  renderSearchResults(results) {
    const viewer = document.getElementById('project-doc-viewer');
    if (!viewer) return;
    
    if (results.length === 0) {
      viewer.innerHTML = '<div class="text-center text-gray-500 py-8">No matches found</div>';
      return;
    }
    
    viewer.innerHTML = `
      <div class="text-sm text-gray-400 mb-4">Found ${results.length} files with matches</div>
      ${results.map(r => `
        <div class="mb-4 p-3 rounded bg-gray-800/50 border border-gray-700">
          <div class="flex items-center gap-2 mb-2 cursor-pointer hover:text-green-400" onclick="ProjectsManager.openFile('${r.filename}')">
            <span>${this.getFileIcon(r.filename)}</span>
            <span class="font-mono">${r.filename}</span>
            <span class="text-xs text-gray-500">(${r.score} matches)</span>
          </div>
          <div class="text-xs text-gray-400 space-y-1">
            ${r.matches.slice(0, 3).map(m => `
              <div class="font-mono truncate">Line ${m.line}: ${this.escapeHtml(m.text)}</div>
            `).join('')}
          </div>
        </div>
      `).join('')}
    `;
  },
  
  async generateDocs() {
    if (!this.currentProject) return;
    
    this.showNotification('Generating documentation...', 'info');
    
    try {
      const response = await fetch(`/api/projects/${this.currentProject.id}/docs/generate`, {
        method: 'POST',
        credentials: 'include'
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || 'Failed to generate docs');
      }
      
      this.showNotification('Documentation generated!', 'success');
      await this.openProject(this.currentProject.id);
      this.openFile(data.filename);
    } catch (error) {
      console.error('Docs generation failed:', error);
      this.showNotification(error.message || 'Failed to generate docs', 'error');
    }
  },
  
  async embedToRAG() {
    if (!this.currentProject) return;
    
    this.showNotification('Embedding files to RAG...', 'info');
    
    try {
      const response = await fetch(`/api/projects/${this.currentProject.id}/embed`, {
        method: 'POST',
        credentials: 'include'
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || 'Failed to embed');
      }
      
      this.showNotification(`Embedded ${data.embedded_chunks} chunks from ${data.files_processed} files`, 'success');
    } catch (error) {
      console.error('Embedding failed:', error);
      this.showNotification(error.message || 'Failed to embed to RAG', 'error');
    }
  },
  
  closeViewer() {
    const projectsList = document.getElementById('projects-list');
    const headerCard = projectsList?.previousElementSibling;
    const viewer = document.getElementById('project-viewer');
    
    if (projectsList) projectsList.classList.remove('hidden');
    if (headerCard) headerCard.classList.remove('hidden');
    if (viewer) viewer.classList.add('hidden');
    
    this.currentProject = null;
    this.currentFile = null;
    this.isEditing = false;
  },
  
  showNotification(message, type = 'info') {
    const colors = {
      'success': 'bg-green-500',
      'error': 'bg-red-500',
      'info': 'bg-blue-500',
      'warning': 'bg-yellow-500'
    };
    
    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 ${colors[type]} text-white px-4 py-2 rounded-lg shadow-lg z-50 animate-pulse`;
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => notification.remove(), 3000);
  },
  
  escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },
  
  formatDate(dateStr) {
    if (!dateStr) return 'Unknown';
    const date = new Date(dateStr);
    return date.toLocaleDateString();
  },
  
  formatSize(bytes) {
    if (!bytes) return '0B';
    const units = ['B', 'KB', 'MB'];
    let i = 0;
    while (bytes >= 1024 && i < units.length - 1) {
      bytes /= 1024;
      i++;
    }
    return `${bytes.toFixed(i > 0 ? 1 : 0)}${units[i]}`;
  }
};

async function uploadProjectZip(event) {
  const file = event.target.files[0];
  if (!file) return;
  
  const progressContainer = document.createElement('div');
  progressContainer.id = 'upload-progress';
  progressContainer.className = 'fixed top-4 left-1/2 transform -translate-x-1/2 bg-gray-800 border border-green-400/50 rounded-lg p-4 z-50 min-w-80';
  progressContainer.innerHTML = `
    <div class="flex items-center gap-3 mb-2">
      <span class="animate-spin">⏳</span>
      <span class="text-green-400">Uploading ${file.name}...</span>
    </div>
    <div class="w-full bg-gray-700 rounded-full h-2">
      <div id="upload-progress-bar" class="bg-green-400 h-2 rounded-full transition-all" style="width: 0%"></div>
    </div>
    <div id="upload-status" class="text-xs text-gray-400 mt-2">Preparing upload...</div>
  `;
  document.body.appendChild(progressContainer);
  
  const progressBar = document.getElementById('upload-progress-bar');
  const statusText = document.getElementById('upload-status');
  
  try {
    const formData = new FormData();
    formData.append('file', file);
    
    const xhr = new XMLHttpRequest();
    
    xhr.upload.addEventListener('progress', (e) => {
      if (e.lengthComputable) {
        const percent = Math.round((e.loaded / e.total) * 100);
        progressBar.style.width = `${percent}%`;
        statusText.textContent = `${percent}% - ${(e.loaded / 1024 / 1024).toFixed(2)}MB / ${(e.total / 1024 / 1024).toFixed(2)}MB`;
      }
    });
    
    xhr.onload = async function() {
      if (xhr.status === 200) {
        const data = JSON.parse(xhr.responseText);
        progressBar.style.width = '100%';
        statusText.textContent = `Success! Imported ${data.files_imported} files`;
        progressContainer.querySelector('.animate-spin').textContent = '✅';
        
        setTimeout(async () => {
          progressContainer.remove();
          await ProjectsManager.loadProjects();
          ProjectsManager.showNotification(`Imported ${data.files_imported} files`, 'success');
        }, 1500);
      } else {
        const data = JSON.parse(xhr.responseText);
        progressContainer.querySelector('.animate-spin').textContent = '❌';
        statusText.textContent = `Error: ${data.error || 'Upload failed'}`;
        statusText.className = 'text-xs text-red-400 mt-2';
        
        setTimeout(() => progressContainer.remove(), 3000);
      }
    };
    
    xhr.onerror = function() {
      progressContainer.querySelector('.animate-spin').textContent = '❌';
      statusText.textContent = 'Network error occurred';
      statusText.className = 'text-xs text-red-400 mt-2';
      
      setTimeout(() => progressContainer.remove(), 3000);
    };
    
    xhr.open('POST', '/api/projects/upload');
    xhr.withCredentials = true;
    xhr.send(formData);
    
  } catch (error) {
    console.error('Upload failed:', error);
    progressContainer.remove();
    ProjectsManager.showNotification('Upload failed', 'error');
  }
  
  event.target.value = '';
}

function showCreateProjectModal() {
  const modal = document.createElement('div');
  modal.id = 'create-project-modal';
  modal.className = 'fixed inset-0 bg-black/80 flex items-center justify-center z-50';
  modal.innerHTML = `
    <div class="aetherius-card rounded-lg p-6 w-full max-w-md">
      <h2 class="text-xl font-bold text-green-400 mb-4">Create New Project</h2>
      <form id="create-project-form">
        <div class="mb-4">
          <label class="block text-gray-400 text-sm mb-1">Project Name</label>
          <input type="text" id="new-project-name" class="w-full bg-gray-900/50 border border-green-400/30 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-green-400" required placeholder="My Awesome Project" />
        </div>
        <div class="mb-4">
          <label class="block text-gray-400 text-sm mb-1">Description</label>
          <textarea id="new-project-desc" class="w-full bg-gray-900/50 border border-green-400/30 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-green-400" rows="3" placeholder="Brief description of your project"></textarea>
        </div>
        <div class="flex gap-2 justify-end">
          <button type="button" onclick="document.getElementById('create-project-modal').remove()" class="px-4 py-2 bg-gray-600 hover:bg-gray-500 rounded-lg">Cancel</button>
          <button type="submit" class="px-4 py-2 bg-green-500 hover:bg-green-600 rounded-lg">Create</button>
        </div>
      </form>
    </div>
  `;
  document.body.appendChild(modal);
  
  document.getElementById('new-project-name').focus();
  
  document.getElementById('create-project-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const name = document.getElementById('new-project-name').value.trim();
    const description = document.getElementById('new-project-desc').value.trim();
    
    if (!name) return;
    
    try {
      const response = await fetch('/api/projects', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, description }),
        credentials: 'include'
      });
      
      if (!response.ok) throw new Error('Failed to create project');
      
      modal.remove();
      await ProjectsManager.loadProjects();
      ProjectsManager.showNotification('Project created!', 'success');
    } catch (error) {
      console.error('Create failed:', error);
      ProjectsManager.showNotification('Failed to create project', 'error');
    }
  });
  
  modal.addEventListener('click', (e) => {
    if (e.target === modal) modal.remove();
  });
}

function showAddDocModal() {
  const modal = document.createElement('div');
  modal.id = 'add-doc-modal';
  modal.className = 'fixed inset-0 bg-black/80 flex items-center justify-center z-50';
  modal.innerHTML = `
    <div class="aetherius-card rounded-lg p-6 w-full max-w-lg">
      <h2 class="text-xl font-bold text-green-400 mb-4">Add Document</h2>
      <form id="add-doc-form">
        <div class="mb-4">
          <label class="block text-gray-400 text-sm mb-1">Filename</label>
          <input type="text" id="new-doc-name" class="w-full bg-gray-900/50 border border-green-400/30 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-green-400 font-mono" required placeholder="example.md" />
        </div>
        <div class="mb-4">
          <label class="block text-gray-400 text-sm mb-1">Content</label>
          <textarea id="new-doc-content" class="w-full bg-gray-900/50 border border-green-400/30 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-green-400 font-mono" rows="10" placeholder="# Document Title&#10;&#10;Your content here..."></textarea>
        </div>
        <div class="flex gap-2 justify-end">
          <button type="button" onclick="document.getElementById('add-doc-modal').remove()" class="px-4 py-2 bg-gray-600 hover:bg-gray-500 rounded-lg">Cancel</button>
          <button type="submit" class="px-4 py-2 bg-green-500 hover:bg-green-600 rounded-lg">Add</button>
        </div>
      </form>
    </div>
  `;
  document.body.appendChild(modal);
  
  document.getElementById('new-doc-name').focus();
  
  document.getElementById('add-doc-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const filename = document.getElementById('new-doc-name').value.trim();
    const content = document.getElementById('new-doc-content').value;
    
    if (!filename) return;
    
    try {
      const response = await fetch(`/api/projects/${ProjectsManager.currentProject.id}/files`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename, content }),
        credentials: 'include'
      });
      
      if (!response.ok) throw new Error('Failed to add document');
      
      modal.remove();
      await ProjectsManager.openProject(ProjectsManager.currentProject.id);
      ProjectsManager.openFile(filename);
      ProjectsManager.showNotification('Document added!', 'success');
    } catch (error) {
      console.error('Add failed:', error);
      ProjectsManager.showNotification('Failed to add document', 'error');
    }
  });
  
  modal.addEventListener('click', (e) => {
    if (e.target === modal) modal.remove();
  });
}

function closeProjectViewer() {
  ProjectsManager.closeViewer();
}

function searchProjects(query) {
  ProjectsManager.filterProjects(query);
}

async function exportProjectZip() {
  if (!ProjectsManager.currentProject) return;
  
  try {
    const response = await fetch(`/api/projects/${ProjectsManager.currentProject.id}/export/zip`, { credentials: 'include' });
    if (!response.ok) throw new Error('Export failed');
    
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${ProjectsManager.currentProject.name.replace(/\s+/g, '_')}.zip`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    
    ProjectsManager.showNotification('Project exported!', 'success');
  } catch (error) {
    console.error('Export failed:', error);
    ProjectsManager.showNotification('Export failed', 'error');
  }
}

async function exportProjectJson() {
  if (!ProjectsManager.currentProject) return;
  
  try {
    const response = await fetch(`/api/projects/${ProjectsManager.currentProject.id}/export/json`, { credentials: 'include' });
    if (!response.ok) throw new Error('Export failed');
    
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${ProjectsManager.currentProject.name.replace(/\s+/g, '_')}.json`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    
    ProjectsManager.showNotification('Project exported!', 'success');
  } catch (error) {
    console.error('Export failed:', error);
    ProjectsManager.showNotification('Export failed', 'error');
  }
}

let lastGeneratedCode = null;

function showGenerateCodeModal() {
  const panel = document.getElementById('code-gen-panel');
  if (panel) {
    panel.classList.remove('hidden');
    document.getElementById('code-gen-prompt')?.focus();
  }
}

function hideCodeGenPanel() {
  const panel = document.getElementById('code-gen-panel');
  if (panel) {
    panel.classList.add('hidden');
    document.getElementById('code-gen-prompt').value = '';
  }
}

async function generateCodeFromPrompt(event) {
  event.preventDefault();
  
  const prompt = document.getElementById('code-gen-prompt')?.value?.trim();
  if (!prompt) {
    ProjectsManager.showNotification('Please enter a description', 'error');
    return;
  }
  
  const includeTests = document.getElementById('code-gen-tests')?.checked || false;
  const includeDocs = document.getElementById('code-gen-docs')?.checked || false;
  const fullProject = document.getElementById('code-gen-full')?.checked || false;
  
  const submitBtn = event.target.querySelector('button[type="submit"]');
  const originalText = submitBtn?.textContent;
  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.textContent = 'Generating...';
  }
  
  try {
    const response = await fetch('/api/settings/ide/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        prompt,
        include_tests: includeTests,
        include_docs: includeDocs,
        full_project: fullProject
      })
    });
    
    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.error || 'Generation failed');
    }
    
    const data = await response.json();
    lastGeneratedCode = data;
    
    hideCodeGenPanel();
    showCodeGenResult(data);
    ProjectsManager.showNotification('Code generated successfully!', 'success');
  } catch (error) {
    console.error('Code generation failed:', error);
    ProjectsManager.showNotification(error.message || 'Code generation failed', 'error');
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.textContent = originalText;
    }
  }
}

function showCodeGenResult(data) {
  const resultPanel = document.getElementById('code-gen-result');
  const codeDisplay = document.getElementById('generated-code-display');
  
  if (!resultPanel || !codeDisplay) return;
  
  let displayContent = '';
  
  if (data.files && typeof data.files === 'object') {
    for (const [filename, content] of Object.entries(data.files)) {
      displayContent += `// === ${filename} ===\n${content}\n\n`;
    }
  } else if (data.code) {
    displayContent = data.code;
  } else if (data.result) {
    displayContent = typeof data.result === 'string' ? data.result : JSON.stringify(data.result, null, 2);
  }
  
  codeDisplay.textContent = displayContent || 'No code generated';
  resultPanel.classList.remove('hidden');
}

function hideCodeGenResult() {
  const resultPanel = document.getElementById('code-gen-result');
  if (resultPanel) {
    resultPanel.classList.add('hidden');
  }
  lastGeneratedCode = null;
}

async function exportGeneratedCode() {
  if (!lastGeneratedCode) {
    ProjectsManager.showNotification('No code to export', 'error');
    return;
  }
  
  try {
    const response = await fetch('/api/settings/ide/export', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({ result: lastGeneratedCode })
    });
    
    if (!response.ok) throw new Error('Export failed');
    
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'generated_code.zip';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    
    ProjectsManager.showNotification('Code exported as ZIP!', 'success');
  } catch (error) {
    console.error('Export failed:', error);
    ProjectsManager.showNotification('Export failed', 'error');
  }
}

async function saveGeneratedProject() {
  if (!lastGeneratedCode) {
    ProjectsManager.showNotification('No code to save', 'error');
    return;
  }
  
  const name = prompt('Enter project name:');
  if (!name?.trim()) return;
  
  try {
    const files = lastGeneratedCode.files || { 'main.py': lastGeneratedCode.code || '' };
    
    const response = await fetch('/api/projects', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        name: name.trim(),
        description: `Generated from: ${lastGeneratedCode.prompt || 'AI prompt'}`,
        files
      })
    });
    
    if (!response.ok) throw new Error('Save failed');
    
    hideCodeGenResult();
    await ProjectsManager.loadProjects();
    ProjectsManager.showNotification('Project saved!', 'success');
  } catch (error) {
    console.error('Save failed:', error);
    ProjectsManager.showNotification('Save failed', 'error');
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => ProjectsManager.init());
} else {
  ProjectsManager.init();
}

window.ProjectsManager = ProjectsManager;
window.showGenerateCodeModal = showGenerateCodeModal;
window.hideCodeGenPanel = hideCodeGenPanel;
window.generateCodeFromPrompt = generateCodeFromPrompt;
window.hideCodeGenResult = hideCodeGenResult;
window.exportGeneratedCode = exportGeneratedCode;
window.saveGeneratedProject = saveGeneratedProject;
