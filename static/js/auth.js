// Authentication JavaScript for Smart Farm Control System

class AuthManager {
    constructor() {
        this.init();
    }

    init() {
        this.bindEvents();
        setTimeout(() => {
            this.checkAuthStatus();
        }, 100);
    }

    bindEvents() {
        const loginForm = document.getElementById('loginForm');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }

        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => this.handleLogout());
        }
    }

    async handleLogin(event) {
        event.preventDefault();
        const loginBtn = document.getElementById('loginBtn');
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        if (!username || !password) {
            this.showMessage('Please enter both username and password', 'error');
            return;
        }

        try {
            loginBtn.disabled = true;
            loginBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Logging in...';

            const response = await fetch('/api/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    username: username,
                    password: password
                })
            });

            const result = await response.json();

            if (response.ok) {
                this.showMessage('Login successful! Redirecting...', 'success');
                setTimeout(() => {
                    window.location.href = '/';
                }, 1000);
            } else {
                this.showMessage(result.detail || 'Login failed', 'error');
            }
        } catch (error) {
            this.showMessage('Network error. Please try again.', 'error');
        } finally {
            loginBtn.disabled = false;
            loginBtn.innerHTML = '<i class="fas fa-sign-in-alt"></i> Login';
        }
    }

    async handleLogout() {
        try {
            const response = await fetch('/api/logout', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            if (response.ok) {
                this.showMessage('Logged out successfully', 'success');
                setTimeout(() => {
                    window.location.href = '/login';
                }, 1000);
            } else {
                this.showMessage('Logout failed', 'error');
            }
        } catch (error) {
            this.showMessage('Network error during logout', 'error');
        }
    }

    async checkAuthStatus() {
        try {
            const response = await fetch('/api/debug/auth', {
                method: 'GET',
                credentials: 'include'
            });
            console.log(response.ok)
            if (response.ok) {
                const authData = await response.json();
                if (authData.is_authenticated) {
                    const userResponse = await fetch('/api/me', {
                        method: 'GET',
                        credentials: 'include'
                    });
                    
                    if (userResponse.ok) {
                        const userData = await userResponse.json();
                        this.updateUserInfo(userData);
                    }
                } else {
                    if (window.location.pathname !== '/login') {
                        window.location.href = '/login';
                    }
                }
        } 
    }
        catch (error) {
            console.error('Auth check failed:', error);
            if (window.location.pathname !== '/login') {
                window.location.href = '/login';
            }
        }
    }
    updateUserInfo(userData) {
        const userInfoElement = document.getElementById('userInfo');
        if (userInfoElement) {
            userInfoElement.textContent = `Welcome, ${userData.username}`;
        }

        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.style.display = 'block';
        }
    }

    showMessage(message, type) {
        const existingMessages = document.querySelectorAll('.success-message, .error-message');
        existingMessages.forEach(msg => msg.remove());

        const messageElement = document.createElement('div');
        messageElement.className = `${type}-message`;
        messageElement.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
            ${message}
        `;

        const form = document.getElementById('loginForm');
        if (form) {
            form.insertBefore(messageElement, form.firstChild);
        } else {
            const container = document.querySelector('.container') || document.body;
            container.insertBefore(messageElement, container.firstChild);
        }

        setTimeout(() => {
            messageElement.remove();
        }, 5000);
    }

    async makeAuthenticatedRequest(url, options = {}) {
        const defaultOptions = {
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        };
        const response = await fetch(url, { ...defaultOptions, ...options });
        if (response.status === 401) {
            window.location.href = '/login';
            return null;
        }
        return response;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.authManager = new AuthManager();
});

if (typeof module !== 'undefined' && module.exports) {
    module.exports = AuthManager;
}
