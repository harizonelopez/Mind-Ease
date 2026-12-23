import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'


function ProtectedRoute({ allowedRoles = [] }) {
    const { user, loading, isAuthenticated } = useAuth()
    const location = useLocation()
    
    if (loading) {
        return (
            <div className="d-flex flex-column justify-content-center align-items-center min-vh-100">
                <div className="spinner-border" role="status"
                    style={{ 
                        color: '#397b72', 
                        width: '3rem', 
                        height: '3rem' 
                    }}>
                    <span className="visually-hidden">
                        Checking authentication...
                    </span>
                </div>

                <p className="mt-3 text-muted">Preparing your MindEase experience...</p>
            </div>
        )
    }
    if (!isAuthenticated) {
        return ( <Navigate to="/login" state={{ from: location }} replace/> )
    }
    if (allowedRoles.length > 0 && !allowedRoles.includes(user?.role)) {
        const dashboardPaths = {
            USER: '/dashboard',
            THERAPIST: '/therapist/dashboard',
            ADMIN: '/admin/dashboard'
        }
        return ( <Navigate to={dashboardPaths[user?.role] || '/'} replace/> )
    }
    return <Outlet/>
}

export default ProtectedRoute
