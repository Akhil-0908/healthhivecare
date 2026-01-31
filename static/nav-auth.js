/**
 * Navigation authentication script
 * Updates the navigation bar based on login status
 */
(function() {
    'use strict';

    // Function to update navigation based on login status
    function updateNavigation() {
        const token = localStorage.getItem('smartHealthcareToken');
        const role = localStorage.getItem('smartHealthcareRole');
        const userInfo = localStorage.getItem('smartHealthcareUser');
        
        let userRole = role;
        
        // Try to get role from user info if not directly stored
        if (!userRole && userInfo) {
            try {
                const user = JSON.parse(userInfo);
                userRole = user.role || user.type;
            } catch (e) {
                console.error('Error parsing user info:', e);
            }
        }
        
        // Find the navigation bar and login/logout button
        const navLinks = document.querySelector('.nav-links');
        if (!navLinks) return;
        
        // Find existing login/logout button (look for any CTA button, usually the last one)
        let authButton = navLinks.querySelector('.auth-button');
        
        // If no auth-button found, look for existing Login/Logout/Admin CTA button
        if (!authButton) {
            const ctaButtons = navLinks.querySelectorAll('.cta');
            if (ctaButtons.length > 0) {
                authButton = ctaButtons[ctaButtons.length - 1]; // Get the last CTA button
                authButton.classList.add('auth-button');
            }
        }
        
        // If still no button found, create new one
        if (!authButton) {
            authButton = document.createElement('a');
            authButton.className = 'cta auth-button';
            navLinks.appendChild(authButton);
        }
        
        // Update button based on login status
        if (token && userRole) {
            // User is logged in - show logout
            authButton.textContent = 'Logout';
            authButton.href = '#';
            authButton.onclick = function(e) {
                e.preventDefault();
                handleLogout();
            };
            
            // Update button styling based on role
            if (userRole === 'doctor') {
                authButton.style.background = 'linear-gradient(135deg, #06b6d4, #3b82f6)';
            } else if (userRole === 'admin') {
                authButton.style.background = 'linear-gradient(135deg, #a78bfa, #c084fc)';
            } else {
                // Patient/user - default green
                authButton.style.background = 'linear-gradient(135deg, #22c55e, #06b6d4)';
            }
        } else {
            // User is not logged in - show login
            authButton.textContent = 'Login';
            authButton.href = 'login.html';
            authButton.onclick = null;
            authButton.style.background = 'linear-gradient(135deg, #22c55e, #06b6d4)';
        }
    }
    
    // Function to handle logout
    function handleLogout() {
        if (confirm('Are you sure you want to logout?')) {
            localStorage.removeItem('smartHealthcareToken');
            localStorage.removeItem('smartHealthcareRole');
            localStorage.removeItem('smartHealthcareUser');
            localStorage.removeItem('authToken');
            window.location.href = 'index.html';
        }
    }
    
    // Update navigation when page loads
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', updateNavigation);
    } else {
        updateNavigation();
    }
    
    // Also update navigation when localStorage changes (for multi-tab scenarios)
    window.addEventListener('storage', function(e) {
        if (e.key === 'smartHealthcareToken' || e.key === 'smartHealthcareRole') {
            updateNavigation();
        }
    });
})();

