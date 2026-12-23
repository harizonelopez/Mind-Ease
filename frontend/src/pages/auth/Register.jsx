import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import './Register.css'


function Register() {   
    useEffect(() => {
        document.title = 'Sign Up | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/register.svg'
    }, [])

    const { register } = useAuth()
    const navigate = useNavigate()
    const [formData, setFormData] = useState({
        first_name: '',
        last_name: '',
        email: '',
        phone_number: '',
        password: '',
        password_confirm: '',
    })
    const [showPassword, setShowPassword] = useState(false)
    const [showConfirmPassword, setShowConfirmPassword] = useState(false)
    const [loading, setLoading] = useState(false)
    const [errors, setErrors] = useState({})
    const [generalError, setGeneralError] = useState('')
    const [successMessage, setSuccessMessage] = useState('')

    const handleChange = (event) => {
        const { name, value } = event.target
        setFormData((previousData) => ({
            ...previousData, 
            [name]: value
        }))

        setErrors((previousErrors) => {
            const updatedErrors = { ...previousErrors }

            delete updatedErrors[name]
            if (name === 'password' || name === 'password_confirm') {
                delete updatedErrors.password
                delete updatedErrors.password_confirm
            }
            return updatedErrors
        })

        setGeneralError('')
        setSuccessMessage('')
    }
    const handleSubmit = async (event) => {
        event.preventDefault()
        setErrors({})
        setGeneralError('')
        setSuccessMessage('')

        if (formData.password !== formData.password_confirm) {
            setErrors({
                password_confirm: ["The passwords don't match."],
            })
            return
        }
        setLoading(true)

        try {
            const profile = await register(formData)
            setSuccessMessage('Account created successfully! Redirecting...')

            if (profile.role === 'ADMIN') {
                navigate('/admin/dashboard')
            } else if (profile.role === 'THERAPIST') {
                navigate('/therapist/dashboard')
            } else {
                navigate('/dashboard')
            }
        } catch (error) {
            const responseData = error.response?.data
            if (responseData && typeof responseData === 'object') {
                setErrors(responseData)

                setGeneralError(
                    responseData.detail ||
                    responseData.non_field_errors?.[0] || 'Registration failed. Please correct the errors and try again.'
                )
            } else {
                setGeneralError('Unable to connect to the server. Please try again.')
            }
        } finally {
            setLoading(false)
        }
    }
    const getFieldError = (field) => {
        const error = errors[field]
        if (Array.isArray(error)) {
            return error[0]
        }
        return error || ''
    }

    return (
        <main className="register-page">
            <section className="register-hero">
                <div className="register-hero-content">
                    <div className="register-brand">
                        <i className="bi bi-flower1"></i>
                        <span>MindEase</span>
                    </div>

                    <div className="register-intro">
                        <span className="register-eyebrow">
                            YOUR WELLNESS JOURNEY STARTS HERE
                        </span>
                        <h1>
                            Begin Your <span>Wellness Journey.</span>
                        </h1>
                        <p>Take the first step towards a healthier mind, a calmer life & a better version of yourself.</p>
                    </div>

                    <div className="register-benefits">
                        <div className="register-benefit">
                            <div className="benefit-icon">
                                <i className="bi bi-heart-pulse"></i>
                            </div>
                            <div>
                                <h3>Personalized Support</h3>
                                <p>Tools and resources tailored to your wellness journey.</p>
                            </div>
                        </div>

                        <div className="register-benefit">
                            <div className="benefit-icon">
                                <i className="bi bi-shield-check"></i>
                            </div>
                            <div>
                                <h3>Private & Secure</h3>
                                <p>Your personal wellness journey deserves privacy.</p>
                            </div>
                        </div>

                        <div className="register-benefit">
                            <div className="benefit-icon">
                                <i className="bi bi-people"></i>
                            </div>
                            <div>
                                <h3>Supportive Community</h3>
                                <p>Connect with support and guidance when you need it.</p>
                            </div>
                        </div>
                    </div>

                    <div className="register-quote">
                        <i className="bi bi-quote"></i>
                        <p>Your mental well-being matters. Every small step counts.</p>
                    </div>
                </div>
            </section>

            <section className="register-form-section">
                <div className="register-card">
                    <div className="register-card-heading">
                        <div className="register-heading-icon">
                            <i className="bi bi-person-plus"></i>
                        </div>

                        <div>
                            <span className="register-eyebrow">CREATE AN ACCOUNT</span>
                            <h2>Create Your Account</h2>
                            <p>Enter your details to get started with MindEase.</p>
                        </div>
                    </div>

                    {successMessage && (
                        <div className="alert alert-success" role="alert">
                            <i className="bi bi-check-circle me-2"></i>
                            {successMessage}
                        </div>
                    )}
                    {generalError && (
                        <div className="alert alert-danger" role="alert">
                            <i className="bi bi-exclamation-circle me-2"></i>
                            {generalError}
                        </div>
                    )}

                    <form onSubmit={handleSubmit} noValidate>
                        <div className="row g-3">
                            <div className="col-md-6">
                                <label htmlFor="first_name" className="form-label">First Name</label>
                                <div className="register-input-wrapper">
                                    <i className="bi bi-person"></i>
                                    <input
                                        type="text"
                                        id="first_name"
                                        name="first_name"
                                        className="form-control"
                                        placeholder="Enter first name"
                                        value={formData.first_name}
                                        onChange={handleChange}
                                        autoComplete="given-name"
                                        required/>
                                </div>
                                {getFieldError('first_name') && (
                                    <small className="text-danger">
                                        {getFieldError('first_name')}
                                    </small>
                                )}
                            </div>

                            <div className="col-md-6">
                                <label htmlFor="last_name" className="form-label">Last Name</label>
                                <div className="register-input-wrapper">
                                    <i className="bi bi-person"></i>
                                    <input
                                        type="text"
                                        id="last_name"
                                        name="last_name"
                                        className="form-control"
                                        placeholder="Enter last name"
                                        value={formData.last_name}
                                        onChange={handleChange}
                                        autoComplete="family-name"
                                        required/>
                                </div>
                                {getFieldError('last_name') && (
                                    <small className="text-danger">
                                        {getFieldError('last_name')}
                                    </small>
                                )}
                            </div>

                            <div className="col-12">
                                <label htmlFor="email" className="form-label">Email Address</label>
                                <div className="register-input-wrapper">
                                    <i className="bi bi-envelope"></i>
                                    <input
                                        type="email"
                                        id="email"
                                        name="email"
                                        className="form-control"
                                        placeholder="you@example.com"
                                        value={formData.email}
                                        onChange={handleChange}
                                        autoComplete="email"
                                        required/>
                                </div>
                                {getFieldError('email') && (
                                    <small className="text-danger">
                                        {getFieldError('email')}
                                    </small>
                                )}
                            </div>

                            <div className="col-12">
                                <label htmlFor="phone_number" className="form-label">Phone Number</label>
                                <div className="register-input-wrapper">
                                    <i className="bi bi-telephone"></i>
                                    <input
                                        type="tel"
                                        id="phone_number"
                                        name="phone_number"
                                        className="form-control"
                                        placeholder="Enter 10-digit phone number"
                                        value={formData.phone_number}
                                        maxLength={10}
                                        onChange={handleChange}
                                        autoComplete="tel"/>
                                </div>
                                {getFieldError('phone_number') && (
                                    <small className="text-danger">
                                        {getFieldError('phone_number')}
                                    </small>
                                )}
                            </div>

                            <div className="col-md-6">
                                <label htmlFor="password" className="form-label">Password</label>
                                <div className="register-input-wrapper">
                                    <i className="bi bi-lock"></i>
                                    <input
                                        type={showPassword ? 'text' : 'password'}
                                        id="password"
                                        name="password"
                                        className="form-control"
                                        placeholder="Create a password"
                                        value={formData.password}
                                        onChange={handleChange}
                                        autoComplete="new-password"
                                        required/>
                                    <button
                                        type="button"
                                        className="password-toggle"
                                        onClick={() => setShowPassword(!showPassword)}
                                        aria-label={showPassword ? 'Hide password' : 'Show password'}>
                                        <i className={`bi ${showPassword ? 'bi-eye-slash' : 'bi-eye'}`}></i>
                                    </button>
                                </div>
                                {getFieldError('password') && (
                                    <small className="text-danger">
                                        {getFieldError('password')}
                                    </small>
                                )}
                            </div>

                            <div className="col-md-6">
                                <label htmlFor="password_confirm" className="form-label">Confirm Password</label>
                                <div className="register-input-wrapper">
                                    <i className="bi bi-lock"></i>
                                    <input
                                        type={showConfirmPassword ? 'text' : 'password'}
                                        id="password_confirm"
                                        name="password_confirm"
                                        className="form-control"
                                        placeholder="Confirm password"
                                        value={formData.password_confirm}
                                        onChange={handleChange}
                                        autoComplete="new-password"
                                        required/>
                                    <button
                                        type="button"
                                        className="password-toggle"
                                        onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                                        aria-label={
                                            showConfirmPassword ? 'Hide password' : 'Show password'
                                        }>
                                        <i className={`bi ${showConfirmPassword ? 'bi-eye-slash' : 'bi-eye'}`}></i>
                                    </button>
                                </div>
                                {getFieldError('password_confirm') && (
                                    <small className="text-danger">
                                        {getFieldError('password_confirm')}
                                    </small>
                                )}
                            </div>
                        </div>

                        <div className="register-security-note">
                            <i className="bi bi-shield-lock"></i>
                            <div>
                                <strong>Your security matters</strong>
                                <p>Choose a password that meets the security requirements enforced by our server.</p>
                            </div>
                        </div>

                        <button type="submit" className="register-submit-button" disabled={loading}>
                            {loading ? (
                                    <><span className="spinner-border spinner-border-sm me-2"></span>
                                        Creating account...
                                    </>
                                ) : (
                                    <><i className="bi bi-person-plus me-2"></i>
                                        Create account
                                        <i className="bi bi-arrow-right ms-2"></i>
                                    </>
                                )
                            }
                        </button>
                    </form>

                    <div className="register-signin">
                        Already have an account?
                        <a href="/login">Sign in <i className="bi bi-arrow-right"></i></a>
                    </div>

                    <div className="register-terms">
                        <i className="bi bi-lock"></i>
                        <span>Your information is handled securely and privately.</span>
                    </div>
                </div>
            </section>
        </main>
    )
}

export default Register
