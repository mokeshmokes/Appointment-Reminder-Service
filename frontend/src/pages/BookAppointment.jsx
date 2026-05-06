import { useState } from 'react'
import { createAppointment } from '../api'
import toast from 'react-hot-toast'
import { CalendarPlus } from 'lucide-react'

// Returns a datetime-local string set to `minutesFromNow` minutes in the future,
// expressed in the user's LOCAL timezone (what datetime-local expects).
function defaultDateTime(minutesFromNow = 70) {
    const d = new Date(Date.now() + minutesFromNow * 60 * 1000)
    // Shift by timezone offset so the value matches local clock, not UTC clock
    const localMs = d.getTime() - d.getTimezoneOffset() * 60_000
    return new Date(localMs).toISOString().slice(0, 16)
}

export default function BookAppointment() {
    const [form, setForm] = useState({
        user_id: '',
        appointment_time: defaultDateTime(),
        status: 'scheduled',
    })
    const [loading, setLoading] = useState(false)
    const [created, setCreated] = useState(null)

    const handleChange = (e) =>
        setForm((f) => ({ ...f, [e.target.name]: e.target.value }))

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true)
        try {
            // Convert local datetime-local value to ISO string (UTC)
            const isoTime = new Date(form.appointment_time).toISOString()
            const { data } = await createAppointment({
                ...form,
                user_id: parseInt(form.user_id),
                appointment_time: isoTime,
            })
            setCreated(data)
            toast.success(`Appointment #${data.id} booked!`)
        } catch (err) {
            const msg = err.response?.data?.detail || 'Booking failed'
            toast.error(msg)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="max-w-md mx-auto mt-12 px-4">
            <div className="bg-white rounded-2xl shadow-lg p-8">
                <div className="flex items-center gap-3 mb-6">
                    <div className="bg-indigo-100 p-2 rounded-xl">
                        <CalendarPlus className="text-indigo-600" size={24} />
                    </div>
                    <div>
                        <h1 className="text-xl font-bold text-gray-800">Book Appointment</h1>
                        <p className="text-sm text-gray-500">
                            You'll receive a reminder 60 minutes before
                        </p>
                    </div>
                </div>

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            Your User ID
                        </label>
                        <input
                            name="user_id"
                            type="number"
                            value={form.user_id}
                            onChange={handleChange}
                            required
                            min="1"
                            placeholder="Enter your User ID from registration"
                            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm
                         focus:outline-none focus:ring-2 focus:ring-indigo-500"
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            Appointment Date & Time
                        </label>
                        <input
                            name="appointment_time"
                            type="datetime-local"
                            value={form.appointment_time}
                            onChange={handleChange}
                            required
                            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm
                         focus:outline-none focus:ring-2 focus:ring-indigo-500"
                        />
                        <p className="text-xs text-gray-400 mt-1">
                            Select your local time — it's automatically converted to UTC.
                            Set at least 61 minutes in the future to receive a reminder.
                        </p>
                    </div>

                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-300
                       text-white font-semibold py-2.5 rounded-lg transition-colors text-sm"
                    >
                        {loading ? 'Booking...' : 'Book Appointment'}
                    </button>
                </form>

                {created && (
                    <div className="mt-5 bg-indigo-50 border border-indigo-200 rounded-lg p-4 text-sm space-y-1">
                        <p className="font-semibold text-indigo-700">✅ Appointment booked!</p>
                        <p className="text-gray-600">ID: <span className="font-bold">{created.id}</span></p>
                        <p className="text-gray-600">
                            {/* Append 'Z' — API returns naive UTC, browser needs the suffix
                                to treat it as UTC before converting to local time */}
                            Time: {new Date(created.appointment_time + 'Z').toLocaleString()}
                        </p>
                        <p className="text-gray-600">Status: {created.status}</p>
                    </div>
                )}
            </div>
        </div>
    )
}
