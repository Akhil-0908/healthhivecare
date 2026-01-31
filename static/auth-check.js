/**
 * Authentication Check Script
 * Redirects to login page if user is not authenticated
 * Include this script in the <head> of protected pages
 */

(function() {
    'use strict';
    
    // Get current page path
    const currentPath = window.location.pathname;
    
    // Pages that don't require authentication (public pages)
    const publicPages = [
        '/login.html',
        '/user-login.html',
        '/doctor-login.html',
        '/admin-login.html',
        '/user-register.html'
    ];
    
    // Check if current page is public
    const isPublicPage = publicPages.some(page => currentPath.endsWith(page));
    
    // Skip check for public pages
    if (isPublicPage) {
        return;
    }
    
    // For all other pages (including index.html), check authentication
    const token = localStorage.getItem('smartHealthcareToken');
    const role = localStorage.getItem('smartHealthcareRole');
    
    // If no token or role, redirect to login
    if (!token || !role) {
        // Store the intended destination so we can redirect back after login
        sessionStorage.setItem('redirectAfterLogin', currentPath);
        // Use replace to avoid adding to history (so back button doesn't go to protected page)
        window.location.replace('login.html');
        return;
    }
    
    // Role-based page access control
    // Patient pages - redirect doctors and admins
    const patientPages = ['/index.html', '/booking.html', '/queue.html', '/prescriptions.html'];
    if (patientPages.some(page => currentPath.endsWith(page))) {
        if (role === 'doctor') {
            window.location.replace('doctor-dashboard.html');
            return;
        } else if (role === 'admin') {
            window.location.replace('admin.html');
            return;
        }
    }
    
    // Doctor pages - redirect non-doctors
    const doctorPages = ['/doctor-dashboard.html', '/doctor-queue.html', '/doctor-prescriptions.html', '/doctor-schedule.html'];
    if (doctorPages.some(page => currentPath.endsWith(page))) {
        if (role !== 'doctor') {
            window.location.replace('login.html');
            return;
        }
    }
    
    // Admin pages - redirect non-admins
    if (currentPath.endsWith('/admin.html')) {
        if (role !== 'admin') {
            window.location.replace('login.html');
            return;
        }
    }
})();

