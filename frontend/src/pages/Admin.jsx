import { useState, useEffect, useCallback } from 'react'
import { getUsers, getAppointments, deleteUser, deleteAppointment, updateAppointment, exportUsers, exportAppointments, adminLogout, triggerReminder, getNotificationLogs } from '../api'
import toast from 'react-hot-toast'
import { RefreshCw, Users, CalendarDays, Trash2, AlertCircle, Pencil, X, Download, LogOut, User, Send, Bell, Filter, Search, XCircle } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { clearAdminAuth, getAdminUsername } from '../utils/auth'
import { formatLocalDateTime, formatLocalDate, utcToLocalInput, localInputToUtc } from '../utils/dateFormat'

const TABS = ['Users', 'Appointments', 'Notification Logs']

const REMINDER_COLOR = {
    email: 'text-purple-600',
    whatsapp: 'text-green-600',
    sms: 'text-yellow-600',
    console: 'text-gray-500',
    failed: 'text-red-500',
    missed: 'text-orange-500',
}

/**
 * Convert a UTC ISO string from the API into a "YYYY-MM-DDTHH:MM" string
 * in the user's LOCAL timezone — so the datetime-local input shows the
 * correct local time when the edit modal opens.
 */
function utcIsoToLocalInput(isoString) {
    return utcToLocalInput(isoString)
}

/**
 * Convert a "YYYY-MM-DDTHH:MM" value from a datetime-local input
 * (which is in LOCAL time) to a UTC ISO string for the API.
 */
function localInputToUtcIso(localValue) {
    return localInputToUtc(localValue)
}

// ── Edit Modal ────────────────────────────────────────────────────────────────

