import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import './DashboardNavbar.css'


function DashboardNavbar() {
    const { user, logout } = useAuth()
    const navigate = useNavigate()

    const [profileMenuOpen, setProfileMenuOpen] = useState(false)
    const navbarRef = useRef(null)

    useEffect(() => {
        const handleOutsideClick = (event) => {
            if (navbarRef.current && !navbarRef.current.contains(event.target)) {
                setProfileMenuOpen(false)
            }
        }
        const handleEscape = (event) => {
            if (event.key === 'Escape') {
                setProfileMenuOpen(false)
            }
        }
        document.addEventListener('mousedown', handleOutsideClick)
        document.addEventListener('keydown', handleEscape)

        return () => {
            document.removeEventListener('mousedown', handleOutsideClick)
            document.removeEventListener('keydown', handleEscape)
        }
    }, [])

    const handleLogout = async () => {
        await logout() 
        navigate('/login')
    }
    const toggleProfileMenu = () => {
        setProfileMenuOpen((previous) => !previous)
    }

    return (
        <nav className="dashboard-navbar">
            <Link to="/dashboard" className="dashboard-navbar-brand">
                <span className="dashboard-brand-icon">
                    <i className="bi bi-stars"></i>
                </span>
                <span>MindEase</span>
            </Link>

            <div className="dashboard-navbar-links">
                <NavLink to="/dashboard" className={({ isActive }) => isActive ? 'active' : ''}>
                    <i className="bi bi-grid"></i>
                    Dashboard
                </NavLink>
            </div>

            <div className="dashboard-profile-wrapper" ref={navbarRef}>
                <button type="button"
                    className={`dashboard-account-button ${profileMenuOpen ? 'active' : ''}`}
                    onClick={toggleProfileMenu}
                    aria-expanded={profileMenuOpen}
                    aria-label="Open profile menu">
                
                    <span className="dashboard-account-avatar">
                        {user?.profile_picture ? (
                            <img
                                src={user.profile_picture}
                                alt="Profile"
                                className="dashboard-account-picture"/>
                        ) : (
                            user?.first_name?.charAt(0)?.toUpperCase() || 'U'
                        )}
                    </span>
                    <span>
                        {user?.first_name || 'My Account'}
                    </span>
                    <i className="bi bi-chevron-down"></i>
                </button>

                {profileMenuOpen && (
                    <div className="dashboard-account-menu">
                        <Link to="/profile" onClick={() => setProfileMenuOpen(false)}>
                            {user?.profile_picture ? (
                                <img 
                                    src={user.profile_picture} 
                                    alt="Profile" 
                                    className="navbar-profile-picture"/>                                
                            ) : (
                                <i className="bi bi-person-circle"></i>
                            )}
                            Profile
                        </Link>

                        <button type="button" onClick={handleLogout}>
                            <i className="bi bi-box-arrow-right"></i>
                            Sign Out
                        </button>
                    </div>
                )}
            </div>
        </nav>
    )
}

export default DashboardNavbar
