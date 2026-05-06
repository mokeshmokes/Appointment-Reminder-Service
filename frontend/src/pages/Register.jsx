import { useState } from 'react'
import { createUser } from '../api'
import toast from 'react-hot-toast'
import { UserPlus } from 'lucide-react'

const PREFERENCES = [
    { value: 'email', label: '📧 Email' },
    { value: 'whatsapp', label: '💬 WhatsApp' },
    { value: 'sms', label: '📱 SMS' },
    { value: 'console', label: '🖥️ Console (test)' },
]

const NEEDS_PHONE = new Set(['sms', 'whatsapp'])

export default function Register() {
    const [form, setForm] = useState({
        name: '', email: '', phone: '', preference: 'email',
    })
    const [loading, setLoading] = useState(false)
    const [created, setCreated] = useState(null)

    const handleChange = (e) =>
        setForm((f) => ({ ...f, [e.target.name]: e.target.value }))

    const handleSubmit = async (e) => {
        e.preventDefault()
        setLoading(true)
        try {
            // Only send the relevant contact field to keep the payload clean
            const payload = {
                name: form.name,
                preference: form.preference,
                email: form.preference === 'email' ? form.email : undefined,
                phone: NEEDS_PHONE.has(form.preference) ? form.phone : undefined,
            }
            const { data } = await createUser(payload)
            setCreated(data)
            toast.success(`Welcome, ${data.name}! Your user ID is ${data.id}`)
            setForm({ name: '', email: '', phone: '', preference: 'email' })
        } catch (err) {
            const msg = err.response?.data?.detail || 'Registration failed'
            toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg))
        } finally {
            setLoading(false)
        }
    }

    const needsPhone = NEEDS_PHONE.has(form.preference)
    const needsEmail = form.preference === 'email'

    return (
        <div className="max-w-md mx-auto mt-12 px-4">
            <div className="bg-white rounded-2xl shadow-lg p-8">
                <div className="flex items-center gap-3 mb-6">
                    <div className="bg-blue-100 p-2 rounded-xl">
                        <UserPlus className="text-blue-600" size={24} />
                    </div>
                    <div>
                        <h1 className="text-xl font-bold text-gray-800">Create Account</h1>
                        <p className="text-sm text-gray-500">
                            Register to receive appointment reminders
                        </p>
                    </div>
                </div>

                <form onSubmit={handleSubmit} className="space-y-4">
                    {/* Name */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            Full Name
                        </label>
                        <input
                            name="name"
                            value={form.name}
                            onChange={handleChange}
                            required
                            placeholder="e.g. Mokesh Kumar"
                            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm
                                       focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                    </div>

                    {/* Preference — shown first so the contact fields adapt */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            Reminder Preference
                        </label>
                        <select
                            name="preference"
                            value={form.preference}
                            onChange={handleChange}
                            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm
                                       focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
                        >
                            {PREFERENCES.map((p) => (
                                <option key={p.value} value={p.value}>{p.label}</option>
                            ))}
                        </select>
                    </div>

                    {/* Email — shown when preference is email */}
                    {needsEmail && (
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Email Address
                            </label>
                            <input
                                name="email"
                                type="email"
                                value={form.email}
                                onChange={handleChange}
                                required={needsEmail}
                                placeholder="you@example.com"
                                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm
                                           focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        </div>
                    )}

                    {/* Phone — shown when preference is sms or whatsapp */}
                    {needsPhone && (
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Phone Number
                            </label>
                            <input
                                name="phone"
                                type="tel"
                                value={form.phone}
                                onChange={handleChange}
                                required={needsPhone}
                                placeholder="+919786379774"
                                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm
                                           focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                            <p className="text-xs text-gray-400 mt-1">
                                Include country code, e.g. +91XXXXXXXXXX
                            </p>
                        </div>
                    )}

                    {/* Console preference — no contact needed */}
                    {form.preference === 'console' && (
                        <div className="bg-gray-50 border border-gray-200 rounded-lg px-3 py-2 text-xs text-gray-500">
                            Console mode — reminders are logged to the server terminal only.
                            No email or phone required.
                        </div>
                    )}

                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-300
                                   text-white font-semibold py-2.5 rounded-lg transition-colors text-sm"
                    >
                        {loading ? 'Registering...' : 'Register'}
                    </button>
                </form>

                {created && (
                    <div className="mt-5 bg-green-50 border border-green-200 rounded-lg p-4 text-sm">
                        <p className="font-semibold text-green-700 mb-1">✅ Registered successfully!</p>
                        <p className="text-gray-600">
                            Save your <span className="font-bold">User ID: {created.id}</span> —
                            you'll need it to book appointments.
                        </p>
                        {created.email && (
                            <p className="text-gray-500 text-xs mt-1">Email: {created.email}</p>
                        )}
                        {created.phone && (
                            <p className="text-gray-500 text-xs mt-1">Phone: {created.phone}</p>
                        )}
                    </div>
                )}
            </div>
        </div>
    )
}
