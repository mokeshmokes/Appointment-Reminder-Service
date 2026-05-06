/**
 * Authentication utilities for admin access.
 */

/**
 * Check if admin is authenticated
 * @returns {boolean} True if admin is logged in
 */
export const isAdminAuthenticated = () => {
    return localStorage.getItem('adminAuth') === 'true'
}

/**
 * Get admin username from localStorage
 * @returns {string|null} Admin username or null
 */
export const getAdminUsername = () => {
    return localStorage.getItem('adminUsername')
}

/**
 * Clear admin authentication
 */
export const clearAdminAuth = () => {
    localStorage.removeItem('adminAuth')
    localStorage.removeItem('adminUsername')
}

/**
 * Set admin authentication
 * @param {string} username - Admin username
 */
export const setAdminAuth = (username) => {
    localStorage.setItem('adminAuth', 'true')
    localStorage.setItem('adminUsername', username)
}