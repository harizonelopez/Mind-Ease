import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import api from '../../api/axios'
import DashboardNavbar from '../../components/DashboardNavbar'
import './ResourceDetails.css'


const getYouTubeEmbedUrl = (url) => {
    if (!url) return null
    try {
        const parsedUrl = new URL(url)
        const hostname = parsedUrl.hostname.replace(/^www\./, '')

        let videoId = null
        if (hostname === 'youtu.be') {
            videoId = parsedUrl.pathname.split('/')[1]
        } else if (
            hostname === 'youtube.com' ||
            hostname === 'm.youtube.com' ||
            hostname === 'youtube-nocookie.com'
        ) {
            if (parsedUrl.pathname === '/watch') {
                videoId = parsedUrl.searchParams.get('v')
            } else {
                const match = parsedUrl.pathname.match(
                    /^\/(embed|shorts)\/([^/]+)/
                )
                videoId = match?.[2]
            }
        }

        if (!videoId || !/^[a-zA-Z0-9_-]{11}$/.test(videoId)) {
            return null
        }

        return `https://www.youtube-nocookie.com/embed/${videoId}`
    } catch {
        return null
    }
}

function ResourceDetails() {
    const { resourceId } = useParams()
    const [resource, setResource] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        document.title = 'Resource Details | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) {
            favicon.href = '/favicon.ico'
        }
        fetchResource()
    }, [resourceId])

    const fetchResource = async () => {
        setLoading(true)
        setError('')

        try {
            const response = await api.get(`/api/resources/${resourceId}/`)
            setResource(response.data)
        } catch (err) {
            console.error('Failed to fetch resource:', err)
            if (err.response?.status === 404) {
                setError('This resource could not be found or is no longer available.')
            } else {
                setError('We could not load this resource. Please try again.')
            }
        } finally {
            setLoading(false)
        }
    }

    const getResourceIcon = (type) => {
        const icons = {
            ARTICLE: 'bi-file-earmark-text',
            VIDEO: 'bi-play-circle',
            AUDIO: 'bi-headphones',
            EXERCISE: 'bi-heart-pulse'
        }
        return icons[type] || 'bi-book'
    }

    const getResourceLabel = (type) => {
        const labels = {
            ARTICLE: 'Article',
            VIDEO: 'Video',
            AUDIO: 'Audio',
            EXERCISE: 'Exercise'
        }
        return labels[type] || type
    }

    const renderResourceContent = () => {
        if (resource.resource_type === 'VIDEO') {
            const youtubeEmbedUrl = getYouTubeEmbedUrl(resource.external_url)
            return (
                <div className="resource-media-player">
                    {resource.video_file ? (
                        <video 
                            controls preload="metadata" 
                            poster={resource.thumbnail || undefined}>

                            <source src={resource.video_file}/>
                            Your browser does not support video playback.
                        </video>
                    ) : youtubeEmbedUrl ? (
                        <iframe
                            src={youtubeEmbedUrl}
                            title={resource.title}
                            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                            allowFullScreen/>

                    ) : resource.external_url ? (
                        <video
                            controls
                            poster={resource.thumbnail || undefined}>

                            <source src={resource.external_url} />
                            Your browser does not support video playback.
                        </video>
                    ) : (
                        <p>No video is available for this resource.</p>
                    )}
                </div>
            )
        }

        if (resource.resource_type === 'AUDIO') {
            return (
                <div className="resource-audio-panel">
                    <div className="resource-audio-icon">
                        <i className="bi bi-headphones"></i>
                    </div>

                    <div className="resource-audio-information">
                        <span className="resource-audio-label">
                            AUDIO RESOURCE
                        </span>
                        <h3>{resource.title}</h3>
                        <p>Find a quiet, comfortable space & listen at your own pace. You can pause or replay whenever you need.</p>
                    </div>

                    {resource.audio_file || resource.external_url ? (
                        <div className="resource-audio-player">
                            <audio controls preload="metadata">
                                <source src={resource.audio_file || resource.external_url}/>
                                Your browser does not support audio playback.
                            </audio>
                        </div>
                    ) : (
                        <p className="resource-content-empty">
                            No audio is available for this resource.
                        </p>
                    )}
                </div>
            )
        }

        return (
            <div className="resource-text-content">
                {resource.content ? (
                    <div className="resource-content-text">
                        {resource.content}
                    </div>
                ) : (
                    <p className="resource-content-empty">
                        No additional content is available for this resource.
                    </p>
                )}
            </div>
        )
    }

    return (
        <main className="resource-details-page">
            <DashboardNavbar/>

            <div className="resource-details-container">
                <Link to="/resources" className="resource-back-link">
                    <i className="bi bi-arrow-left"></i>
                    Back to resources
                </Link>

                {loading ? (
                    <div className="resource-details-state">
                        <div className="resources-spinner"></div>
                        <p>Loading resource...</p>
                    </div>
                ) : error ? (
                    <div className="resource-details-state resource-details-error">
                        <i className="bi bi-exclamation-circle"></i>
                        <h2>Resource unavailable</h2>
                        <p>{error}</p>
                        <button type="button" onClick={fetchResource}>
                            Try again
                        </button>
                    </div>
                ) : resource ? (
                    <article className="resource-details-card">
                        {(resource.thumbnail_file || resource.thumbnail) && (
                            <div className="resource-details-image">
                                <img
                                    src={resource.thumbnail_file || resource.thumbnail}
                                    alt={resource.title}/>
                            </div>
                        )}

                        <div className="resource-details-content">
                            <div className="resource-details-meta">
                                <span className="resource-details-type">
                                    <i className={`bi ${getResourceIcon(resource.resource_type)}`}></i>
                                    {getResourceLabel(resource.resource_type)}
                                </span>

                                <span className="resource-details-category">
                                    {resource.category?.name}
                                </span>
                            </div>

                            <h1>{resource.title}</h1>
                            <p className="resource-details-description">
                                {resource.description}
                            </p>
                            <div className="resource-details-divider"></div>

                            <section className="resource-details-body">
                                <h2>
                                    {resource.resource_type === 'VIDEO'
                                        ? 'Watch and learn'
                                        : resource.resource_type === 'AUDIO'
                                            ? 'Listen and relax'
                                            : resource.resource_type === 'EXERCISE'
                                                ? 'Take a moment for yourself'
                                                : 'Explore and learn'}
                                </h2>
                                <p className="resource-media-introduction">
                                    {resource.resource_type === 'VIDEO'
                                        ? 'Take a few moments to watch this video. Find a comfortable space, follow along, and take away anything that may help your wellbeing.'
                                        : resource.resource_type === 'AUDIO'
                                            ? 'Settle into a comfortable position, listen at your own pace, and allow yourself a moment to relax and recharge.'
                                            : resource.resource_type === 'EXERCISE'
                                                ? 'There is no need to rush. Follow the guidance at your own pace and give yourself permission to pause whenever you need.'
                                                : 'Take your time exploring this resource. Read at your own pace and reflect on the ideas that may support your wellbeing.'}
                                </p>
                                {renderResourceContent()}
                            </section>

                            {resource.external_url &&
                                !['VIDEO', 'AUDIO'].includes(resource.resource_type) && (
                                    <a href={resource.external_url} target="_blank" rel="noopener noreferrer" className="resource-external-link">
                                        Open additional resource
                                        <i className="bi bi-box-arrow-up-right"></i>
                                    </a>
                                )}
                        </div>
                    </article>
                ) : null}
            </div>
        </main>
    )
}

export default ResourceDetails
