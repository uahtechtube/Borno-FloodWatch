/**
 * User Authentication & Session Management Module - Borno Flood Watch Platform
 */

let currentUser = null;

document.addEventListener('DOMContentLoaded', () => {
    initAuthModule();
});

function initAuthModule() {
    setupAuthEventListeners();
    checkAuthSession();
}

// Global View Switchers (Landing vs Dashboard)
function switchToDashboard(pageId = 'page-overview') {
    const landingView = document.getElementById('app-view-landing');
    const dashboardView = document.getElementById('app-view-dashboard');

    if (landingView) landingView.style.display = 'none';
    if (dashboardView) dashboardView.style.display = 'flex';

    // Activate requested workspace tab in dashboard
    const navItem = document.querySelector(`#main-nav-menu [data-page="${pageId}"]`);
    if (navItem) {
        navItem.click();
    }
}

function switchToLanding() {
    const landingView = document.getElementById('app-view-landing');
    const dashboardView = document.getElementById('app-view-dashboard');

    if (dashboardView) dashboardView.style.display = 'none';
    if (landingView) landingView.style.display = 'flex';
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// 1. Session Check API Call
async function checkAuthSession() {
    try {
        const response = await fetch('/api/auth/me');
        const data = await response.json();

        if (data.status === 'authenticated' && data.user) {
            currentUser = data.user;
            renderAuthenticatedUI(currentUser);
        } else {
            currentUser = null;
            renderAnonymousUI();
        }
    } catch (err) {
        console.error("Auth session check error:", err);
        renderAnonymousUI();
    }
}

// 2. Render UI for Authenticated User
function renderAuthenticatedUI(user) {
    const initial = user.full_name ? user.full_name.charAt(0).toUpperCase() : 'U';
    const roleTitle = user.role === 'agent' ? 'SEMA Agent' : (user.role === 'analyst' ? 'Hydrologist' : 'Community Leader');

    const html = `
        <div class="user-profile-pill">
            <div class="user-avatar">${initial}</div>
            <div class="user-info-text">
                <span class="user-name">${escapeHtml(user.full_name)}</span>
                <span class="user-role-tag">${escapeHtml(roleTitle)}</span>
            </div>
        </div>
        <button type="button" class="btn btn-outline btn-sm btn-auth-logout-trigger" title="Sign Out">
            <i class="fa-solid fa-right-to-bracket"></i> Logout
        </button>
    `;

    ['user-profile-badge', 'user-profile-badge-landing'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = html;
    });

    // Sync persona role selector in top bar
    const roleSelect = document.getElementById('persona-role-select');
    if (roleSelect && user.role) {
        roleSelect.value = user.role;
    }

    // Attach logout event listeners
    document.querySelectorAll('.btn-auth-logout-trigger').forEach(btn => {
        btn.onclick = handleLogout;
    });
}

// 3. Render UI for Anonymous Visitor
function renderAnonymousUI() {
    ['user-profile-badge', 'user-profile-badge-landing'].forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.innerHTML = `
                <button type="button" class="btn btn-outline btn-open-auth-modal-trigger">
                    <i class="fa-solid fa-right-to-bracket"></i> Sign In
                </button>
            `;
        }
    });

    document.querySelectorAll('.btn-open-auth-modal-trigger').forEach(btn => {
        btn.onclick = openAuthModal;
    });
}

// 4. Modal Event Listeners Setup
function setupAuthEventListeners() {
    const modal = document.getElementById('auth-modal');
    const closeBtn = document.getElementById('btn-close-auth-modal');

    if (closeBtn) closeBtn.addEventListener('click', closeAuthModal);

    if (modal) {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) closeAuthModal();
        });
    }

    // Tab Switcher (Login vs Register)
    const tabLogin = document.getElementById('tab-btn-login');
    const tabRegister = document.getElementById('tab-btn-register');
    const formLogin = document.getElementById('form-login');
    const formRegister = document.getElementById('form-register');

    if (tabLogin && tabRegister) {
        tabLogin.addEventListener('click', () => {
            tabLogin.classList.add('active');
            tabRegister.classList.remove('active');
            formLogin.style.display = 'block';
            formRegister.style.display = 'none';
            hideAuthAlert();
        });

        tabRegister.addEventListener('click', () => {
            tabRegister.classList.add('active');
            tabLogin.classList.remove('active');
            formRegister.style.display = 'block';
            formLogin.style.display = 'none';
            hideAuthAlert();
        });
    }

    // Form Submissions
    if (formLogin) formLogin.addEventListener('submit', handleLoginSubmit);
    if (formRegister) formRegister.addEventListener('submit', handleRegisterSubmit);

    // Global Click Delegation
    document.addEventListener('click', (e) => {
        // Open Auth Modal
        if (e.target.closest('.btn-open-auth-modal-trigger') || e.target.closest('#btn-landing-login-hero')) {
            openAuthModal();
            return;
        }

        // 1-Click Demo Login
        const demoBtn = e.target.closest('.demo-login-btn');
        if (demoBtn) {
            const email = demoBtn.getAttribute('data-email');
            if (email) executeDemoLogin(email);
            return;
        }

        // Launch Dashboard Triggers
        if (e.target.closest('#btn-launch-dashboard-top') || e.target.closest('#btn-launch-dashboard-hero')) {
            switchToDashboard('page-overview');
            return;
        }

        // Return to Landing Page
        if (e.target.closest('#btn-nav-to-landing')) {
            switchToLanding();
            return;
        }

        // Feature Card Clicks on Landing Page
        const featureCard = e.target.closest('.feature-card');
        if (featureCard) {
            const targetPage = featureCard.getAttribute('data-target');
            if (targetPage) switchToDashboard(targetPage);
            return;
        }
    });
}

