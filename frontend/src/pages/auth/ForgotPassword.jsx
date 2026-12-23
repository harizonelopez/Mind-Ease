import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../../api/axios'
import './ForgotPassword.css'

function ForgotPassword() {
    const [formData, setFormData] = useState({
        email: '',
        new_password: '',
        password_confirm: ''
    })

    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const [success, setSuccess] = useState('')
    const [fieldErrors, setFieldErrors] = useState({})

    const handleChange = (event) => {
        const { name, value } = event.target
        setFormData((previous) => ({
            ...previous, [name]: value
        }))
        setFieldErrors((previous) => ({
            ...previous, [name]: ''
        }))
        setError('')
        setSuccess('')
    }

    const handleSubmit = async (event) => {
        event.preventDefault()

        setLoading(true)
        setError('')
        setSuccess('')
        setFieldErrors({})

        try {
            const response = await api.post('/api/auth/password-reset/', formData)
            setSuccess(response.data.detail)
            setFormData({
                email: '',
                new_password: '',
                password_confirm: ''
            })
        } catch (err) {
            const responseData = err.response?.data
            if (responseData) {
                setFieldErrors(responseData)
                setError(
                    responseData.detail || 'We could not reset your password. Please check your details.'
                )
            } else {
                setError('Unable to connect to the server. Please try again.')
            }
        } finally {
            setLoading(false)
        }
    }

    const getFieldError = (field) => {
        const value = fieldErrors[field]
        if (!value) 
            return null
        return Array.isArray(value) ? value[0] : value
    }

    useEffect(() => {
        document.title = 'Regain Password | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/forgot-password.svg'
    }, [])

    return (
        <div className="forgot-password-page">
            <div className="forgot-password-hero">                                
                <div className="forgot-password-hero-content">
                    <div className="forgot-password-icon">
                        <i className="bi bi-shield-lock-fill"></i>
                    </div>

                    <span className="forgot-password-eyebrow">
                        MINDEASE ACCOUNT SECURITY
                    </span>
                    <h1>Regain Access. Stay Connected to Your Wellness Journey.</h1>
                    <p>
                        Your account gives you access to your personal wellness space.
                        Reset your credentials & continue tracking your progress,
                        reflecting through your journal & connecting with your community.
                    </p>

                    <div className="forgot-password-features">
                        <div className="forgot-password-feature">
                            <i className="bi bi-shield-check"></i>
                            <div>
                                <h4>Account Protection</h4>
                                <span>Choose a strong, private password.</span>
                            </div>
                        </div>

                        <div className="forgot-password-feature">
                            <i className="bi bi-key-fill"></i>
                            <div>
                                <h4>Credential Recovery</h4>
                                <span>Restore access using your registered email.</span>
                            </div>
                        </div>

                        <div className="forgot-password-feature">
                            <i className="bi bi-heart-pulse-fill"></i>
                            <div>
                                <h4>Your Wellness Continues</h4>
                                <span>Your personal journey remains important.</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div className="forgot-password-content">
                <div className="forgot-password-card">
                    <div className="forgot-password-heading">
                        <div className="forgot-password-heading-icon">
                            <i className="bi bi-shield-lock"></i>
                        </div>

                        <div>
                            <span className="register-eyebrow">ACCOUNT RECOVERY</span>
                            <h2>Reset Your Password</h2>
                            <p>Enter your registered email and choose a new password to regain access to Mind Ease account.</p>
                        </div>
                    </div>

                    {error && (
                        <div className="forgot-password-alert error">
                            <i className="bi bi-exclamation-circle-fill"></i>
                            <span>{error}</span>
                        </div>
                    )}
                    {success && (
                        <div className="forgot-password-alert success">
                            <i className="bi bi-check-circle-fill"></i>
                            <span>{success}</span>
                        </div>
                    )}

                    <form onSubmit={handleSubmit}>
                        <div className="forgot-password-form-group">
                            <label htmlFor="email">Email Address</label>
                            <div className="forgot-password-input">
                                <i className="bi bi-envelope"></i>
                                <input
                                    type="email"
                                    id="email"
                                    name="email"
                                    placeholder="Enter your registered email"
                                    value={formData.email}
                                    onChange={handleChange}
                                    required/>                                
                            </div>

                            {getFieldError('email') && (
                                <small className="forgot-password-field-error">
                                    {getFieldError('email')}
                                </small>
                            )}
                        </div>

                        <div className="forgot-password-form-group">
                            <label htmlFor="new_password">New Password</label>
                            <div className="forgot-password-input">
                                <i className="bi bi-lock"></i>
                                <input
                                    type="password"
                                    id="new_password"
                                    name="new_password"
                                    placeholder="Enter your new password"
                                    value={formData.new_password}
                                    onChange={handleChange}
                                    required/>                                
                            </div>

                            {getFieldError('new_password') && (
                                <small className="forgot-password-field-error">
                                    {getFieldError('new_password')}
                                </small>
                            )}
                        </div>

                        <div className="forgot-password-form-group">
                            <label htmlFor="password_confirm">Confirm New Password</label>
                            <div className="forgot-password-input">
                                <i className="bi bi-lock-fill"></i>
                                <input
                                    type="password"
                                    id="password_confirm"
                                    name="password_confirm"
                                    placeholder="Confirm your new password"
                                    value={formData.password_confirm}
                                    onChange={handleChange}
                                    required/>                                
                            </div>

                            {getFieldError('password_confirm') && (
                                <small className="forgot-password-field-error">
                                    {getFieldError('password_confirm')}
                                </small>
                            )}
                        </div>

                        <button type="submit" className="forgot-password-submit" disabled={loading}>                        
                            {loading ? 'Resetting Password...' : 'Reset Password'}
                            {!loading && (
                                <i className="bi bi-arrow-right"></i>
                            )}
                        </button>
                    </form>

                    <div className="forgot-password-back">
                        <Link to="/login">
                            <span>Remember your password?</span>
                            <strong>Back to Login</strong>
                            <i className="bi bi-arrow-right"></i>
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default ForgotPassword
