import { Navigate } from 'react-router-dom'
import { isAdminAuthenticated } from '../utils/auth'

/**
 * Protected Route component for admin-only pages.
 * Redirects to admin login if not authenticated.
 */
export default function ProtectedRoute({ children }) {
    if (!isAdminAuthenticated()) {
        return <Navigate to="/admin-login" replace />
    }

    return children
}