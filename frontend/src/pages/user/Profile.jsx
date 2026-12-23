import { useEffect, useState } from 'react'
import api from '../../api/axios'
import './Profile.css'
import DashboardNavbar from '../../components/DashboardNavbar'


function Profile() {
    const today = new Date().toISOString().split('T')[0]
    const oldestAllowedDate = new Date()
    
    oldestAllowedDate.setFullYear(oldestAllowedDate.getFullYear() - 120)
    const minimumDate = oldestAllowedDate.toISOString().split('T')[0]

    const [profile, setProfile] = useState({
        first_name: '',
        last_name: '',
        email: '',
        phone_number: '',
        date_of_birth: '',
        bio: '',
        role: '',
        profile_picture: null
    })
    const [selectedPicture, setSelectedPicture] = useState(null)
    const [loading, setLoading] = useState(true)
    const [saving, setSaving] = useState(false)
    const [changingPassword, setChangingPassword] = useState(false)
    const [editing, setEditing] = useState(false)
    const [message, setMessage] = useState('')
    const [error, setError] = useState('')
    const [passwordMessage, setPasswordMessage] = useState('')
    const [passwordError, setPasswordError] = useState('')
    const [passwordData, setPasswordData] = useState({
        current_password: '',
        new_password: '',
        password_confirm: ''
    })

    useEffect(() => {
        document.title = 'My Profile | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/profile.svg'
        fetchProfile()
    }, [])

    const fetchProfile = async () => {
        try {
            const response = await api.get('/api/auth/profile/')
            setProfile(response.data)
        } catch (err) {
            setError('Unable to load your profile. Please try again.')
        } finally {
            setLoading(false)
        }
    }

    const handleProfileChange = (e) => {
        const { name, value } = e.target
        setProfile((previous) => ({
            ...previous, [name]: value,
        }))
    }

    const handleProfilePictureChange = (e) => {
        const file = e.target.files[0]
        setSelectedPicture(file || null)
    }

    const handleProfileSubmit = async (e) => {
        e.preventDefault()

        setSaving(true)
        setMessage('')
        setError('')

        try {
            const formData = new FormData()

            formData.append('first_name', profile.first_name)
            formData.append('last_name', profile.last_name)
            formData.append('phone_number', profile.phone_number || '')
            formData.append('date_of_birth', profile.date_of_birth || '')
            formData.append('bio', profile.bio || '')

            if (selectedPicture) {
                formData.append('profile_picture', selectedPicture)
            }

            const response = await api.patch(
                '/api/auth/profile/', formData
            )

            setProfile(response.data)
            setSelectedPicture(null)
            setEditing(false)
            setMessage('Profile updated successfully.')
        } catch (err) {
            const data = err.response?.data

            if (data && typeof data === 'object') {
                const firstError = Object.values(data).flat()[0]
                setError(firstError || 'Unable to update your profile.')
            } else {
                setError('Unable to update profile. Please try again.')
            }            
        } finally {
            setSaving(false)
        }
    }

    const handlePasswordChange = (e) => {
        const { name, value } = e.target
        setPasswordData((previous) => ({
            ...previous, [name]: value,
        }))
    }

    const handlePasswordSubmit = async (e) => {
        e.preventDefault()

        setChangingPassword(true)
        setPasswordMessage('')
        setPasswordError('')

        try {
            const response = await api.post(
                '/api/auth/change-password/', passwordData
            )
            setPasswordMessage(
                response.data.detail || 'Password changed successfully.'
            )

            setPasswordData({
                current_password: '',
                new_password: '',
                password_confirm: ''
            })
        } catch (err) {
            const data = err.response?.data
            if (data && typeof data === 'object') {
                const firstError = Object.values(data).flat()[0]
                setPasswordError(
                    firstError || 'Unable to change your password.'
                )
            } else {
                setPasswordError('Unable to change your password. Please try again.')
            }
        } finally {
            setChangingPassword(false)
        }
    }

    if (loading) {
        return (
            <div className="profile-loading">
                <i className="bi bi-arrow-repeat"></i>
                <p>Loading your profile...</p>
            </div>
        )
    }

    const profilePictureUrl = selectedPicture
        ? URL.createObjectURL(selectedPicture)
        : profile.profile_picture

    return (
        <main className="profile-page">
            <DashboardNavbar/>
                        
            <div className="profile-container">
                <header className="profile-page-header">
                    <div>
                        <span className="profile-eyebrow">
                            YOUR ACCOUNT
                        </span>
                        <h1>My Profile</h1>
                        <p>Manage your personal information & keep your account secure.</p>
                    </div>

                    <div className="profile-header-icon">
                        <i className="bi bi-person-circle"></i>
                    </div>
                </header>

                {message && (
                    <div className="profile-alert profile-alert-success">
                        <i className="bi bi-check-circle-fill"></i>
                        {message}
                    </div>
                )}

                {error && (
                    <div className="profile-alert profile-alert-error">
                        <i className="bi bi-exclamation-circle-fill"></i>
                        {error}
                    </div>
                )}

                <section className="profile-overview-card">
                    <div className="profile-avatar">
                        {profilePictureUrl ? (
                            <img src={profilePictureUrl} alt="Profile"/>
                        ) : (
                            <i className="bi bi-person-fill"></i>
                        )}
                    </div>

                    <div className="profile-overview-details">
                        <h2>
                            {profile.first_name} {profile.last_name}
                        </h2>
                        <p>{profile.email}</p>
                        <span className="profile-role">{profile.role}</span>
                    </div>

                    <button type="button" className="profile-edit-button" onClick={() => setEditing(!editing)}>                    
                        <i className={`bi ${editing ? 'bi-x-lg' : 'bi-pencil-square'}`}></i>
                        {editing ? 'Cancel Editing' : 'Edit Profile'}
                    </button>
                </section>

                <section className="profile-section">
                    <div className="profile-section-heading">
                        <div className="profile-section-icon personal-icon">
                            <i className="bi bi-person-lines-fill"></i>
                        </div>
                        <div>
                            <h2>Personal Information</h2>
                            <p>Update your personal details.</p>
                        </div>
                    </div>

                    <form onSubmit={handleProfileSubmit}>
                        <div className="profile-form-grid">
                            <div className="profile-field">
                                <label>First Name</label>
                                <input
                                    type="text"
                                    name="first_name"
                                    value={profile.first_name}
                                    onChange={handleProfileChange}
                                    disabled={!editing}
                                    required/>                                
                            </div>

                            <div className="profile-field">
                                <label>Last Name</label>
                                <input
                                    type="text"
                                    name="last_name"
                                    value={profile.last_name}
                                    onChange={handleProfileChange}
                                    disabled={!editing}
                                    required/>                                
                            </div>

                            <div className="profile-field">
                                <label>Email Address</label>
                                <input 
                                    type="email" 
                                    value={profile.email} 
                                    disabled/>
                                <small>Email address cannot be changed here.</small>
                            </div>

                            <div className="profile-field">
                                <label>Phone Number</label>
                                <input
                                    type="tel"
                                    name="phone_number"
                                    value={profile.phone_number || ''}
                                    onChange={handleProfileChange}
                                    disabled={!editing}
                                    maxLength={10}/>                                
                            </div>

                            <div className="profile-field">
                                <label>Date of Birth</label>
                                <input
                                    type="date"
                                    name="date_of_birth"
                                    value={profile.date_of_birth || ''}
                                    onChange={handleProfileChange}
                                    disabled={!editing}
                                    max={today}
                                    min={minimumDate}/>
                            </div>

                            <div className="profile-field profile-picture-field">
                                <label>Profile Picture</label>
                                <input
                                    type="file"
                                    accept="image/*"
                                    onChange={handleProfilePictureChange}
                                    disabled={!editing}/>
                            </div>

                            <div className="profile-field profile-bio-field">
                                <label>About Me</label>
                                <textarea
                                    name="bio"
                                    value={profile.bio || ''}
                                    onChange={handleProfileChange}
                                    disabled={!editing}
                                    rows="4"
                                    placeholder="Tell us a little about yourself..."/>
                            </div>
                        </div>

                        {editing && (
                            <div className="profile-form-actions">
                                <button type="submit" disabled={saving}>                                
                                    <i className="bi bi-check2-circle"></i>
                                    {saving ? 'Saving...' : 'Save Changes'}
                                </button>
                            </div>
                        )}
                    </form>
                </section>

                <section className="profile-section security-section">
                    <div className="profile-section-heading">
                        <div className="profile-section-icon security-icon">
                            <i className="bi bi-shield-lock-fill"></i>
                        </div>
                        <div>
                            <h2>Security Settings</h2>
                            <p>Keep your account protected with a strong password.</p>
                        </div>
                    </div>

                    {passwordMessage && (
                        <div className="profile-alert profile-alert-success">
                            <i className="bi bi-check-circle-fill"></i>
                            {passwordMessage}
                        </div>
                    )}

                    {passwordError && (
                        <div className="profile-alert profile-alert-error">
                            <i className="bi bi-exclamation-circle-fill"></i>
                            {passwordError}
                        </div>
                    )}

                    <form onSubmit={handlePasswordSubmit}>
                        <div className="profile-form-grid">
                            <div className="profile-field">
                                <label>Current Password</label>
                                <input
                                    type="password"
                                    name="current_password"
                                    value={passwordData.current_password}
                                    onChange={handlePasswordChange}
                                    required/>
                            </div>

                            <div className="profile-field">
                                <label>New Password</label>
                                <input
                                    type="password"
                                    name="new_password"
                                    value={passwordData.new_password}
                                    onChange={handlePasswordChange}
                                    required/>
                            </div>

                            <div className="profile-field">
                                <label>Confirm New Password</label>
                                <input
                                    type="password"
                                    name="password_confirm"
                                    value={passwordData.password_confirm}
                                    onChange={handlePasswordChange}
                                    required/>
                            </div>
                        </div>

                        <div className="profile-form-actions">
                            <button type="submit" disabled={changingPassword}>
                                <i className="bi bi-shield-check"></i>
                                {changingPassword ? 'Updating Password...' : 'Update Password'}
                            </button>
                        </div>
                    </form>
                </section>
            </div>
        </main>
    )
}

export default Profile