function EditModal({ appt, onClose, onSaved }) {
    const [time, setTime] = useState(utcIsoToLocalInput(appt.appointment_time))
    const [apptStatus, setApptStatus] = useState(appt.status)
    const [saving, setSaving] = useState(false)

    const handleSave = async (e) => {
        e.preventDefault()
        setSaving(true)
        try {
            const { data } = await updateAppointment(appt.id, {
                appointment_time: localInputToUtcIso(time),  // always send UTC
                status: apptStatus,
            })
            toast.success(`Appointment #${appt.id} updated — reminder reset`)
            onSaved(data)
        } catch (err) {
            toast.error(err.response?.data?.detail || 'Update failed')
        } finally {
            setSaving(false)
        }
    }

    return (
        /* Backdrop */
        <div
            className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 px-4"
            onClick={(e) => e.target === e.currentTarget && onClose()}
        >
            <div className="bg-white rounded-2xl shadow-xl w-full max-w-sm p-6">
                {/* Header */}
                <div className="flex items-center justify-between mb-5">
                    <h2 className="text-lg font-bold text-gray-800">
                        Edit Appointment #{appt.id}
                    </h2>
                    <button
                        onClick={onClose}
                        className="text-gray-400 hover:text-gray-600 transition-colors"
                    >
                        <X size={20} />
                    </button>
                </div>

                <form onSubmit={handleSave} className="space-y-4">
                    {/* Date & Time */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            New Date & Time
                        </label>
                        <input
                            type="datetime-local"
                            value={time}
                            onChange={(e) => setTime(e.target.value)}
                            required
                            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm
                                       focus:outline-none focus:ring-2 focus:ring-indigo-500"
                        />
                        <p className="text-xs text-gray-400 mt-1">
                            Shown in your local time — sent to server as UTC.
                        </p>
                    </div>

                    {/* Status */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            Status
                        </label>
                        <select
                            value={apptStatus}
                            onChange={(e) => setApptStatus(e.target.value)}
                            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm
                                       focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
                        >
                            <option value="scheduled">scheduled</option>
                            <option value="cancelled">cancelled</option>
                        </select>
                    </div>

                    {/* Info banner */}
                    <div className="bg-amber-50 border border-amber-200 rounded-lg px-3 py-2 text-xs text-amber-700">
                        ⚠️ Saving will reset the reminder — a new reminder will be sent
                        60 min before the updated time.
                    </div>

                    {/* Actions */}
                    <div className="flex gap-2 pt-1">
                        <button
                            type="button"
                            onClick={onClose}
                            className="flex-1 border border-gray-300 text-gray-600 rounded-lg
                                       py-2 text-sm font-medium hover:bg-gray-50 transition-colors"
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            disabled={saving}
                            className="flex-1 bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-300
                                       text-white rounded-lg py-2 text-sm font-semibold transition-colors"
                        >
                            {saving ? 'Saving...' : 'Save Changes'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    )
}

export default function Admin() {
    const [tab, setTab] = useState('Users')
    const [users, setUsers] = useState([])
    const [appointments, setAppointments] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)          // ← track error message
    const [filter, setFilter] = useState('all')
    const [editing, setEditing] = useState(null)     // ← add editing state
    const [exporting, setExporting] = useState(null) // ← add export loading state
    const [sendingReminder, setSendingReminder] = useState(null) // ← add reminder sending state
    const [notificationLogs, setNotificationLogs] = useState([])
    const [notificationFilter, setNotificationFilter] = useState('all')

    // New search and filter states
    const [searchQuery, setSearchQuery] = useState('')
    const [statusFilter, setStatusFilter] = useState('all')
    const [reminderTypeFilter, setReminderTypeFilter] = useState('all')
    const [dateFilter, setDateFilter] = useState('all')

    const navigate = useNavigate()

    const load = useCallback(async () => {
        setLoading(true)
        setError(null)
        console.log('[Admin] Fetching users and appointments')
        try {
            const [u, a, logs] = await Promise.all([
                getUsers(),
                getAppointments(),
                getNotificationLogs({ limit: 100 })
            ])
            console.log('[Admin] Loaded', u.data.length, 'users,', a.data.length, 'appointments,', logs.data.length, 'notification logs')
            setUsers(u.data)
            setAppointments(a.data)
            setNotificationLogs(logs.data)
        } catch (err) {
            const msg = err.response?.data?.detail
                || err.message
                || 'Cannot reach backend'
            console.error('[Admin] Failed to load data:', msg, err)
            setError(msg)
            toast.error('Failed to load data')
        } finally {
            setLoading(false)
        }
    }, [])

    useEffect(() => { load() }, [load])

    const handleDeleteUser = async (id) => {
        if (!confirm(`Delete user #${id} and all their appointments?`)) return
        try {
            await deleteUser(id)
            toast.success('User deleted')
            setUsers((prev) => prev.filter((u) => u.id !== id))
            setAppointments((prev) => prev.filter((a) => a.user_id !== id))
        } catch (err) {
            toast.error(err.response?.data?.detail || 'Delete failed')
        }
    }

    const handleDeleteAppt = async (id) => {
        if (!confirm('Delete this appointment?')) return
        try {
            await deleteAppointment(id)
            toast.success('Appointment deleted')
            setAppointments((prev) => prev.filter((a) => a.id !== id))
        } catch {
            toast.error('Delete failed')
        }
    }

    // Called by EditModal after a successful save
    const handleSaved = (updated) => {
        setAppointments((prev) =>
            prev.map((a) => (a.id === updated.id ? updated : a))
        )
        setEditing(null)
    }

    // Export functions
    const handleExportUsers = async () => {
        setExporting('users')
        try {
            const response = await exportUsers()

            // Create download link
            const url = window.URL.createObjectURL(new Blob([response.data]))
            const link = document.createElement('a')
            link.href = url

            // Extract filename from response headers or use default
            const contentDisposition = response.headers['content-disposition']
            const filename = contentDisposition
                ? contentDisposition.split('filename=')[1]?.replace(/"/g, '')
                : `users_report_${new Date().toISOString().slice(0, 10)}.csv`

            link.setAttribute('download', filename)
            document.body.appendChild(link)
            link.click()
            link.remove()
            window.URL.revokeObjectURL(url)

            toast.success(`Users report exported: ${filename}`)
        } catch (err) {
            console.error('Export users failed:', err)
            toast.error(err.response?.data?.detail || 'Export failed')
        } finally {
            setExporting(null)
        }
    }

    const handleExportAppointments = async () => {
        setExporting('appointments')
        try {
            const response = await exportAppointments()

            // Create download link
            const url = window.URL.createObjectURL(new Blob([response.data]))
            const link = document.createElement('a')
            link.href = url

            // Extract filename from response headers or use default
            const contentDisposition = response.headers['content-disposition']
            const filename = contentDisposition
                ? contentDisposition.split('filename=')[1]?.replace(/"/g, '')
                : `appointments_report_${new Date().toISOString().slice(0, 10)}.csv`

            link.setAttribute('download', filename)
            document.body.appendChild(link)
            link.click()
            link.remove()
            window.URL.revokeObjectURL(url)

            toast.success(`Appointments report exported: ${filename}`)
        } catch (err) {
            console.error('Export appointments failed:', err)
            toast.error(err.response?.data?.detail || 'Export failed')
        } finally {
            setExporting(null)
        }
    }

    // Logout function
    const handleLogout = async () => {
        try {
            await adminLogout()
            clearAdminAuth()
            toast.success('Logged out successfully')
            navigate('/admin-login')
        } catch (err) {
            console.error('Logout error:', err)
            // Still clear auth even if API call fails
            clearAdminAuth()
            navigate('/admin-login')
        }
    }

    // Trigger reminder function
    const handleTriggerReminder = async (appointmentId) => {
        setSendingReminder(appointmentId)
        try {
            const { data } = await triggerReminder(appointmentId)

            toast.success(`Reminder sent successfully via ${data.reminder_type}`)

            // Refresh appointments to show updated reminder status
            await load()

        } catch (err) {
            console.error('Trigger reminder error:', err)
            toast.error(err.response?.data?.detail || 'Failed to send reminder')
        } finally {
            setSendingReminder(null)
        }
    }

    const now = new Date()

    // Helper function to enrich appointments with user data for searching
    const enrichedAppointments = appointments.map(appointment => {
        const user = users.find(u => u.id === appointment.user_id)
        return {
            ...appointment,
            user_name: user?.name || '',
            user_phone: user?.phone || '',
            user_email: user?.email || ''
        }
    })

    // Comprehensive filtering function
    const getFilteredAppointments = () => {
        return enrichedAppointments.filter((a) => {
            // Search filter
            if (searchQuery.trim()) {
                const query = searchQuery.toLowerCase()
                const matchesId = a.id.toString().includes(query)
                const matchesUserName = a.user_name.toLowerCase().includes(query)
                const matchesPhone = a.user_phone.toLowerCase().includes(query)

                if (!matchesId && !matchesUserName && !matchesPhone) {
                    return false
                }
            }

            // Status filter
            if (statusFilter !== 'all') {
                if (statusFilter === 'scheduled' && a.status !== 'scheduled') return false
                if (statusFilter === 'cancelled' && a.status !== 'cancelled') return false
                if (statusFilter === 'reminded' && !a.reminded) return false
                if (statusFilter === 'pending' && (a.reminded || new Date(a.appointment_time) <= now)) return false
            }

            // Reminder type filter
            if (reminderTypeFilter !== 'all') {
                if (reminderTypeFilter === 'email' && a.reminder_type !== 'email') return false
                if (reminderTypeFilter === 'sms' && a.reminder_type !== 'sms') return false
                if (reminderTypeFilter === 'whatsapp' && a.reminder_type !== 'whatsapp') return false
                if (reminderTypeFilter === 'console' && a.reminder_type !== 'console') return false
                if (reminderTypeFilter === 'none' && a.reminder_type) return false
            }

            // Date filter
            if (dateFilter !== 'all') {
                const appointmentDate = new Date(a.appointment_time)
                const today = new Date()
                today.setHours(0, 0, 0, 0)
                const tomorrow = new Date(today)
                tomorrow.setDate(tomorrow.getDate() + 1)

                if (dateFilter === 'today') {
                    const appointmentDay = new Date(appointmentDate)
                    appointmentDay.setHours(0, 0, 0, 0)
                    if (appointmentDay.getTime() !== today.getTime()) return false
                }
                if (dateFilter === 'upcoming' && appointmentDate <= now) return false
                if (dateFilter === 'past' && appointmentDate > now) return false
            }

            // Legacy filter (for backward compatibility)
            if (filter === 'upcoming') return !a.reminded && new Date(a.appointment_time) > now
            if (filter === 'reminded') return a.reminded

            return true
        })
    }

    const filteredAppts = getFilteredAppointments()

    // Clear all filters function
    const clearAllFilters = () => {
        setSearchQuery('')
        setStatusFilter('all')
        setReminderTypeFilter('all')
        setDateFilter('all')
        setFilter('all')
    }

    // Check if any filters are active
    const hasActiveFilters = searchQuery.trim() || statusFilter !== 'all' ||
        reminderTypeFilter !== 'all' || dateFilter !== 'all' || filter !== 'all'

    // Stats
    const totalAppts = appointments.length
    const reminded = appointments.filter((a) => a.reminded).length
    const upcoming = appointments.filter((a) => !a.reminded && new Date(a.appointment_time) > now).length

    // Filtered notification logs
    const filteredLogs = notificationLogs.filter((log) => {
        if (notificationFilter === 'all') return true
        if (notificationFilter === 'success') return log.status === 'success'
        if (notificationFilter === 'failed') return log.status === 'failed'
        return log.notification_type === notificationFilter
    })

    return (
        <div className="max-w-6xl mx-auto mt-10 px-4 pb-16">
            {/* Edit modal */}
            {editing && (
                <EditModal
                    appt={editing}
                    onClose={() => setEditing(null)}
                    onSaved={handleSaved}
                />
            )}

            {/* Header */}
            <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                    <h1 className="text-2xl font-bold text-gray-800">Admin Dashboard</h1>
                    <div className="hidden sm:flex items-center gap-2 px-3 py-1 bg-indigo-50 rounded-full">
                        <User size={14} className="text-indigo-600" />
                        <span className="text-sm text-indigo-700 font-medium">
                            {getAdminUsername() || 'Admin'}
                        </span>
                    </div>
                </div>
                <div className="flex items-center gap-3">
                    {/* Export buttons */}
                    <button
                        onClick={handleExportUsers}
                        disabled={exporting === 'users'}
                        className="flex items-center gap-1.5 px-3 py-2 text-sm bg-green-600 hover:bg-green-700 
                                   disabled:bg-green-300 text-white rounded-lg font-medium transition-colors"
                        title="Export users to CSV"
                    >
                        <Download size={15} />
                        {exporting === 'users' ? 'Exporting...' : 'Export Users'}
                    </button>

                    <button
                        onClick={handleExportAppointments}
                        disabled={exporting === 'appointments'}
                        className="flex items-center gap-1.5 px-3 py-2 text-sm bg-blue-600 hover:bg-blue-700 
                                   disabled:bg-blue-300 text-white rounded-lg font-medium transition-colors"
                        title="Export appointments to CSV"
                    >
                        <Download size={15} />
                        {exporting === 'appointments' ? 'Exporting...' : 'Export Appointments'}
                    </button>

                    <button
                        onClick={load}
                        className="flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-800"
                    >
                        <RefreshCw size={15} /> Refresh
                    </button>

                    {/* Logout button */}
                    <button
                        onClick={handleLogout}
                        className="flex items-center gap-1.5 px-3 py-2 text-sm text-red-600 hover:text-red-800
                                   border border-red-200 hover:border-red-300 rounded-lg transition-colors"
                        title="Logout"
                    >
                        <LogOut size={15} />
                        <span className="hidden sm:inline">Logout</span>
                    </button>
                </div>
            </div>

            {/* Stats cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
                {[
                    { label: 'Total Users', value: users.length, color: 'bg-blue-50 text-blue-700' },
                    { label: 'Total Appointments', value: totalAppts, color: 'bg-indigo-50 text-indigo-700' },
                    { label: 'Upcoming', value: upcoming, color: 'bg-yellow-50 text-yellow-700' },
                    { label: 'Reminded', value: reminded, color: 'bg-green-50 text-green-700' },
                ].map(({ label, value, color }) => (
                    <div key={label} className={`rounded-xl p-4 ${color}`}>
                        <p className="text-2xl font-bold">{value}</p>
                        <p className="text-sm mt-0.5 opacity-80">{label}</p>
                    </div>
                ))}
            </div>

            {/* Tabs */}
            <div className="flex gap-2 mb-5 border-b border-gray-200">
                {TABS.map((t) => (
                    <button
                        key={t}
                        onClick={() => setTab(t)}
                        className={`flex items-center gap-1.5 px-4 py-2 text-sm font-medium
              border-b-2 transition-colors ${tab === t
                                ? 'border-blue-600 text-blue-600'
                                : 'border-transparent text-gray-500 hover:text-gray-700'
                            }`}
                    >
                        {t === 'Users' ? <Users size={15} /> :
                            t === 'Appointments' ? <CalendarDays size={15} /> :
                                <Bell size={15} />}
                        {t}
                    </button>
                ))}
            </div>

            {loading ? (
                <div className="text-center py-16 text-gray-400">Loading...</div>
            ) : error ? (
                <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-center">
                    <AlertCircle size={36} className="mx-auto mb-3 text-red-400" />
                    <p className="font-semibold text-red-700 mb-1">Failed to load data</p>
                    <p className="text-sm text-red-500 mb-4 font-mono">{error}</p>
                    <div className="text-xs text-gray-500 space-y-1 mb-4">
                        <p>• Is the backend running? <code className="bg-gray-100 px-1 rounded">uvicorn main:app --reload</code></p>
                        <p>• Is <code className="bg-gray-100 px-1 rounded">VITE_API_URL=http://127.0.0.1:8000</code> set in <code className="bg-gray-100 px-1 rounded">frontend/.env.local</code>?</p>
                        <p>• Check the browser Console tab for the exact request URL</p>
                    </div>
                    <button
                        onClick={load}
                        className="bg-red-600 hover:bg-red-700 text-white text-sm px-4 py-2 rounded-lg"
                    >
                        Retry
                    </button>
                </div>
            ) : tab === 'Users' ? (
                /* ── Users table ── */
                <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                    <table className="w-full text-sm">
                        <thead className="bg-gray-50 text-gray-600 text-xs uppercase tracking-wide">
                            <tr>
                                {['ID', 'Name', 'Email / Phone', 'Preference', 'Actions'].map((h) => (
                                    <th key={h} className="px-4 py-3 text-left">{h}</th>
                                ))}
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-100">
                            {users.length === 0 ? (
                                <tr>
                                    <td colSpan={5} className="text-center py-10 text-gray-400">
                                        <AlertCircle size={32} className="mx-auto mb-2 opacity-30" />
                                        No users yet
                                    </td>
                                </tr>
                            ) : users.map((u) => (
                                <tr key={u.id} className="hover:bg-gray-50 transition-colors">
                                    <td className="px-4 py-3 font-mono text-gray-500">#{u.id}</td>
                                    <td className="px-4 py-3 font-medium text-gray-800">{u.name}</td>
                                    <td className="px-4 py-3 text-gray-600">
                                        {u.email && <span className="block">{u.email}</span>}
                                        {u.phone && <span className="block text-xs text-gray-400">{u.phone}</span>}
                                        {!u.email && !u.phone && <span className="text-gray-300">—</span>}
                                    </td>
                                    <td className="px-4 py-3">
                                        <span className="bg-blue-50 text-blue-700 text-xs px-2 py-0.5 rounded-full">
                                            {u.preference}
                                        </span>
                                    </td>
                                    <td className="px-4 py-3">
                                        <button
                                            onClick={() => handleDeleteUser(u.id)}
                                            className="text-red-400 hover:text-red-600"
                                        >
                                            <Trash2 size={15} />
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            ) : tab === 'Appointments' ? (
                /* ── Appointments table with search and filters ── */
                <>
                    {/* Search and Filter Bar */}
                    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4 mb-4">
                        {/* Search Bar */}
                        <div className="flex flex-col sm:flex-row gap-4 mb-4">
                            <div className="flex-1 relative">
                                <Search size={16} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
                                <input
                                    type="text"
                                    placeholder="Search by appointment ID, user name, or phone number..."
                                    value={searchQuery}
                                    onChange={(e) => setSearchQuery(e.target.value)}
                                    className="w-full pl-10 pr-10 py-2 border border-gray-300 rounded-lg text-sm
                                               focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                                />
                                {searchQuery && (
                                    <button
                                        onClick={() => setSearchQuery('')}
                                        className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
                                    >
                                        <XCircle size={16} />
                                    </button>
                                )}
                            </div>

                            {/* Clear Filters Button */}
                            {hasActiveFilters && (
                                <button
                                    onClick={clearAllFilters}
                                    className="flex items-center gap-2 px-4 py-2 text-sm text-gray-600 hover:text-gray-800
                                               border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                                >
                                    <XCircle size={14} />
                                    Clear Filters
                                </button>
                            )}
                        </div>

                        {/* Filter Dropdowns */}
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                            {/* Status Filter */}
                            <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Status</label>
                                <select
                                    value={statusFilter}
                                    onChange={(e) => setStatusFilter(e.target.value)}
                                    className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg
                                               focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
                                >
                                    <option value="all">All Status</option>
                                    <option value="scheduled">Scheduled</option>
                                    <option value="cancelled">Cancelled</option>
                                    <option value="reminded">Reminded</option>
                                    <option value="pending">Pending</option>
                                </select>
                            </div>

                            {/* Reminder Type Filter */}
                            <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Reminder Type</label>
                                <select
                                    value={reminderTypeFilter}
                                    onChange={(e) => setReminderTypeFilter(e.target.value)}
                                    className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg
                                               focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
                                >
                                    <option value="all">All Types</option>
                                    <option value="email">Email</option>
                                    <option value="sms">SMS</option>
                                    <option value="whatsapp">WhatsApp</option>
                                    <option value="console">Console</option>
                                    <option value="none">No Reminder</option>
                                </select>
                            </div>

                            {/* Date Filter */}
                            <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Date</label>
                                <select
                                    value={dateFilter}
                                    onChange={(e) => setDateFilter(e.target.value)}
                                    className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg
                                               focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
                                >
                                    <option value="all">All Dates</option>
                                    <option value="today">Today</option>
                                    <option value="upcoming">Upcoming</option>
                                    <option value="past">Past</option>
                                </select>
                            </div>

                            {/* Legacy Quick Filters */}
                            <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">Quick Filter</label>
                                <select
                                    value={filter}
                                    onChange={(e) => setFilter(e.target.value)}
                                    className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg
                                               focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
                                >
                                    <option value="all">All</option>
                                    <option value="upcoming">Upcoming</option>
                                    <option value="reminded">Reminded</option>
                                </select>
                            </div>
                        </div>

                        {/* Results Count */}
                        <div className="mt-3 pt-3 border-t border-gray-200">
                            <p className="text-sm text-gray-600">
                                Showing {filteredAppts.length} of {appointments.length} appointments
                                {hasActiveFilters && (
                                    <span className="ml-2 px-2 py-1 bg-blue-100 text-blue-700 rounded-full text-xs">
                                        Filtered
                                    </span>
                                )}
                            </p>
                        </div>
                    </div>

                    {/* Appointments Table */}
                    <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                        <table className="w-full text-sm">
                            <thead className="bg-gray-50 text-gray-600 text-xs uppercase tracking-wide">
                                <tr>
                                    {['ID', 'User', 'Appointment Time', 'Status', 'Reminder', 'Sent At', 'Actions'].map((h) => (
                                        <th key={h} className="px-4 py-3 text-left">{h}</th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-gray-100">
                                {filteredAppts.length === 0 ? (
                                    <tr>
                                        <td colSpan={7} className="text-center py-16 text-gray-400">
                                            <AlertCircle size={32} className="mx-auto mb-3 opacity-30" />
                                            <p className="text-lg font-medium mb-2">No appointments found</p>
                                            {hasActiveFilters ? (
                                                <div>
                                                    <p className="text-sm mb-3">No appointments match your current filters</p>
                                                    <button
                                                        onClick={clearAllFilters}
                                                        className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white
                                                                   rounded-lg hover:bg-blue-700 transition-colors text-sm"
                                                    >
                                                        <XCircle size={14} />
                                                        Clear All Filters
                                                    </button>
                                                </div>
                                            ) : (
                                                <p className="text-sm">No appointments have been created yet</p>
                                            )}
                                        </td>
                                    </tr>
                                ) : filteredAppts.map((a) => (
                                    <tr key={a.id} className="hover:bg-gray-50 transition-colors">
                                        <td className="px-4 py-3 font-mono text-gray-500">#{a.id}</td>
                                        <td className="px-4 py-3">
                                            <div className="text-gray-800 font-medium">
                                                {a.user_name || `User #${a.user_id}`}
                                            </div>
                                            {a.user_phone && (
                                                <div className="text-xs text-gray-400">{a.user_phone}</div>
                                            )}
                                        </td>
                                        <td className="px-4 py-3 text-gray-800">
                                            {formatLocalDateTime(a.appointment_time)}
                                        </td>
                                        <td className="px-4 py-3">
                                            <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${a.status === 'scheduled'
                                                ? 'bg-blue-50 text-blue-700'
                                                : 'bg-gray-100 text-gray-600'
                                                }`}>
                                                {a.status}
                                            </span>
                                        </td>
                                        <td className="px-4 py-3">
                                            {a.reminded ? (
                                                <span className={`text-xs font-semibold ${REMINDER_COLOR[a.reminder_type] || 'text-gray-500'}`}>
                                                    ✓ {a.reminder_type}
                                                </span>
                                            ) : (
                                                <span className="text-xs text-gray-400">pending</span>
                                            )}
                                        </td>
                                        <td className="px-4 py-3 text-xs text-gray-500">
                                            {formatLocalDateTime(a.reminder_sent_time)}
                                        </td>
                                        <td className="px-4 py-3">
                                            <div className="flex items-center gap-2">
                                                {/* Send Reminder button */}
                                                <button
                                                    onClick={() => handleTriggerReminder(a.id)}
                                                    disabled={sendingReminder === a.id}
                                                    className="text-green-500 hover:text-green-700 disabled:text-green-300 
                                                               transition-colors disabled:cursor-not-allowed"
                                                    title={sendingReminder === a.id ? "Sending reminder..." : "Send reminder now"}
                                                >
                                                    <Send size={15} className={sendingReminder === a.id ? "animate-pulse" : ""} />
                                                </button>

                                                {/* Edit — only for non-reminded appointments */}
                                                {!a.reminded && (
                                                    <button
                                                        onClick={() => setEditing(a)}
                                                        className="text-indigo-400 hover:text-indigo-600 transition-colors"
                                                        title="Edit appointment"
                                                    >
                                                        <Pencil size={15} />
                                                    </button>
                                                )}

                                                <button
                                                    onClick={() => handleDeleteAppt(a.id)}
                                                    className="text-red-400 hover:text-red-600 transition-colors"
                                                    title="Delete appointment"
                                                >
                                                    <Trash2 size={15} />
                                                </button>
                                            </div>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </>
            ) : (
                /* ── Notification Logs table ── */
                <>
                    {/* Filter bar for notification logs */}
                    <div className="flex gap-2 mb-4">
                        {['all', 'email', 'sms', 'whatsapp', 'console', 'success', 'failed'].map((f) => (
                            <button
                                key={f}
                                onClick={() => setNotificationFilter(f)}
                                className={`flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium transition-colors ${notificationFilter === f
                                    ? 'bg-blue-600 text-white'
                                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                                    }`}
                            >
                                <Filter size={12} />
                                {f.charAt(0).toUpperCase() + f.slice(1)}
                                {f === 'all' && ` (${notificationLogs.length})`}
                            </button>
                        ))}
                    </div>

                    <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
                        <table className="w-full text-sm">
                            <thead className="bg-gray-50 text-gray-600 text-xs uppercase tracking-wide">
                                <tr>
                                    {['ID', 'User', 'Type', 'Status', 'Message', 'Sent At', 'Appointment'].map((h) => (
                                        <th key={h} className="px-4 py-3 text-left">{h}</th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-gray-100">
                                {filteredLogs.length === 0 ? (
                                    <tr>
                                        <td colSpan={7} className="text-center py-10 text-gray-400">
                                            <Bell size={32} className="mx-auto mb-2 opacity-30" />
                                            No notification logs
                                        </td>
                                    </tr>
                                ) : filteredLogs.map((log) => (
                                    <tr key={log.id} className="hover:bg-gray-50 transition-colors">
                                        <td className="px-4 py-3 font-mono text-gray-500">#{log.id}</td>
                                        <td className="px-4 py-3">
                                            <div className="text-gray-800 font-medium">{log.user_name}</div>
                                            <div className="text-xs text-gray-400">ID: {log.user_id}</div>
                                        </td>
                                        <td className="px-4 py-3">
                                            <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${log.notification_type === 'email' ? 'bg-purple-50 text-purple-700' :
                                                log.notification_type === 'sms' ? 'bg-yellow-50 text-yellow-700' :
                                                    log.notification_type === 'whatsapp' ? 'bg-green-50 text-green-700' :
                                                        'bg-gray-50 text-gray-700'
                                                }`}>
                                                {log.notification_type}
                                            </span>
                                        </td>
                                        <td className="px-4 py-3">
                                            <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${log.status === 'success' ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'
                                                }`}>
                                                {log.status === 'success' ? '✓ Success' : '✗ Failed'}
                                            </span>
                                        </td>
                                        <td className="px-4 py-3 text-gray-600 max-w-xs">
                                            <div className="truncate" title={log.message}>
                                                {log.message || '—'}
                                            </div>
                                        </td>
                                        <td className="px-4 py-3 text-xs text-gray-500">
                                            {formatLocalDateTime(log.sent_at)}
                                        </td>
                                        <td className="px-4 py-3">
                                            <div className="text-xs text-gray-600">
                                                <div>Appt #{log.appointment_id}</div>
                                                {log.appointment_time && (
                                                    <div className="text-gray-400">
                                                        {formatLocalDate(log.appointment_time)}
                                                    </div>
                                                )}
                                            </div>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </>
            )}
        </div>
    )
}
