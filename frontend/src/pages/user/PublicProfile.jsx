import { useEffect, useState } from 'react'
import { Link, useParams, useLocation } from 'react-router-dom'
import api from '../../api/axios'
import './PublicProfile.css'


function PublicProfile() {
    const location = useLocation()
    const returnTo = location.state?.from || '/community'

    const { userId } = useParams()
    const [profile, setProfile] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        document.title = 'Community Member Profile | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/profile.svg'

        const fetchPublicProfile = async () => {
            try {
                setLoading(true)
                setError('')

                const response = await api.get(`/api/auth/profile/${userId}/`)
                setProfile(response.data)
            } catch (err) {
                setError(
                    err.response?.status === 404
                        ? 'This community member could not be found.'
                        : 'Unable to load this profile. Please try again.'
                )
            } finally {
                setLoading(false)
            }
        }

        fetchPublicProfile()
    }, [userId])

    if (loading) {
        return (
            <main className="public-profile-page">
                <p>Loading profile...</p>
            </main>
        )
    }

    if (error) {
        return (
            <main className="public-profile-page">
                <p>{error}</p>
                <Link to={returnTo}>Back to community</Link>
            </main>
        )
    }

    if (!profile) return null

    const fullName = `${profile.first_name || ''} ${profile.last_name || ''}`.trim()
    const interests = profile.interests
        ? profile.interests.split(',').map(item => item.trim()).filter(Boolean)
        : []

    const joinedDate = profile.created_at
        ? new Date(profile.created_at).toLocaleDateString(undefined, {
            month: 'long',
            year: 'numeric'
        })
        : 'Unknown'

    return (
        <main className="public-profile-page">
            <div className="public-profile-container">
                <div className="public-profile-page-heading">
                    <span>COMMUNITY USER PROFILE</span>
                    <h1>Community Member Profile</h1>
                    <p>Get to know other members of your support community.</p>
                </div>
                <Link to={returnTo} className="public-profile-back">
                    <i className="bi bi-arrow-left"></i>
                    Back
                </Link>

                <section className="public-profile-card">
                    <div className="public-profile-cover">
                        <div className="public-profile-avatar">
                            {profile.profile_picture ? (
                                <img src={profile.profile_picture} alt={fullName || 'Community member'}/>
                            ) : (
                                <i className="bi bi-person-circle"></i>
                            )}
                        </div>
                    </div>

                    <div className="public-profile-header">
                        <div>
                            <h1>{fullName || 'Community member'}</h1>
                            <span className="public-profile-role">
                                {profile.role}
                            </span>
                        </div>

                        <p className="public-profile-joined">
                            <i className="bi bi-calendar3"></i>
                            Member since {joinedDate}
                        </p>
                    </div>

                    <section className="public-profile-section">
                        <h2><i className="bi bi-person-lines-fill"></i> About</h2>
                        <p>{profile.bio || 'This member has not added a biography yet.'}</p>
                    </section>

                    <section className="public-profile-section">
                        <h2><i className="bi bi-info-circle"></i> Personal details</h2>

                        <div className="public-profile-details">
                            <div>
                                <i className="bi bi-geo-alt"></i>
                                <div>
                                    <span>Location</span>
                                    <p>{profile.location || 'Not specified'}</p>
                                </div>
                            </div>

                            <div>
                                <i className="bi bi-calendar-check"></i>
                                <div>
                                    <span>Community member</span>
                                    <p>Since {joinedDate}</p>
                                </div>
                            </div>
                        </div>

                        {interests.length > 0 && (
                            <div className="public-profile-interests">
                                <h3>Interests</h3>
                                <div className="public-profile-interest-list">
                                    {interests.map((interest, index) => (
                                        <span key={index}>{interest}</span>
                                    ))}
                                </div>
                            </div>
                        )}
                    </section>

                    <section className="public-profile-section">
                        <h2><i className="bi bi-bar-chart"></i> Community activity</h2>

                        <div className="public-profile-stats">
                            <div>
                                <strong>{profile.posts_count ?? 0}</strong>
                                <span>Posts shared</span>
                            </div>

                            <div>
                                <strong>{profile.comments_count ?? 0}</strong>
                                <span>Comments</span>
                            </div>

                            <div>
                                <strong>{profile.groups_joined_count ?? 0}</strong>
                                <span>Groups joined</span>
                            </div>

                            <div>
                                <strong>{profile.groups_created_count ?? 0}</strong>
                                <span>Groups created</span>
                            </div>
                        </div>
                    </section>

                    <section className="public-profile-section">
                        <h2><i className="bi bi-people"></i> Public support groups</h2>

                        {profile.groups?.length > 0 ? (
                            <div className="public-profile-groups">
                                {profile.groups.map(group => (
                                    <article key={group.id}>
                                        <h3>{group.name}</h3>
                                        <p>{group.description}</p>
                                        <span>
                                            {group.is_creator
                                                ? 'Group creator'
                                                : group.role === 'MODERATOR'
                                                    ? 'Moderator'
                                                    : 'Member'}
                                        </span>
                                    </article>
                                ))}
                            </div>
                        ) : (
                            <p>This member has not joined any public groups yet.</p>
                        )}
                    </section>

                    <section className="public-profile-section">
                        <h2><i className="bi bi-chat-square-text"></i> Recent community posts</h2>

                        {profile.recent_posts?.length > 0 ? (
                            <div className="public-profile-posts">
                                {profile.recent_posts.map(post => (
                                    <article key={post.id}>
                                        <div className="public-profile-post-heading">
                                            <h3>{post.group_name}</h3>
                                            <span>
                                                {new Date(post.created_at).toLocaleDateString()}
                                            </span>
                                        </div>

                                        <p>{post.content}</p>
                                    </article>
                                ))}
                            </div>
                        ) : (
                            <p>This member has not shared any public posts yet.</p>
                        )}
                    </section>
                </section>
            </div>
        </main>
    )
}

export default PublicProfile
