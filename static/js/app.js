// Main JavaScript functionality for AEO Optimizer
// This file handles general UI interactions and application-wide functionality

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initializeTooltips();
    initializePopovers();
    initializeFormValidation();
    initializeRealTimeUpdates();
    initializeNotifications();
    initializeCopyToClipboard();
    initializeProgressBars();
    
    console.log('AEO Optimizer app initialized');
});

// Initialize Bootstrap tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Initialize Bootstrap popovers
function initializePopovers() {
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// Form validation and enhancement
function initializeFormValidation() {
    // Add form validation classes
    const forms = document.querySelectorAll('.needs-validation');
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });

    // Enhanced form interactions
    enhanceFormFields();
    enhanceCheckboxes();
    enhanceTextareas();
}

// Enhance form field interactions
function enhanceFormFields() {
    // Add floating label animation
    const formControls = document.querySelectorAll('.form-control');
    formControls.forEach(function(control) {
        control.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });
        
        control.addEventListener('blur', function() {
            if (!this.value) {
                this.parentElement.classList.remove('focused');
            }
        });
        
        // Initialize focused state for pre-filled fields
        if (control.value) {
            control.parentElement.classList.add('focused');
        }
    });

    // Add character count for textareas
    const textareas = document.querySelectorAll('textarea[maxlength]');
    textareas.forEach(function(textarea) {
        addCharacterCounter(textarea);
    });
}

// Add character counter to textarea
function addCharacterCounter(textarea) {
    const maxLength = textarea.getAttribute('maxlength');
    const counter = document.createElement('div');
    counter.className = 'form-text text-end';
    counter.innerHTML = `<span class="char-count">0</span>/${maxLength}`;
    
    textarea.parentElement.appendChild(counter);
    
    textarea.addEventListener('input', function() {
        const count = this.value.length;
        const counterSpan = counter.querySelector('.char-count');
        counterSpan.textContent = count;
        
        if (count > maxLength * 0.8) {
            counterSpan.classList.add('text-warning');
        } else {
            counterSpan.classList.remove('text-warning');
        }
        
        if (count >= maxLength) {
            counterSpan.classList.add('text-danger');
            counterSpan.classList.remove('text-warning');
        } else {
            counterSpan.classList.remove('text-danger');
        }
    });
}

// Enhance checkbox interactions
function enhanceCheckboxes() {
    // Add select all functionality where applicable
    const selectAllCheckboxes = document.querySelectorAll('[data-select-all]');
    selectAllCheckboxes.forEach(function(selectAll) {
        const target = selectAll.getAttribute('data-select-all');
        const targetCheckboxes = document.querySelectorAll(target);
        
        selectAll.addEventListener('change', function() {
            targetCheckboxes.forEach(function(checkbox) {
                checkbox.checked = selectAll.checked;
                triggerChange(checkbox);
            });
        });
        
        targetCheckboxes.forEach(function(checkbox) {
            checkbox.addEventListener('change', function() {
                updateSelectAllState(selectAll, targetCheckboxes);
            });
        });
    });
}

// Update select all checkbox state
function updateSelectAllState(selectAll, checkboxes) {
    const checkedCount = Array.from(checkboxes).filter(cb => cb.checked).length;
    const totalCount = checkboxes.length;
    
    selectAll.checked = checkedCount === totalCount;
    selectAll.indeterminate = checkedCount > 0 && checkedCount < totalCount;
}

// Enhance textarea functionality
function enhanceTextareas() {
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(function(textarea) {
        // Auto-resize functionality
        autoResizeTextarea(textarea);
        
        // Add line numbers for code-like content
        if (textarea.classList.contains('code-input')) {
            addLineNumbers(textarea);
        }
    });
}

// Auto-resize textarea
function autoResizeTextarea(textarea) {
    textarea.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = this.scrollHeight + 'px';
    });
    
    // Initial resize
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
}

// Real-time updates for processing queries
function initializeRealTimeUpdates() {
    // Check for processing queries and set up auto-refresh
    const processingElements = document.querySelectorAll('[data-status="processing"], [data-status="pending"]');
    if (processingElements.length > 0) {
        setupAutoRefresh();
    }
    
    // Update timestamps
    updateTimestamps();
    setInterval(updateTimestamps, 60000); // Update every minute
}

