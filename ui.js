// ui.js - Utility functions, notifications, loaders
// Path: js/ui.js

// Global variables
window.currentUser = null;
window.authToken = null;
function showLoading(buttonId) {
    const button = document.getElementById(buttonId);
    if (button) {
        button.disabled = true;
        button.innerHTML = '<div class="loading-spinner"></div>Loading...';
    }
}

function hideLoading(buttonId, text) {
    const button = document.getElementById(buttonId);
    if (button) {
        button.disabled = false;
        button.innerHTML = text;
    }
}

function showError(errorId, message) {
    const errorDiv = document.getElementById(errorId);
    if (errorDiv) {
        errorDiv.textContent = message;
        errorDiv.style.display = 'block';
    }
}

function clearError(errorId) {
    const errorDiv = document.getElementById(errorId);
    if (errorDiv) {
        errorDiv.style.display = 'none';
        errorDiv.textContent = '';
    }
}

function showSuccess(successId, message) {
    const successDiv = document.getElementById(successId);
    if (successDiv) {
        successDiv.textContent = message;
        successDiv.style.display = 'block';
    }
}

function showNotification(message, isError = false) {
    const notification = document.createElement('div');
    notification.className = `notification${isError ? ' error' : ''}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// ===============================
// MODAL FUNCTIONS
// ===============================

function showLoginModal() {
    document.getElementById('login-modal').style.display = 'flex';
    clearError('login-error');
}

function showRegisterModal() {
    document.getElementById('register-modal').style.display = 'flex';
    clearError('register-error');
    
    const passwordInput = document.getElementById('register-password');
    if (passwordInput) {
        passwordInput.addEventListener('input', updatePasswordStrength);
    }
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
    const errorId = modalId.replace('-modal', '-error');
    clearError(errorId);
    
    if (modalId === 'register-modal') {
        document.getElementById('password-strength').style.display = 'none';
    }
}

function switchModal(fromModal, toModal) {
    closeModal(fromModal);
    document.getElementById(toModal).style.display = 'flex';
}


function showHero() {
    document.getElementById('hero-section').style.display = 'flex';
    document.getElementById('dashboard-container').style.display = 'none';
}

function showDashboard() {
    document.getElementById('hero-section').style.display = 'none';
    document.getElementById('dashboard-container').style.display = 'grid';
    
    if (window.currentUser) {
        updateUserInterface();
    }
    
    if (window.loadDashboardData) {
        window.loadDashboardData();
    }
}

function showSection(sectionName) {
    // Hide all sections
    document.querySelectorAll('[id$="-section"]').forEach(section => {
        section.classList.add('hidden');
    });
    
    // Show selected section
    document.getElementById(sectionName + '-section').classList.remove('hidden');
    
    // Update sidebar active state
    document.querySelectorAll('.sidebar-menu a').forEach(link => {
        link.classList.remove('active');
    });
    
    const activeLink = document.querySelector(`[onclick="showSection('${sectionName}')"]`);
    if (activeLink) {
        activeLink.classList.add('active');
    }

    // Load data when section is shown
    switch (sectionName) {
        case 'jobs':
            if (window.loadJobs) window.loadJobs();
            break;
        case 'alumni':
            if (window.loadAlumni) window.loadAlumni();
            break;
        case 'business':
            if (window.loadBusinesses) window.loadBusinesses();
            break;
        case 'events':
            if (window.loadEvents) window.loadEvents();
            break;
    }
}

function updateUserInterface() {
    if (!window.currentUser) return;

    const userName = window.currentUser.full_name || window.currentUser.username || 'User';
    const userPosition = window.currentUser.position || 'Professional';
    const userCompany = window.currentUser.company || 'Company';

    document.getElementById('dashboard-welcome').textContent = `Welcome back, ${userName}!`;
    
    const avatar = userName.slice(0, 2).toUpperCase();
    document.getElementById('user-avatar').textContent = avatar;
    document.getElementById('user-name').textContent = userName;
    document.getElementById('user-position').textContent = `${userPosition} at ${userCompany}`;
    
    // Update profile fields
    const profileAvatar = document.getElementById('profile-avatar');
    if (profileAvatar) profileAvatar.textContent = avatar;
    
    const profileFields = [
        { id: 'profile-name', value: window.currentUser.full_name || '' },
        { id: 'profile-email', value: window.currentUser.email || '' },
        { id: 'profile-position', value: window.currentUser.position || '' },
        { id: 'profile-company', value: window.currentUser.company || '' },
        { id: 'profile-batch', value: window.currentUser.batch_year || '' },
        { id: 'profile-location', value: window.currentUser.location || '' },
        { id: 'profile-bio', value: window.currentUser.bio || '' }
    ];
    
    profileFields.forEach(({ id, value }) => {
        const element = document.getElementById(id);
        if (element) element.value = value;
    });
}

// ===============================
// UTILITY FUNCTIONS
// ===============================

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export debounced functions
window.debouncedJobSearch = debounce(() => {
    if (window.searchJobs) window.searchJobs();
}, 300);

window.debouncedAlumniSearch = debounce(() => {
    if (window.searchAlumni) window.searchAlumni();
}, 300);

window.debouncedBusinessSearch = debounce(() => {
    if (window.searchBusinesses) window.searchBusinesses();
}, 300);

// Make functions globally available
window.showLoading = showLoading;
window.hideLoading = hideLoading;
window.showError = showError;
window.clearError = clearError;
window.showSuccess = showSuccess;
window.showNotification = showNotification;
window.showLoginModal = showLoginModal;
window.showRegisterModal = showRegisterModal;
window.closeModal = closeModal;
window.switchModal = switchModal;
window.showHero = showHero;
window.showDashboard = showDashboard;
window.showSection = showSection;
window.updateUserInterface = updateUserInterface;
window.debounce = debounce;