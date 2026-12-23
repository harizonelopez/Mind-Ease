import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../api/axios'
import DashboardNavbar from '../../components/DashboardNavbar'
import './Resources.css'


function Resources() {
    const [resources, setResources] = useState([])
    const [categories, setCategories] = useState([])
    const [searchTerm, setSearchTerm] = useState('')
    const [selectedCategory, setSelectedCategory] = useState('')
    const [selectedType, setSelectedType] = useState('')
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')

    useEffect(() => {
        document.title = 'Wellness Resources | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) {
            favicon.href = '/favicon.ico'
        }
        fetchCategories()
    }, [])

    useEffect(() => {
        fetchResources()
    }, [selectedCategory, selectedType])

    const fetchCategories = async () => {
        try {
            const response = await api.get('/api/resources/categories/')
            setCategories(response.data.results || response.data)
        } catch (err) {
            console.error('Failed to fetch resource categories:', err)
        }
    }

    const fetchResources = async () => {
        setLoading(true)
        setError('')

        try {
            const params = {}
            if (selectedCategory) {
                params.category = selectedCategory
            }
            if (selectedType) {
                params.type = selectedType
            }

            const response = await api.get(
                '/api/resources/', { params }
            )
            setResources(response.data.results || response.data)
        } catch (err) {
            console.error('Failed to fetch resources:', err)
            setError('We could not load the resources. Please try again.')
        } finally {
            setLoading(false)
        }
    }

    const filteredResources = resources.filter((resource) => {
        const search = searchTerm.toLowerCase()

        return (
            resource.title.toLowerCase().includes(search) ||
            resource.description.toLowerCase().includes(search) ||
            resource.category?.name?.toLowerCase().includes(search)
        )
    })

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

    return (
        <main className="resources-page">
            <DashboardNavbar/>

            <section className="resources-container">
                <div className="resources-header">
                    <div>
                        <span className="resources-eyebrow">
                            YOUR WELLNESS LIBRARY
                        </span>
                        <h1>Explore Wellness Resources</h1>                        
                        <p>Discover helpful information, guided exercises, videos & other resources to support your mental & emotional wellbeing.</p>                        
                    </div>

                    <div className="resources-header-icon">
                        <i className="bi bi-book-half"></i>
                    </div>
                </div>

                <section className="resources-discovery">
                    <div className="resources-search">
                        <i className="bi bi-search"></i>
                        <input
                            type="text"
                            placeholder="Search resources..."
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}/>
                        {searchTerm && (
                            <button type="button" onClick={() => setSearchTerm('')} aria-label="Clear search">
                                <i className="bi bi-x-circle"></i>
                            </button>
                        )}
                    </div>

                    <div className="resources-filters">
                        <div className="resources-filter-group">
                            <label htmlFor="resource-category">Category</label>
                            <select id="resource-category" value={selectedCategory}  onChange={(e) => setSelectedCategory(e.target.value)}>
                                <option value="">
                                    All categories
                                </option>
                                {categories.map((category) => (
                                    <option key={category.id} value={category.id}>
                                        {category.name}
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div className="resources-filter-group">
                            <label htmlFor="resource-type">Resource type</label>
                            <select id="resource-type" value={selectedType} onChange={(e) => setSelectedType(e.target.value)}>
                                <option value="">All types</option>
                                <option value="ARTICLE">Articles</option>
                                <option value="VIDEO">Videos</option>
                                <option value="AUDIO">Audio</option>
                                <option value="EXERCISE">Exercises</option>
                            </select>
                        </div>

                        <button type="button" className="resources-reset-button"
                            onClick={() => {
                                setSelectedCategory('')
                                setSelectedType('')
                                setSearchTerm('')
                            }}>
                            <i className="bi bi-arrow-counterclockwise"></i>
                            Reset filters
                        </button>
                    </div>
                </section>

                <section className="resources-results">
                    <div className="resources-results-heading">
                        <div>
                            <h2>Discover Resources</h2>
                            <p>Find something helpful for your wellbeing today.</p>
                        </div>

                        {!loading && (
                            <span className="resources-count">
                                {filteredResources.length} resources
                            </span>
                        )}
                    </div>

                    {loading ? (
                        <div className="resources-state">
                            <div className="resources-spinner"></div>
                            <p>Loading your resources...</p>
                        </div>
                    ) : error ? (
                        <div className="resources-state resources-error">
                            <i className="bi bi-exclamation-circle"></i>
                            <p>{error}</p>

                            <button type="button" onClick={fetchResources}>
                                Try again
                            </button>
                        </div>
                    ) : filteredResources.length === 0 ? (
                        <div className="resources-state resources-empty">
                            <i className="bi bi-journal-x"></i>
                            <h3>No resources found</h3>
                            <p>Try changing your search or adjusting the filters.</p>
                        </div>
                    ) : (
                        <div className="resources-grid">
                            {filteredResources.map((resource) => (
                                <article className="resource-card" key={resource.id}>
                                    <div className="resource-card-image">
                                        {(resource.thumbnail_file || resource.thumbnail) ? (
                                            <img
                                                src={resource.thumbnail_file || resource.thumbnail}
                                                alt={resource.title}/>
                                        ) : (
                                            <div className="resource-image-placeholder">
                                                <i className={`bi ${getResourceIcon(resource.resource_type)}`}></i>
                                            </div>
                                        )}

                                        <span className="resource-type-badge">
                                            <i className={`bi ${getResourceIcon(resource.resource_type)}`}></i>
                                            {getResourceLabel(resource.resource_type)}
                                        </span>
                                    </div>

                                    <div className="resource-card-content">
                                        <span className="resource-category">
                                            {resource.category?.name}
                                        </span>
                                        <h3>{resource.title}</h3>
                                        <p>{resource.description}</p>

                                        <Link to={`/resources/${resource.id}`} className="resource-read-link">
                                            Explore resource
                                            <i className="bi bi-arrow-right"></i>
                                        </Link>
                                    </div>
                                </article>
                            ))}
                        </div>
                    )}
                </section>
            </section>
        </main>
    )
}

export default Resources
