import { NavLink } from 'react-router-dom'
import { CalendarDays } from 'lucide-react'

const links = [
    { to: '/', label: 'Register' },
    { to: '/appointments', label: 'Book' },
    { to: '/dashboard', label: 'My Appointments' },
    { to: '/admin', label: 'Admin' },
]

export default function Navbar() {
    return (
        <nav className="bg-blue-600 text-white shadow-md">
            <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
                <div className="flex items-center gap-2 font-bold text-lg">
                    <CalendarDays size={22} />
                    <span>AppointmentPro</span>
                </div>
                <div className="flex gap-1">
                    {links.map(({ to, label }) => (
                        <NavLink
                            key={to}
                            to={to}
                            className={({ isActive }) =>
                                `px-3 py-1.5 rounded text-sm font-medium transition-colors ${isActive
                                    ? 'bg-white text-blue-600'
                                    : 'hover:bg-blue-500'
                                }`
                            }
                        >
                            {label}
                        </NavLink>
                    ))}
                </div>
            </div>
        </nav>
    )
}
