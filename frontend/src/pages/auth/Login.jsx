import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import './Login.css'


function Login() {
    const { login } = useAuth()
    const navigate = useNavigate()
    const [formData, setFormData] = useState({
        email: '',
        password: ''
    })

    const [showPassword, setShowPassword] = useState(false)
    const [loading, setLoading] = useState(false)
    const [errors, setErrors] = useState({})
    const [generalError, setGeneralError] = useState('')

    const handleChange = (event) => {
        const { name, value } = event.target
        setFormData((previousData) => ({
            ...previousData, 
            [name]: value
        }))

        setErrors((previousErrors) => {
            const updatedErrors = { ...previousErrors }
            delete updatedErrors[name]
            return updatedErrors
        })
        setGeneralError('')
    }

    const handleSubmit = async (event) => {
        event.preventDefault()

        setErrors({})
        setGeneralError('')
        setLoading(true)

        try {
            const profile = await login(formData)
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
                    responseData.non_field_errors?.[0] || 'Login failed. Please check your credentials.'
                )
            } else {
                setGeneralError('Unable to connect to the server. Please try again.')
            }
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        document.title = 'Login | MindEase'
        
        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/login.svg'
    }, [])

    return (
        <main className="login-page">
            <section className="login-hero">
                <Link to="/" className="login-hero-brand">
                    <i className="bi bi-heart-pulse-fill"></i>
                    <span>MindEase</span>
                </Link>

                <div className="login-hero-content">
                    <span className="login-hero-eyebrow">
                        A LITTLE SPACE FOR YOU
                    </span>
                    <h1>Your mind deserves <br/><span>a softer place.</span></h1>
                    <p>
                        Life can be overwhelming sometimes. Take a breath.
                        Leave the pressure at the door & give yourself permission to slow down. 
                        We're here to help you find balance, one day at a time.
                    </p>
                </div>

                <div className="login-hero-quote">
                    <i className="bi bi-sunrise-fill"></i>
                    <p>
                        You don't need to have everything figured out today.
                        Showing up for yourself is already a beautiful beginning.
                    </p>
                    <span>ONE BREATH. ONE DAY. ONE STEP.</span>
                </div>
            </section>

            <section className="login-content">
                <div className="login-card">
                    <Link to="/" className="login-brand">
                        <i className="bi bi-heart-pulse-fill"></i>
                        <span>MindEase</span>
                    </Link>

                    <div className="login-heading">
                        <span className="login-eyebrow">
                            WELCOME BACK
                        </span>
                        <h1>Good to see you again.</h1>
                        <p>Sign in to continue your mental wellness journey.</p>
                    </div>

                    {generalError && (
                        <div className="login-alert" role="alert">
                            <i className="bi bi-exclamation-circle-fill"></i>
                            <span>{generalError}</span>
                        </div>
                    )}

                    <form onSubmit={handleSubmit}>
                        <div className="login-form-group">
                            <label htmlFor="email">Email address</label>
                            <div className="login-input-wrapper">
                                <i className="bi bi-envelope"></i>
                                <input
                                    type="email"
                                    id="email"
                                    name="email"
                                    placeholder="you@example.com"
                                    value={formData.email}
                                    onChange={handleChange}
                                    required/>
                            </div>

                            {errors.email && (
                                <small className="login-field-error">
                                    {errors.email[0]}
                                </small>
                            )}
                        </div>

                        <div className="login-form-group">
                            <label htmlFor="password">Password</label>
                            <div className="login-input-wrapper">
                                <i className="bi bi-lock"></i>
                                <input
                                    type={showPassword ? 'text' : 'password'}
                                    id="password"
                                    name="password"
                                    placeholder="Enter password"
                                    value={formData.password}
                                    onChange={handleChange}
                                    required/>
                                <button type="button" className="login-password-toggle"
                                    onClick={() => setShowPassword(!showPassword)}
                                    aria-label={showPassword ? 'Hide password' : 'Show password'}>
                                                                        
                                    <i className={`bi ${showPassword ? 'bi-eye-slash' : 'bi-eye'}`}></i>
                                </button>
                            </div>

                            {errors.password && (
                                <small className="login-field-error">
                                    {errors.password[0]}
                                </small>
                            )}
                        </div>
                        <div className="login-forgot-password">
                            <Link to="/forgot-password">
                                <i className="bi bi-key"></i>
                                Forgot Password?
                            </Link>
                        </div>

                        <button type="submit" className="login-submit" disabled={loading}>
                            {loading ? (
                                <><span className="spinner-border spinner-border-sm"></span>
                                    Signing in...
                                </>
                            ) : (
                                <>Sign In
                                    <i className="bi bi-arrow-right"></i>
                                </>
                            )}
                        </button>
                    </form>

                    <div className="login-divider">
                        <span>YOUR WELLNESS MATTERS</span>
                    </div>

                    <p className="login-register-link">
                        Don't have an account? <Link to="/register">Create one</Link>
                    </p>
                    <p className="login-privacy">
                        <i className="bi bi-shield-lock-fill"></i>
                        Your personal information is protected.
                    </p>
                </div>
            </section>
        </main>
    )
}

export default Login
