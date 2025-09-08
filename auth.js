// auth.js - Login/Register/Password Validation
// Path: js/auth.js

// ===============================
// PASSWORD VALIDATION
// ===============================

function validatePasswordStrength(password) {
    const requirements = {
        length: password.length >= 8,
        upper: /[A-Z]/.test(password),
        lower: /[a-z]/.test(password),
        number: /\d/.test(password),
        special: /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password)
    };

    const metCount = Object.values(requirements).filter(Boolean).length;
    let strength = 'weak';
    if (metCount >= 5) strength = 'strong';
    else if (metCount >= 4) strength = 'good';
    else if (metCount >= 3) strength = 'fair';

    return { requirements, strength, metCount };
}

function updatePasswordStrength() {
    const password = document.getElementById('register-password').value;
    const strengthDiv = document.getElementById('password-strength');
    const strengthFill = document.getElementById('strength-fill');
    const strengthText = document.getElementById('strength-text');

    if (!password) {
        strengthDiv.style.display = 'none';
        return;
    }

    strengthDiv.style.display = 'block';
    const validation = validatePasswordStrength(password);

    strengthFill.className = `strength-fill strength-${validation.strength}`;
    strengthText.textContent = `Password Strength: ${validation.strength.charAt(0).toUpperCase() + validation.strength.slice(1)}`;

    // Update requirement indicators
    document.getElementById('req-length').className = `requirement ${validation.requirements.length ? 'met' : 'unmet'}`;
    document.getElementById('req-upper').className = `requirement ${validation.requirements.upper ? 'met' : 'unmet'}`;
    document.getElementById('req-lower').className = `requirement ${validation.requirements.lower ? 'met' : 'unmet'}`;
    document.getElementById('req-number').className = `requirement ${validation.requirements.number ? 'met' : 'unmet'}`;
    document.getElementById('req-special').className = `requirement ${validation.requirements.special ? 'met' : 'unmet'}`;
}

// ===============================
// AUTHENTICATION FUNCTIONS
// ===============================

async function handleLogin() {
    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value;

    if (!username || !password) {
        showError('login-error', 'Please fill in all fields.');
        return;
    }

    showLoading('login-btn');
    clearError('login-error');

    try {
        const response = await window.apiService.login({ username, password });
        
        if (response.success) {
            window.authToken = response.token;
            window.currentUser = response.user;
            
            closeModal('login-modal');
            showNotification('Login successful!');
            showDashboard();
        } else {
            showError('login-error', response.message);
        }
    } catch (error) {
        showError('login-error', error.message || 'Login failed. Please check your credentials and try again.');
        console.error('Login error:', error);
    } finally {
        hideLoading('login-btn', 'Login');
    }
}

async function handleRegister() {
    const formData = {
        username: document.getElementById('register-username').value.trim(),
        email: document.getElementById('register-email').value.trim(),
        password: document.getElementById('register-password').value,
        confirmPassword: document.getElementById('register-confirm-password').value,
        batch: document.getElementById('register-batch').value,
        chapter: document.getElementById('register-chapter').value,
        position: document.getElementById('register-position').value.trim(),
        company: document.getElementById('register-company').value.trim(),
        industry: document.getElementById('register-industry').value
    };

    console.log('Registration form data:', formData);

    // Client-side validation
    const requiredFields = ['username', 'email', 'password', 'confirmPassword', 'batch', 'position', 'company', 'industry', 'chapter'];
    for (const field of requiredFields) {
        if (!formData[field]) {
            showError('register-error', 'Please fill in all fields.');
            return;
        }
    }

    if (formData.password !== formData.confirmPassword) {
        showError('register-error', 'Passwords do not match.');
        return;
    }

    const passwordValidation = validatePasswordStrength(formData.password);
    if (passwordValidation.metCount < 5) {
        showError('register-error', 'Password must meet all security requirements.');
        return;
    }

    showLoading('register-btn');
    clearError('register-error');

    try {
        console.log('Sending registration request...');
        const response = await window.apiService.register(formData);
        
        if (response.success) {
            window.authToken = response.token;
            window.currentUser = response.user;
            
            showSuccess('register-success', 'Registration successful!');
            
            setTimeout(() => {
                closeModal('register-modal');
                showNotification('Welcome to Alumni Meet 2025!');
                showDashboard();
            }, 1500);
        } else {
            showError('register-error', response.message);
        }
    } catch (error) {
        showError('register-error', error.message || 'Registration failed. Please try again.');
        console.error('Registration error:', error);
    } finally {
        hideLoading('register-btn', 'Create Account');
    }
}

function handleLogout() {
    window.currentUser = null;
    window.authToken = null;
    
    // Reset sidebar active states
    document.querySelectorAll('.sidebar-menu a').forEach(link => {
        link.classList.remove('active');
    });
    
    const dashboardLink = document.querySelector('[onclick="showSection(\'dashboard\')"]');
    if (dashboardLink) {
        dashboardLink.classList.add('active');
    }
    
    // Hide all sections
    document.querySelectorAll('[id$="-section"]').forEach(section => {
        section.classList.add('hidden');
    });
    
    showHero();
    showNotification('Logged out successfully!');
}

// Make functions globally available
window.validatePasswordStrength = validatePasswordStrength;
window.updatePasswordStrength = updatePasswordStrength;
window.handleLogin = handleLogin;
window.handleRegister = handleRegister;
window.handleLogout = handleLogout;