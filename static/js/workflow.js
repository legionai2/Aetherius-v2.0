let escalationCheckInterval = null;

async function loadWorkflowConfig() {
    try {
        const response = await fetch('/api/settings/workflow/config');
        const data = await response.json();
        
        if (data.success && data.config) {
            document.getElementById('workflow-enable-chaining').checked = data.config.enable_chaining !== false;
            document.getElementById('workflow-max-chain').value = data.config.max_chain_length || 10;
            document.getElementById('workflow-escalation-timeout').value = data.config.escalation_timeout || 300;
            document.getElementById('workflow-max-retries').value = data.config.max_retries_per_node || 3;
            document.getElementById('workflow-backoff-factor').value = data.config.retry_backoff_factor || 2.0;
        }
    } catch (error) {
        console.error('Failed to load workflow config:', error);
    }
}

async function saveWorkflowConfig() {
    const config = {
        enable_chaining: document.getElementById('workflow-enable-chaining').checked,
        max_chain_length: parseInt(document.getElementById('workflow-max-chain').value),
        escalation_timeout: parseInt(document.getElementById('workflow-escalation-timeout').value),
        max_retries_per_node: parseInt(document.getElementById('workflow-max-retries').value),
        retry_backoff_factor: parseFloat(document.getElementById('workflow-backoff-factor').value)
    };
    
    try {
        const response = await fetch('/api/settings/workflow/config', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(config)
        });
        
        const data = await response.json();
        if (data.success) {
            if (typeof showToast === 'function') {
                showToast('Workflow settings saved', 'success');
            } else {
                alert('Workflow settings saved!');
            }
        }
    } catch (error) {
        console.error('Failed to save workflow config:', error);
        if (typeof showToast === 'function') {
            showToast('Failed to save settings', 'error');
        }
    }
}

async function testWorkflow() {
    const chain = document.getElementById('workflow-test-chain').value;
    const input = document.getElementById('workflow-test-input').value;
    const resultDiv = document.getElementById('workflow-test-result');
    
    if (!input) {
        resultDiv.textContent = 'Please enter test input';
        resultDiv.className = 'mt-2 text-sm text-yellow-400';
        resultDiv.classList.remove('hidden');
        return;
    }
    
    resultDiv.textContent = 'Running workflow...';
    resultDiv.className = 'mt-2 text-sm text-purple-400';
    resultDiv.classList.remove('hidden');
    
    try {
        const response = await fetch('/api/settings/workflow/run', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ chain, input })
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultDiv.textContent = `Success! Output: ${JSON.stringify(data.result.output || data.result).substring(0, 200)}...`;
            resultDiv.className = 'mt-2 text-sm text-green-400';
        } else if (data.result && data.result.escalation_pending) {
            resultDiv.textContent = `Escalation pending: ${data.result.error}`;
            resultDiv.className = 'mt-2 text-sm text-yellow-400';
            checkEscalations();
        } else {
            resultDiv.textContent = `Failed: ${data.error || data.result?.error || 'Unknown error'}`;
            resultDiv.className = 'mt-2 text-sm text-red-400';
        }
    } catch (error) {
        resultDiv.textContent = `Error: ${error.message}`;
        resultDiv.className = 'mt-2 text-sm text-red-400';
    }
}

async function checkEscalations() {
    try {
        const response = await fetch('/api/settings/workflow/escalations');
        const data = await response.json();
        
        const listDiv = document.getElementById('escalations-list');
        
        if (data.escalations && data.escalations.length > 0) {
            listDiv.innerHTML = data.escalations.map(e => `
                <div class="bg-yellow-900/30 border border-yellow-400/30 rounded-lg p-3 mb-2">
                    <div class="flex justify-between items-start">
                        <div>
                            <strong class="text-yellow-300">${e.chain} → ${e.node}</strong>
                            <p class="text-gray-400 text-xs mt-1">${e.error}</p>
                        </div>
                        <div class="flex gap-2">
                            <button onclick="approveEscalation('${e.id}')" class="bg-green-500 hover:bg-green-600 px-2 py-1 rounded text-xs">Approve</button>
                            <button onclick="denyEscalation('${e.id}')" class="bg-red-500 hover:bg-red-600 px-2 py-1 rounded text-xs">Deny</button>
                        </div>
                    </div>
                </div>
            `).join('');
            
            if (!escalationCheckInterval) {
                escalationCheckInterval = setInterval(checkEscalations, 5000);
            }
        } else {
            listDiv.textContent = 'No pending escalations';
            if (escalationCheckInterval) {
                clearInterval(escalationCheckInterval);
                escalationCheckInterval = null;
            }
        }
    } catch (error) {
        console.error('Failed to check escalations:', error);
    }
}

async function approveEscalation(id) {
    try {
        const response = await fetch(`/api/settings/workflow/escalations/${id}/approve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        
        const data = await response.json();
        if (data.success) {
            if (typeof showToast === 'function') {
                showToast('Escalation approved', 'success');
            }
            checkEscalations();
        }
    } catch (error) {
        console.error('Failed to approve escalation:', error);
    }
}

async function denyEscalation(id) {
    const reason = prompt('Reason for denial (optional):') || 'User denied';
    
    try {
        const response = await fetch(`/api/settings/workflow/escalations/${id}/deny`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ reason })
        });
        
        const data = await response.json();
        if (data.success) {
            if (typeof showToast === 'function') {
                showToast('Escalation denied', 'info');
            }
            checkEscalations();
        }
    } catch (error) {
        console.error('Failed to deny escalation:', error);
    }
}

function showEscalationModal(escalation) {
    const existingModal = document.getElementById('escalation-modal');
    if (existingModal) existingModal.remove();
    
    const modal = document.createElement('div');
    modal.id = 'escalation-modal';
    modal.className = 'fixed inset-0 bg-black/80 flex items-center justify-center z-50';
    modal.innerHTML = `
        <div class="bg-gray-900 border border-yellow-400/50 rounded-lg p-6 max-w-lg w-full mx-4 shadow-2xl">
            <h3 class="text-xl font-bold text-yellow-400 mb-4">⚠️ Approval Required</h3>
            <p class="text-gray-300 mb-2"><strong>Workflow:</strong> ${escalation.chain}</p>
            <p class="text-gray-300 mb-2"><strong>Node:</strong> ${escalation.node}</p>
            <p class="text-gray-300 mb-4"><strong>Issue:</strong> ${escalation.error}</p>
            
            ${escalation.history && escalation.history.length > 0 ? `
                <div class="bg-gray-800/50 rounded p-3 mb-4">
                    <h4 class="text-sm font-semibold text-gray-400 mb-2">Workflow History:</h4>
                    <ul class="text-xs text-gray-500">
                        ${escalation.history.map(h => `<li>${h.node}: ${h.result?.success ? '✅' : '❌'}</li>`).join('')}
                    </ul>
                </div>
            ` : ''}
            
            <div class="flex gap-3">
                <button onclick="approveEscalation('${escalation.id}'); closeEscalationModal();" 
                        class="flex-1 bg-green-500 hover:bg-green-600 px-4 py-2 rounded-lg font-medium">
                    ✅ Approve
                </button>
                <button onclick="denyEscalation('${escalation.id}'); closeEscalationModal();" 
                        class="flex-1 bg-red-500 hover:bg-red-600 px-4 py-2 rounded-lg font-medium">
                    ❌ Deny
                </button>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
}

function closeEscalationModal() {
    const modal = document.getElementById('escalation-modal');
    if (modal) modal.remove();
}

document.addEventListener('DOMContentLoaded', function() {
    loadWorkflowConfig();
    checkEscalations();
});
