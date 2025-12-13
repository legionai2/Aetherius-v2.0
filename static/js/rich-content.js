/**
 * Rich Content Renderer
 * Handles markdown, code highlighting, and rich media in messages
 */

class RichContentRenderer {
  constructor() {
    this.codeBlockCount = 0;
    this.init();
  }
  
  init() {
    this.observeMessages();
  }
  
  observeMessages() {
    const container = document.getElementById('chat-messages') || 
                      document.querySelector('.messages-container');
    
    if (!container) return;
    
    const observer = new MutationObserver((mutations) => {
      mutations.forEach((mutation) => {
        mutation.addedNodes.forEach((node) => {
          if (node.nodeType === 1) {
            const content = node.querySelector('.message-content');
            if (content) {
              this.enhanceContent(content);
            }
          }
        });
      });
    });
    
    observer.observe(container, { childList: true, subtree: true });
    
    container.querySelectorAll('.message-content').forEach(content => {
      this.enhanceContent(content);
    });
  }
  
  enhanceContent(contentEl) {
    if (contentEl.dataset.enhanced) return;
    contentEl.dataset.enhanced = 'true';
    
    this.enhanceCodeBlocks(contentEl);
    this.enhanceLinks(contentEl);
    this.enhanceTables(contentEl);
    this.enhanceBlockquotes(contentEl);
    this.enhanceLists(contentEl);
  }
  
  enhanceCodeBlocks(contentEl) {
    const codeBlocks = contentEl.querySelectorAll('pre code, pre');
    
    codeBlocks.forEach((block) => {
      if (block.dataset.codeEnhanced) return;
      block.dataset.codeEnhanced = 'true';
      
      const wrapper = block.closest('pre') || block;
      const codeEl = wrapper.querySelector('code') || wrapper;
      
      const language = this.detectLanguage(codeEl);
      
      if (!wrapper.querySelector('.code-header')) {
        const header = document.createElement('div');
        header.className = 'code-header';
        header.innerHTML = `
          <span class="code-language">${language}</span>
          <button class="copy-code-btn" title="Copy code">
            <span class="icon">📋</span>
            <span class="label">Copy</span>
          </button>
        `;
        wrapper.insertBefore(header, wrapper.firstChild);
        
        header.querySelector('.copy-code-btn').addEventListener('click', () => {
          this.copyCode(codeEl, header.querySelector('.copy-code-btn'));
        });
      }
      
      this.addLineNumbers(codeEl);
    });
  }
  
