/**
 * Date formatting utilities for consistent timezone handling across the app.
 * 
 * All appointment times are stored as UTC in the database and need to be
 * converted to the user's local timezone for display.
 */

/**
 * Format a UTC datetime string to local browser timezone.
 * 
 * @param {string} utcDateString - UTC datetime string from API (e.g., "2024-01-15T14:30:00")
 * @returns {string} Formatted local datetime string
 */
export function formatLocalDateTime(utcDateString) {
    if (!utcDateString) return '—'

    // Add 'Z' suffix to ensure JavaScript treats it as UTC
    const utcString = utcDateString.endsWith('Z') ? utcDateString : utcDateString + 'Z'
    return new Date(utcString).toLocaleString()
}

/**
 * Format a UTC datetime string to local date only.
 * 
 * @param {string} utcDateString - UTC datetime string from API
 * @returns {string} Formatted local date string
 */
export function formatLocalDate(utcDateString) {
    if (!utcDateString) return '—'

    // Add 'Z' suffix to ensure JavaScript treats it as UTC
    const utcString = utcDateString.endsWith('Z') ? utcDateString : utcDateString + 'Z'
    return new Date(utcString).toLocaleDateString()
}

/**
 * Format a UTC datetime string to local time only.
 * 
 * @param {string} utcDateString - UTC datetime string from API
 * @returns {string} Formatted local time string
 */
export function formatLocalTime(utcDateString) {
    if (!utcDateString) return '—'

    // Add 'Z' suffix to ensure JavaScript treats it as UTC
    const utcString = utcDateString.endsWith('Z') ? utcDateString : utcDateString + 'Z'
    return new Date(utcString).toLocaleTimeString()
}

/**
 * Convert a UTC ISO string to a "YYYY-MM-DDTHH:MM" string in local timezone
 * for use with datetime-local inputs.
 * 
 * @param {string} utcIsoString - UTC ISO string from API
 * @returns {string} Local datetime string for datetime-local input
 */
export function utcToLocalInput(utcIsoString) {
    const d = new Date(utcIsoString.endsWith('Z') ? utcIsoString : utcIsoString + 'Z')
    // getTimezoneOffset returns minutes; we subtract to get local time
    const localMs = d.getTime() - d.getTimezoneOffset() * 60_000
    return new Date(localMs).toISOString().slice(0, 16)
}

/**
 * Convert a "YYYY-MM-DDTHH:MM" value from a datetime-local input
 * (which is in LOCAL time) to a UTC ISO string for the API.
 * 
 * @param {string} localValue - Local datetime string from datetime-local input
 * @returns {string} UTC ISO string for API
 */
export function localInputToUtc(localValue) {
    return new Date(localValue).toISOString()
}