// Setup auto-refresh for processing queries
function setupAutoRefresh() {
    const refreshInterval = 10000; // 10 seconds
    const maxRefreshCount = 30; // Stop after 5 minutes
    let refreshCount = 0;
    
    const refreshTimer = setInterval(function() {
        refreshCount++;
        
        // Add visual indicator of refresh
        showRefreshIndicator();
        
        // Refresh the page
        setTimeout(function() {
            location.reload();
        }, 1000);
        
        // Stop refreshing after max count
        if (refreshCount >= maxRefreshCount) {
            clearInterval(refreshTimer);
            showNotification('Auto-refresh stopped. Please manually refresh to check status.', 'warning');
        }
    }, refreshInterval);
    
    // Show initial notification
    showNotification('Auto-refreshing page to check query status...', 'info', 3000);
}

// Show refresh indicator
function showRefreshIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'position-fixed top-0 end-0 p-3';
    indicator.style.zIndex = '9999';
    indicator.innerHTML = `
        <div class="alert alert-info alert-dismissible fade show" role="alert">
            <i class="fas fa-sync-alt fa-spin me-2"></i>
            Refreshing...
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    document.body.appendChild(indicator);
    
    // Auto-remove after 3 seconds
    setTimeout(function() {
        if (indicator.parentElement) {
            indicator.remove();
        }
    }, 3000);
}

// Update relative timestamps
function updateTimestamps() {
    const timestamps = document.querySelectorAll('[data-timestamp]');
    timestamps.forEach(function(element) {
        const timestamp = element.getAttribute('data-timestamp');
        const relativeTime = getRelativeTime(new Date(timestamp));
        element.textContent = relativeTime;
    });
}

// Get relative time string
function getRelativeTime(date) {
    const now = new Date();
    const diffMs = now - date;
    const diffSecs = Math.floor(diffMs / 1000);
    const diffMins = Math.floor(diffSecs / 60);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);
    
    if (diffSecs < 60) return 'Just now';
    if (diffMins < 60) return `${diffMins} minute${diffMins !== 1 ? 's' : ''} ago`;
    if (diffHours < 24) return `${diffHours} hour${diffHours !== 1 ? 's' : ''} ago`;
    if (diffDays < 7) return `${diffDays} day${diffDays !== 1 ? 's' : ''} ago`;
    
    return date.toLocaleDateString();
}

// Notification system
function initializeNotifications() {
    // Create notification container if it doesn't exist
    if (!document.getElementById('notification-container')) {
        const container = document.createElement('div');
        container.id = 'notification-container';
        container.className = 'position-fixed top-0 end-0 p-3';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
    }
}

// Show notification
function showNotification(message, type = 'info', duration = 5000) {
    const container = document.getElementById('notification-container');
    if (!container) return;
    
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show notification-item`;
    notification.style.minWidth = '300px';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    container.appendChild(notification);
    
    // Auto-remove after duration
    if (duration > 0) {
        setTimeout(function() {
            if (notification.parentElement) {
                const alert = new bootstrap.Alert(notification);
                alert.close();
            }
        }, duration);
    }
}

// Copy to clipboard functionality
function initializeCopyToClipboard() {
    const copyButtons = document.querySelectorAll('[data-copy]');
    copyButtons.forEach(function(button) {
        button.addEventListener('click', function() {
            const target = this.getAttribute('data-copy');
            const element = document.querySelector(target);
            
            if (element) {
                const text = element.textContent || element.value;
                copyToClipboard(text);
                
                // Visual feedback
                const originalText = this.innerHTML;
                this.innerHTML = '<i class="fas fa-check me-2"></i>Copied!';
                this.classList.add('btn-success');
                
                setTimeout(() => {
                    this.innerHTML = originalText;
                    this.classList.remove('btn-success');
                }, 2000);
            }
        });
    });
}

// Copy text to clipboard
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function() {
            showNotification('Copied to clipboard!', 'success', 2000);
        }).catch(function() {
            fallbackCopyToClipboard(text);
        });
    } else {
        fallbackCopyToClipboard(text);
    }
}

// Fallback copy method
function fallbackCopyToClipboard(text) {
    const textArea = document.createElement('textarea');
    textArea.value = text;
    document.body.appendChild(textArea);
    textArea.select();
    
    try {
        document.execCommand('copy');
        showNotification('Copied to clipboard!', 'success', 2000);
    } catch (err) {
        showNotification('Failed to copy to clipboard', 'danger', 3000);
    }
    
    document.body.removeChild(textArea);
}