  detectLanguage(codeEl) {
    const classNames = codeEl.className.split(' ');
    for (const className of classNames) {
      if (className.startsWith('language-')) {
        return className.replace('language-', '').toUpperCase();
      }
      if (className.startsWith('lang-')) {
        return className.replace('lang-', '').toUpperCase();
      }
    }
    
    const content = codeEl.textContent;
    
    if (content.includes('def ') || content.includes('import ') && content.includes(':')) {
      return 'PYTHON';
    }
    if (content.includes('function ') || content.includes('const ') || content.includes('let ')) {
      return 'JAVASCRIPT';
    }
    if (content.includes('<!DOCTYPE') || content.includes('<html')) {
      return 'HTML';
    }
    if (content.match(/^[.#][\w-]+\s*\{/m)) {
      return 'CSS';
    }
    if (content.includes('SELECT ') || content.includes('INSERT ')) {
      return 'SQL';
    }
    if (content.includes('#!/bin/bash') || content.includes('echo ')) {
      return 'BASH';
    }
    
    return 'CODE';
  }
  
  addLineNumbers(codeEl) {
    if (codeEl.dataset.lineNumbers) return;
    codeEl.dataset.lineNumbers = 'true';
    
    const lines = codeEl.textContent.split('\n');
    if (lines.length <= 3) return;
    
    const numbered = lines.map((line, index) => {
      const lineNum = String(index + 1).padStart(3, ' ');
      return `<span class="line"><span class="line-number">${lineNum}</span>${this.escapeHtml(line)}</span>`;
    }).join('\n');
    
    codeEl.innerHTML = numbered;
    codeEl.classList.add('with-line-numbers');
  }
  
  escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }
  
  copyCode(codeEl, btn) {
    let text = codeEl.textContent;
    
    text = text.replace(/^\s*\d+\s*/gm, '').trim();
    
    navigator.clipboard.writeText(text).then(() => {
      const originalHtml = btn.innerHTML;
      btn.innerHTML = '<span class="icon">✓</span><span class="label">Copied!</span>';
      btn.classList.add('success');
      
      setTimeout(() => {
        btn.innerHTML = originalHtml;
        btn.classList.remove('success');
      }, 2000);
    });
  }
  
  enhanceLinks(contentEl) {
    const links = contentEl.querySelectorAll('a');
    
    links.forEach(link => {
      if (link.dataset.enhanced) return;
      link.dataset.enhanced = 'true';
      
      if (!link.getAttribute('target')) {
        link.setAttribute('target', '_blank');
        link.setAttribute('rel', 'noopener noreferrer');
      }
      
      const href = link.getAttribute('href');
      if (href && (href.includes('github.com') || href.includes('stackoverflow.com'))) {
        link.classList.add('external-link');
      }
    });
  }
  
  enhanceTables(contentEl) {
    const tables = contentEl.querySelectorAll('table');
    
    tables.forEach(table => {
      if (table.dataset.enhanced) return;
      table.dataset.enhanced = 'true';
      
      const wrapper = document.createElement('div');
      wrapper.className = 'table-wrapper';
      wrapper.style.overflowX = 'auto';
      table.parentNode.insertBefore(wrapper, table);
      wrapper.appendChild(table);
      
      table.classList.add('terminal-table');
    });
  }
  
  enhanceBlockquotes(contentEl) {
    const blockquotes = contentEl.querySelectorAll('blockquote');
    
    blockquotes.forEach(bq => {
      if (bq.dataset.enhanced) return;
      bq.dataset.enhanced = 'true';
      
      bq.classList.add('terminal-quote');
    });
  }
  
  enhanceLists(contentEl) {
    const lists = contentEl.querySelectorAll('ul, ol');
    
    lists.forEach(list => {
      if (list.dataset.enhanced) return;
      list.dataset.enhanced = 'true';
      
      list.classList.add('terminal-list');
    });
  }
  
  renderMarkdown(text) {
    let html = text;
    
    html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
    html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');
    html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>');
    
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
    
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
    
    html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    
    html = html.replace(/^> (.+)$/gm, '<blockquote>$1</blockquote>');
    
    html = html.replace(/^---$/gm, '<hr>');
    
    html = html.replace(/\n\n/g, '</p><p>');
    html = `<p>${html}</p>`;
    
    return html;
  }
}

const styleSheet = document.createElement('style');
styleSheet.textContent = `
  .code-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-sm) var(--space-md);
    background: var(--bg-tertiary);
    border-bottom: 1px solid var(--border-default);
    font-size: var(--font-size-xs);
  }
  
  .code-language {
    color: var(--accent-primary);
    font-weight: 600;
    letter-spacing: 0.05em;
  }
  
  .copy-code-btn {
    display: flex;
    align-items: center;
    gap: var(--space-xs);
    padding: var(--space-xs) var(--space-sm);
    background: transparent;
    border: 1px solid var(--border-default);
    color: var(--text-secondary);
    font-size: var(--font-size-xs);
    cursor: pointer;
    transition: all var(--transition-fast);
    border-radius: 2px;
  }
  
  .copy-code-btn:hover {
    background: var(--bg-hover);
    border-color: var(--accent-primary);
    color: var(--accent-primary);
  }
  
  .copy-code-btn.success {
    border-color: #4caf50;
    color: #4caf50;
  }
  
  .with-line-numbers .line {
    display: block;
  }
  
  .with-line-numbers .line-number {
    display: inline-block;
    width: 3em;
    color: var(--text-muted);
    text-align: right;
    padding-right: 1em;
    margin-right: 1em;
    border-right: 1px solid var(--border-default);
    user-select: none;
  }
  
  .terminal-table {
    border-collapse: collapse;
    width: 100%;
  }
  
  .terminal-table th,
  .terminal-table td {
    padding: var(--space-sm) var(--space-md);
    border: 1px solid var(--border-default);
    text-align: left;
  }
  
  .terminal-table th {
    background: var(--bg-tertiary);
    color: var(--accent-primary);
    font-weight: 600;
  }
  
  .terminal-table tr:hover {
    background: var(--bg-hover);
  }
  
  .terminal-quote {
    border-left: 3px solid var(--accent-primary);
    padding-left: var(--space-md);
    margin: var(--space-md) 0;
    color: var(--text-secondary);
    font-style: italic;
  }
  
  .terminal-list {
    padding-left: var(--space-lg);
  }
  
  .terminal-list li {
    margin-bottom: var(--space-xs);
  }
  
  .terminal-list li::marker {
    color: var(--accent-primary);
  }
  
  .external-link::after {
    content: ' ↗';
    font-size: 0.8em;
    opacity: 0.7;
  }
`;
document.head.appendChild(styleSheet);

document.addEventListener('DOMContentLoaded', () => {
  window.richContentRenderer = new RichContentRenderer();
});
