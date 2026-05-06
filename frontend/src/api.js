import axios from 'axios'

/**
 * API base URL resolution:
 *
 * Development (npm run dev):
 *   Leave VITE_API_URL unset → uses '/api' → Vite proxy rewrites to
 *   http://localhost:8000  (configured in vite.config.js)
 *
 * Production (Vercel):
 *   Set VITE_API_URL=https://your-backend.onrender.com in Vercel env vars
 *
 * Direct file open / no proxy:
 *   Set VITE_API_URL=http://127.0.0.1:8000 in frontend/.env.local
 */
const BASE_URL = import.meta.env.VITE_API_URL
    ? import.meta.env.VITE_API_URL.replace(/\/$/, '')
    : '/api'

// Log the resolved base URL once at startup — visible in browser DevTools console
console.log('[API] Base URL:', BASE_URL)
console.log('[API] All requests will go to:', BASE_URL + '/<endpoint>/')
console.log('[API] If you see errors, check: uvicorn main:app --reload is running')

const api = axios.create({
    baseURL: BASE_URL,
    headers: { 'Content-Type': 'application/json' },
    timeout: 10000,   // 10 s — surfaces network errors quickly
})

// ── Response interceptor — unified error logging ──────────────────────────────
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.code === 'ERR_NETWORK' || error.code === 'ECONNREFUSED') {
            console.error(
                '[API] Cannot reach backend at', BASE_URL,
                '\n  → Is the FastAPI server running?  uvicorn main:app --reload',
                '\n  → If opening index.html directly, set VITE_API_URL=http://127.0.0.1:8000 in frontend/.env.local'
            )
        }
        return Promise.reject(error)
    }
)

// ── Users ─────────────────────────────────────────────────────────────────────
export const createUser = (data) => api.post('/users/', data)
export const getUsers = () => api.get('/users/')
export const getUser = (id) => api.get(`/users/${id}`)
export const deleteUser = (id) => api.delete(`/users/${id}`)

// ── Appointments ──────────────────────────────────────────────────────────────
export const createAppointment = (data) => api.post('/appointments/', data)
export const getAppointments = () => api.get('/appointments/')
export const updateAppointment = (id, data) => api.put(`/appointments/${id}`, data)
export const deleteAppointment = (id) => api.delete(`/appointments/${id}`)
export const triggerReminder = (id) => api.post(`/appointments/${id}/trigger-reminder`)

// ── Export ────────────────────────────────────────────────────────────────────
export const exportUsers = () => api.get('/export/users', { responseType: 'blob' })
export const exportAppointments = () => api.get('/export/appointments', { responseType: 'blob' })

// ── Admin Auth ────────────────────────────────────────────────────────────────
export const adminLogin = (credentials) => api.post('/admin/login', credentials)
export const adminLogout = () => api.post('/admin/logout')
export const verifyAdmin = () => api.get('/admin/verify')

// ── Analytics ─────────────────────────────────────────────────────────────────
export const getAdminStats = () => api.get('/admin/stats')
export const getAppointmentStats = () => api.get('/admin/stats/appointments')
export const getReminderStats = () => api.get('/admin/stats/reminders')

// ── Notification Logs ────────────────────────────────────────────────────────
export const getNotificationLogs = (params = {}) => api.get('/notification-logs/', { params })
export const getNotificationStats = () => api.get('/notification-logs/stats')

export default api
