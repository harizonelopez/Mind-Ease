import { useState, useEffect } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import DashboardNavbar from '../../components/DashboardNavbar'
import api from '../../api/axios'
import './CreateGroup.css'


function CreateGroup() {
    const navigate = useNavigate()
    const [formData, setFormData] = useState({
        name: '',
        description: '',
        is_private: false
    })
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const handleChange = (e) => {
        const { name, value } = e.target

        setFormData((prev) => ({
            ...prev,
            [name]: value
        }))
    }
    const handleVisibilityChange = (isPrivate) => {
        setFormData((prev) => ({
            ...prev,
            is_private: isPrivate
        }))
    }
    const handleSubmit = async (e) => {
        e.preventDefault()
        setError('')
        if (!formData.name.trim()) {
            setError('Please enter a group name.')
            return
        }
        if (!formData.description.trim()) {
            setError('Please provide a group description.')
            return
        }
        try {
            setLoading(true)

            await api.post('/api/community/groups/', {
                name: formData.name.trim(),
                description: formData.description.trim(),
                is_private: formData.is_private
            })

            navigate('/community')
        } catch (err) {
            const responseData = err.response?.data

            if (responseData) {
                const firstError = Object.values(responseData).flat()[0]
                setError(
                    typeof firstError === 'string'
                        ? firstError
                        : 'Unable to create your group. Please try again.'
                )
            } else {
                setError('Something went wrong. Please try again.')
            }
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        document.title = 'Create a Group | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/create-group.svg'
    }, [])

    return (
        <>
            <DashboardNavbar/>
            <main className="create-group-page">
                <div className="create-group-container">
                    <Link to="/community" className="create-group-back">
                        <i className="bi bi-arrow-left"></i>
                        Back to Community
                    </Link>

                    <header className="create-group-header">
                        <span className="create-group-eyebrow">BUILD YOUR COMMUNITY</span>
                        <h1>Create a Support Group</h1>
                        <p>Create a welcoming space where people can connect, share experiences & support one another.</p>
                    </header>

                    <form className="create-group-form" onSubmit={handleSubmit}>
                        {error && (
                            <div className="create-group-error">
                                <i className="bi bi-exclamation-circle"></i>
                                {error}
                            </div>
                        )}
                        <div className="create-group-field">
                            <label htmlFor="group-name">Group Name</label>
                            <input
                                id="group-name"
                                type="text"
                                name="name"
                                value={formData.name}
                                onChange={handleChange}
                                placeholder="e.g. Managing Anxiety Together"
                                maxLength={100}
                                required/>
                            
                            <small>Choose a name that clearly describes your group.</small>
                        </div>

                        <div className="create-group-field">
                            <label htmlFor="group-description">Group Description</label>
                            <textarea
                                id="group-description"
                                name="description"
                                value={formData.description}
                                onChange={handleChange}
                                placeholder="Tell people what this group is about, who it is for and how members can support one another..."
                                rows={5}
                                required/>
                            
                            <small>Help potential members understand the purpose of your group.</small>
                        </div>

                        <div className="create-group-visibility">
                            <div className="create-group-visibility-heading">
                                <h3>Group Visibility</h3>
                                <p>Choose who can join your group.</p>
                            </div>

                            <button 
                                type="button" 
                                className={`visibility-option ${!formData.is_private ? 'selected' : ''}`} 
                                onClick={() => handleVisibilityChange(false)}>
                                
                                <span className="visibility-icon public-icon">
                                    <i className="bi bi-globe2"></i>
                                </span>

                                <span className="visibility-details">
                                    <strong>Public Group</strong>
                                    <small>Anyone can discover and join this group.</small>
                                </span>

                                <i className={`bi ${!formData.is_private ? 'bi-check-circle-fill' : 'bi-circle'}`}></i>
                            </button>

                            <button
                                type="button"
                                className={`visibility-option ${formData.is_private ? 'selected' : ''}`}
                                onClick={() => handleVisibilityChange(true)}>
                            
                                <span className="visibility-icon private-icon">
                                    <i className="bi bi-lock-fill"></i>
                                </span>
                                <span className="visibility-details">
                                    <strong>Private Group</strong>
                                    <small>People must request membership and wait for approval.</small>
                                </span>

                                <i className={`bi ${formData.is_private ? 'bi-check-circle-fill' : 'bi-circle'}`}></i>
                            </button>
                        </div>

                        <div className="create-group-note">
                            <i className="bi bi-shield-check"></i>
                            <p>As the creator, you'll automatically become the group's moderator and first member.</p>
                        </div>

                        <div className="create-group-actions">
                            <Link to="/community" className="create-group-cancel">Cancel</Link>
                            <button type="submit" className="create-group-submit" disabled={loading}>                            
                                {loading ? (
                                    <>
                                        <span className="create-group-spinner"></span>
                                        Creating...
                                    </>
                                ) : (
                                    <>
                                        Create group
                                        <i className="bi bi-arrow-right"></i>
                                    </>
                                )}
                            </button>
                        </div>
                    </form>
                </div>
            </main>
        </>
    )
}

export default CreateGroup