// Progress bar animations
function initializeProgressBars() {
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(function(bar) {
        animateProgressBar(bar);
    });
}

// Animate progress bar
function animateProgressBar(bar) {
    const targetWidth = bar.style.width;
    bar.style.width = '0%';
    
    setTimeout(function() {
        bar.style.transition = 'width 1s ease-in-out';
        bar.style.width = targetWidth;
    }, 100);
}

// Utility functions
function triggerChange(element) {
    const event = new Event('change', { bubbles: true });
    element.dispatchEvent(event);
}

// Local storage helpers
function setLocalStorage(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
    } catch (e) {
        console.warn('Local storage not available:', e);
    }
}

function getLocalStorage(key, defaultValue = null) {
    try {
        const item = localStorage.getItem(key);
        return item ? JSON.parse(item) : defaultValue;
    } catch (e) {
        console.warn('Local storage not available:', e);
        return defaultValue;
    }
}

// Form data persistence
function saveFormData(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    const formData = new FormData(form);
    const data = {};
    
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    setLocalStorage(`form_${formId}`, data);
}

function restoreFormData(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    const data = getLocalStorage(`form_${formId}`);
    if (!data) return;
    
    for (let [key, value] of Object.entries(data)) {
        const field = form.querySelector(`[name="${key}"]`);
        if (field) {
            if (field.type === 'checkbox' || field.type === 'radio') {
                field.checked = value === field.value;
            } else {
                field.value = value;
            }
        }
    }
}

// Keyboard shortcuts
function initializeKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + / for help
        if ((e.ctrlKey || e.metaKey) && e.key === '/') {
            e.preventDefault();
            showKeyboardShortcuts();
        }
        
        // Escape to close modals
        if (e.key === 'Escape') {
            const modals = document.querySelectorAll('.modal.show');
            modals.forEach(modal => {
                const modalInstance = bootstrap.Modal.getInstance(modal);
                if (modalInstance) modalInstance.hide();
            });
        }
    });
}

// Show keyboard shortcuts help
function showKeyboardShortcuts() {
    const shortcuts = [
        { key: 'Ctrl + /', description: 'Show keyboard shortcuts' },
        { key: 'Escape', description: 'Close modals and dropdowns' },
        { key: 'Tab', description: 'Navigate form fields' }
    ];
    
    let content = '<div class="table-responsive"><table class="table table-sm">';
    content += '<thead><tr><th>Shortcut</th><th>Action</th></tr></thead><tbody>';
    
    shortcuts.forEach(shortcut => {
        content += `<tr><td><kbd>${shortcut.key}</kbd></td><td>${shortcut.description}</td></tr>`;
    });
    
    content += '</tbody></table></div>';
    
    showModal('Keyboard Shortcuts', content);
}

// Generic modal function
function showModal(title, body, footer = '') {
    const modalId = 'dynamic-modal';
    let modal = document.getElementById(modalId);
    
    if (!modal) {
        modal = document.createElement('div');
        modal.id = modalId;
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title"></h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body"></div>
                    <div class="modal-footer"></div>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
    }
    
    modal.querySelector('.modal-title').textContent = title;
    modal.querySelector('.modal-body').innerHTML = body;
    modal.querySelector('.modal-footer').innerHTML = footer;
    
    const modalInstance = new bootstrap.Modal(modal);
    modalInstance.show();
}

// Export functions for global use
window.showNotification = showNotification;
window.copyToClipboard = copyToClipboard;
window.showModal = showModal;
window.saveFormData = saveFormData;
window.restoreFormData = restoreFormData;

// Initialize keyboard shortcuts
initializeKeyboardShortcuts();

// Handle page visibility changes
document.addEventListener('visibilitychange', function() {
    if (!document.hidden) {
        // Page became visible, update timestamps
        updateTimestamps();
    }
});

// Handle connection status
window.addEventListener('online', function() {
    showNotification('Connection restored', 'success', 3000);
});

window.addEventListener('offline', function() {
    showNotification('Connection lost', 'warning', 5000);
});

console.log('AEO Optimizer JavaScript loaded successfully');