function openAuthModal() {
    const modal = document.getElementById('auth-modal');
    if (modal) modal.classList.add('active');
    hideAuthAlert();
}

function closeAuthModal() {
    const modal = document.getElementById('auth-modal');
    if (modal) modal.classList.remove('active');
}

// 5. Login Submission Handler
async function handleLoginSubmit(e) {
    e.preventDefault();
    const email = document.getElementById('login-email').value.trim();
    const password = document.getElementById('login-password').value.trim();

    showAuthAlert('Signing in...', 'info');

    try {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (data.status === 'success' && data.user) {
            currentUser = data.user;
            showAuthAlert('Logged in successfully!', 'success');
            renderAuthenticatedUI(currentUser);
            setTimeout(() => {
                closeAuthModal();
                switchToDashboard('page-overview');
            }, 500);
        } else {
            showAuthAlert(data.message || 'Login failed.', 'error');
        }
    } catch (err) {
        console.error("Login error:", err);
        showAuthAlert('Server connection error. Please try again.', 'error');
    }
}

// 6. Registration Submission Handler
async function handleRegisterSubmit(e) {
    e.preventDefault();
    const full_name = document.getElementById('reg-fullname').value.trim();
    const email = document.getElementById('reg-email').value.trim();
    const organization = document.getElementById('reg-org').value.trim();
    const role = document.getElementById('reg-role').value;
    const password = document.getElementById('reg-password').value.trim();

    showAuthAlert('Creating agency account...', 'info');

    try {
        const response = await fetch('/api/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ full_name, email, organization, role, password })
        });

        const data = await response.json();

        if (data.status === 'success' && data.user) {
            currentUser = data.user;
            showAuthAlert('Account created successfully! Welcome.', 'success');
            renderAuthenticatedUI(currentUser);
            setTimeout(() => {
                closeAuthModal();
                switchToDashboard('page-overview');
            }, 500);
        } else {
            showAuthAlert(data.message || 'Registration failed.', 'error');
        }
    } catch (err) {
        console.error("Registration error:", err);
        showAuthAlert('Server connection error. Please try again.', 'error');
    }
}

// 7. 1-Click Demo Login Execution
async function executeDemoLogin(email) {
    openAuthModal();
    showAuthAlert(`Logging in as ${email}...`, 'info');

    try {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password: 'password123' })
        });

        const data = await response.json();

        if (data.status === 'success' && data.user) {
            currentUser = data.user;
            showAuthAlert(`Authenticated as ${data.user.full_name}!`, 'success');
            renderAuthenticatedUI(currentUser);
            setTimeout(() => {
                closeAuthModal();
                switchToDashboard('page-overview');
            }, 500);
        } else {
            showAuthAlert(data.message || 'Demo login failed.', 'error');
        }
    } catch (err) {
        console.error("Demo login error:", err);
        showAuthAlert('Server connection error.', 'error');
    }
}

// 8. Logout Handler
async function handleLogout() {
    try {
        await fetch('/api/auth/logout', { method: 'POST' });
        currentUser = null;
        renderAnonymousUI();
        switchToLanding();
    } catch (err) {
        console.error("Logout error:", err);
    }
}

// Helpers
function showAuthAlert(msg, type) {
    const alertBox = document.getElementById('auth-alert-msg');
    if (!alertBox) return;
    alertBox.textContent = msg;
    alertBox.className = `auth-alert ${type}`;
    alertBox.style.display = 'block';
}

function hideAuthAlert() {
    const alertBox = document.getElementById('auth-alert-msg');
    if (alertBox) alertBox.style.display = 'none';
}

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>"']/g, function(m) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' }[m];
    });
}
