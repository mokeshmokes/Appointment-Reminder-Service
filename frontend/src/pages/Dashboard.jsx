import { useState, useEffect, useCallback } from 'react'
import { getAppointments, updateAppointment, deleteAppointment } from '../api'
import toast from 'react-hot-toast'
import { RefreshCw, Trash2, Pencil, Clock, CheckCircle, AlertCircle, X } from 'lucide-react'
import { formatLocalDateTime, utcToLocalInput, localInputToUtc } from '../utils/dateFormat'

// ── Helpers ───────────────────────────────────────────────────────────────────

const STATUS_BADGE = {
    scheduled: 'bg-blue-100 text-blue-700',
    reminded: 'bg-green-100 text-green-700',
    cancelled: 'bg-red-100 text-red-700',
}

const REMINDER_BADGE = {
    email: 'bg-purple-100 text-purple-700',
    whatsapp: 'bg-green-100 text-green-700',
    sms: 'bg-yellow-100 text-yellow-700',
    console: 'bg-gray-100 text-gray-600',
    failed: 'bg-red-100 text-red-600',
    missed: 'bg-orange-100 text-orange-600',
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

function StatusIcon({ reminded }) {
    if (reminded) return <CheckCircle size={16} className="text-green-500" />
    return <Clock size={16} className="text-blue-400" />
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

// ── Main page ─────────────────────────────────────────────────────────────────

export default function Dashboard() {
    const [appointments, setAppointments] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)          // ← track error message
    const [userId, setUserId] = useState('')
    const [editing, setEditing] = useState(null)

    const load = useCallback(async () => {
        setLoading(true)
        setError(null)
        console.log('[Dashboard] Fetching appointments from /appointments/')
        try {
            const { data } = await getAppointments()
            console.log('[Dashboard] Loaded', data.length, 'appointments')
            setAppointments(data)
        } catch (err) {
            const msg = err.response?.data?.detail
                || err.message
                || 'Cannot reach backend'
            console.error('[Dashboard] Failed to load appointments:', msg, err)
            setError(msg)
            toast.error('Failed to load appointments')
        } finally {
            setLoading(false)
        }
    }, [])

    useEffect(() => { load() }, [load])

    const handleDelete = async (id) => {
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

    const filtered = userId
        ? appointments.filter((a) => String(a.user_id) === userId)
        : appointments

    return (
        <div className="max-w-5xl mx-auto mt-10 px-4">
            {/* Edit modal */}
            {editing && (
                <EditModal
                    appt={editing}
                    onClose={() => setEditing(null)}
                    onSaved={handleSaved}
                />
            )}

            <div className="flex items-center justify-between mb-6">
                <h1 className="text-2xl font-bold text-gray-800">My Appointments</h1>
                <button
                    onClick={load}
                    className="flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-800"
                >
                    <RefreshCw size={15} /> Refresh
                </button>
            </div>

            {/* Filter by user ID */}
            <div className="mb-4 flex items-center gap-3">
                <input
                    type="number"
                    placeholder="Filter by User ID"
                    value={userId}
                    onChange={(e) => setUserId(e.target.value)}
                    className="border border-gray-300 rounded-lg px-3 py-1.5 text-sm w-48
                               focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                {userId && (
                    <button
                        onClick={() => setUserId('')}
                        className="text-xs text-gray-500 hover:text-gray-700"
                    >
                        Clear
                    </button>
                )}
                <span className="text-sm text-gray-500">{filtered.length} appointment(s)</span>
            </div>

            {loading ? (
                <div className="text-center py-16 text-gray-400">Loading...</div>
            ) : error ? (
                <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-center">
                    <AlertCircle size={36} className="mx-auto mb-3 text-red-400" />
                    <p className="font-semibold text-red-700 mb-1">Failed to load appointments</p>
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
            ) : filtered.length === 0 ? (
                <div className="text-center py-16 text-gray-400">
                    <AlertCircle size={40} className="mx-auto mb-3 opacity-40" />
                    <p>No appointments found.</p>
                </div>
            ) : (
                <div className="grid gap-3">
                    {filtered.map((appt) => (
                        <div
                            key={appt.id}
                            className="bg-white rounded-xl shadow-sm border border-gray-100
                                       p-4 flex items-center justify-between gap-4"
                        >
                            {/* Left: status icon + info */}
                            <div className="flex items-center gap-3 min-w-0">
                                <StatusIcon reminded={appt.reminded} />
                                <div className="min-w-0">
                                    <p className="font-semibold text-gray-800 text-sm">
                                        Appointment #{appt.id}
                                        <span className="ml-2 text-xs text-gray-400 font-normal">
                                            User #{appt.user_id}
                                        </span>
                                    </p>
                                    {/* toLocaleString() converts UTC → user's local time automatically */}
                                    <p className="text-xs text-gray-500 mt-0.5">
                                        {formatLocalDateTime(appt.appointment_time)}
                                    </p>
                                </div>
                            </div>

                            {/* Right: badges + actions */}
                            <div className="flex items-center gap-2 flex-shrink-0">
                                <span className={`text-xs px-2 py-0.5 rounded-full font-medium
                                    ${STATUS_BADGE[appt.status] || 'bg-gray-100 text-gray-600'}`}>
                                    {appt.status}
                                </span>

                                {appt.reminder_type && (
                                    <span className={`text-xs px-2 py-0.5 rounded-full font-medium
                                        ${REMINDER_BADGE[appt.reminder_type] || 'bg-gray-100 text-gray-600'}`}>
                                        {appt.reminder_type}
                                    </span>
                                )}

                                {appt.reminded && (
                                    <span className="text-xs text-green-600 font-medium">✓ Reminded</span>
                                )}

                                {/* Edit — only for non-reminded appointments */}
                                {!appt.reminded && (
                                    <button
                                        onClick={() => setEditing(appt)}
                                        className="text-indigo-400 hover:text-indigo-600 transition-colors"
                                        title="Edit appointment"
                                    >
                                        <Pencil size={15} />
                                    </button>
                                )}

                                <button
                                    onClick={() => handleDelete(appt.id)}
                                    className="text-red-400 hover:text-red-600 transition-colors"
                                    title="Delete"
                                >
                                    <Trash2 size={15} />
                                </button>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}
