import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../api/axios'
import DashboardNavbar from '../../components/DashboardNavbar'
import './MoodTracker.css'


const moodOptions = [
    {
        value: 'VERY_BAD',
        label: 'Very Bad',
        icon: 'bi-emoji-frown',
        description: 'Having a really difficult day',
        color: '#c76b70',
    },
    {
        value: 'BAD',
        label: 'Bad',
        icon: 'bi-emoji-expressionless',
        description: 'Things feel a little heavy',
        color: '#d99a72',
    },
    {
        value: 'NEUTRAL',
        label: 'Neutral',
        icon: 'bi-emoji-neutral',
        description: 'Just an ordinary day',
        color: '#b6a36c',
    },
    {
        value: 'GOOD',
        label: 'Good',
        icon: 'bi-emoji-smile',
        description: 'Things are going well',
        color: '#79a98d',
    },
    {
        value: 'VERY_GOOD',
        label: 'Very Good',
        icon: 'bi-emoji-laughing',
        description: 'Feeling really positive',
        color: '#4d9b83',
    },
]

function MoodTracker() {
    const [selectedMood, setSelectedMood] = useState('')
    const [note, setNote] = useState('')

    const [entries, setEntries] = useState([])
    const [loading, setLoading] = useState(true)
    const [submitting, setSubmitting] = useState(false)

    const [startDate, setStartDate] = useState('')
    const [endDate, setEndDate] = useState('')

    const [error, setError] = useState('')
    const [success, setSuccess] = useState('')

    const fetchMoodEntries = async (filters = {}) => {
        try {
            setLoading(true)
            setError('')

            const params = {}
            if (filters.startDate) {
                params.start_date = filters.startDate
            }
            if (filters.endDate) {
                params.end_date = filters.endDate
            }
            const response = await api.get('/api/mood/entries/', {
                params,
            })

            const data = response.data
            setEntries(
                Array.isArray(data)
                    ? data 
                    : data.results || []
            )
        } catch (err) {
            console.error('Unable to fetch mood entries:', err)
            setError('Unable to load your mood history. Please try again.')
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        fetchMoodEntries()
    }, [])

    useEffect(() => {
        document.title = 'Mood Tracker | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/mood.svg'
    }, [])

    const handleSubmit = async (event) => {
        event.preventDefault()
        if (!selectedMood) {
            setError('Select how you are feeling today.')
            return
        }
        try {
            setSubmitting(true)
            setError('')
            setSuccess('')

            await api.post('/api/mood/entries/', {
                mood: selectedMood, note: note.trim()
            })

            setSelectedMood('')
            setNote('')
            setSuccess('Mood check-in has been saved. Thank you for checking in with yourself.')

            await fetchMoodEntries({
                startDate, endDate
            })
        } catch (err) {
            console.error('Unable to save mood entry:', err)

            const responseErrors = err.response?.data
            const firstError = responseErrors
                ? Object.values(responseErrors).flat()[0]
                : null

            setError(firstError || 'We could not save your check-in. Please try again.')
        } finally {
            setSubmitting(false)
        }
    }

    const handleFilter = (event) => {
        event.preventDefault()
        if (startDate && endDate && startDate > endDate) {
            setError('The start date cannot be after the end date.')
            return
        }
        setSuccess('')
        fetchMoodEntries({ startDate, endDate })
    }

    const clearFilters = () => {
        setStartDate('')
        setEndDate('')
        setSuccess('')
        fetchMoodEntries()
    }

    const formatDate = (dateValue) => {
        return new Date(dateValue).toLocaleString(undefined, {
            dateStyle: 'medium', 
            timeStyle: 'short'
        })
    }

    const getMoodDetails = (moodValue) => {
        return moodOptions.find((option) => option.value === moodValue) || moodOptions[2]
    }

    return (
        <div className="mood-tracker-page">
            <DashboardNavbar/>

            <main className="mood-tracker-container">
                <div className="mood-tracker-breadcrumb">
                    <Link to="/dashboard">
                        <i className="bi bi-grid"></i>
                        Dashboard
                    </Link>
                    <i className="bi bi-chevron-right"></i>
                    <span>Mood Tracker</span>
                </div>

                <section className="mood-tracker-heading">
                    <div>
                        <span className="mood-tracker-eyebrow">
                            <i className="bi bi-heart-pulse"></i>
                            YOUR PERSONAL WELLNESS SPACE
                        </span>
                        <h1>How are you feeling today?</h1>
                        <p>Take a moment to check in with yourself. Every feeling deserves to be acknowledged.</p>
                    </div>

                    <div className="mood-heading-decoration">
                        <i className="bi bi-brightness-high"></i>
                    </div>
                </section>

                {error && (
                    <div className="mood-alert mood-alert-error">
                        <i className="bi bi-exclamation-circle"></i>
                        <span>{error}</span>
                        <button
                            type="button"
                            onClick={() => setError('')}
                            aria-label="Dismiss error">
                            <i className="bi bi-x-lg"></i>
                        </button>
                    </div>
                )}

                {success && (
                    <div className="mood-alert mood-alert-success">
                        <i className="bi bi-check-circle"></i>
                        <span>{success}</span>
                        <button
                            type="button"
                            onClick={() => setSuccess('')}
                            aria-label="Dismiss message">
                            <i className="bi bi-x-lg"></i>
                        </button>
                    </div>
                )}

                <section className="mood-checkin-card">
                    <div className="mood-section-heading">
                        <div>
                            <span className="mood-section-label">
                                DAILY CHECK-IN
                            </span>
                            <h2>Choose the feeling that describes you best</h2>
                            <p>There are no right or wrong answers.</p>
                        </div>

                        <span className="mood-private-label">
                            <i className="bi bi-shield-lock"></i>
                            Private to you
                        </span>
                    </div>

                    <form onSubmit={handleSubmit}>
                        <div className="mood-options-grid">
                            {moodOptions.map((mood) => (
                                <button
                                    key={mood.value}
                                    type="button"
                                    className={`mood-option ${
                                        selectedMood === mood.value
                                            ? 'selected'
                                            : ''
                                    }`}
                                    style={{
                                        '--mood-option-color': mood.color,
                                    }}
                                    onClick={() => {
                                        setSelectedMood(mood.value)
                                        setError('')
                                        setSuccess('')
                                    }}
                                    aria-pressed={selectedMood === mood.value}>
                                    <i className={`bi ${mood.icon}`}></i>
                                    <strong>{mood.label}</strong>
                                    <span>{mood.description}</span>
                                </button>
                            ))}
                        </div>

                        <div className="mood-note-section">
                            <label htmlFor="mood-note">
                                Would you like to share a little more?
                                <span> (Optional)</span>
                            </label>

                            <textarea
                                id="mood-note"
                                value={note}
                                onChange={(event) => setNote(event.target.value)}
                                placeholder="What's on your mind today? You can write about what happened, what you're grateful for or anything you'd like to remember..."
                                rows={4}/>

                            <div className="mood-note-footer">
                                <span>
                                    <i className="bi bi-lock"></i>
                                    Your reflections are personal.
                                </span>

                                <span>{note.length} characters</span>
                            </div>
                        </div>

                        <div className="mood-submit-row">
                            <p>
                                <i className="bi bi-stars"></i>
                                Checking in is a small act of self-care.
                            </p>

                            <button
                                type="submit"
                                disabled={submitting || !selectedMood}
                                className="mood-submit-button">
                                {submitting ? (
                                    <>
                                        <span className="spinner-border spinner-border-sm"></span>
                                        Saving...
                                    </>
                                ) : (
                                    <>
                                        Save my check-in
                                        <i className="bi bi-arrow-right"></i>
                                    </>
                                )}
                            </button>
                        </div>
                    </form>
                </section>

                <section className="mood-history-section">
                    <div className="mood-history-heading">
                        <div>
                            <span className="mood-section-label">
                                YOUR JOURNEY
                            </span>
                            <h2>Your mood history</h2>
                            <p>Look back at your check-ins and notice how your feelings change over time.</p>
                        </div>

                        <div className="mood-history-count">
                            <strong>{entries.length}</strong>
                            <span>Loaded entries</span>
                        </div>
                    </div>

                    <form className="mood-filter-card" onSubmit={handleFilter}>
                        <div className="mood-filter-title">
                            <i className="bi bi-calendar3"></i>
                            Filter by date
                        </div>

                        <div className="mood-filter-fields">
                            <div>
                                <label htmlFor="mood-start-date">From</label>
                                <input
                                    id="mood-start-date"
                                    type="date"
                                    value={startDate}
                                    onChange={(event) => setStartDate(event.target.value)}/>
                            </div>
                            <div>
                                <label htmlFor="mood-end-date">To</label>
                                <input
                                    id="mood-end-date"
                                    type="date"
                                    value={endDate}
                                    onChange={(event) => setEndDate(event.target.value)}/>
                            </div>

                            <button type="submit" className="mood-filter-button">
                                <i className="bi bi-funnel"></i>
                                Apply filter
                            </button>

                            <button type="button" className="mood-clear-filter" onClick={clearFilters}>
                                Clear
                            </button>
                        </div>
                    </form>

                    <div className="mood-history-list">
                        {loading ? (
                            <div className="mood-history-state">
                                <div className="spinner-border"></div>
                                <p>Loading your mood history...</p>
                            </div>
                        ) : entries.length === 0 ? (
                            <div className="mood-history-empty">
                                <i className="bi bi-journal-heart"></i>
                                <h3>No check-ins found</h3>
                                <p>Your mood journey starts with one small check-in. Whenever you're ready, record how you're feeling above.</p>
                            </div>
                        ) : (
                            entries.map((entry) => {
                                const mood = getMoodDetails(entry.mood)
                                return (
                                    <article className="mood-history-item" key={entry.id}>
                                        <div className="mood-history-icon" style={{ '--mood-option-color': mood.color }}>
                                            <i className={`bi ${mood.icon}`}></i>
                                        </div>

                                        <div className="mood-history-content">
                                            <div className="mood-history-item-heading">
                                                <strong>{mood.label}</strong>
                                                <span>
                                                    {formatDate(entry.created_at)}
                                                </span>
                                            </div>

                                            {entry.note ? (
                                                <p>{entry.note}</p>
                                            ) : (
                                                <p className="mood-no-note">
                                                    No additional note was added.
                                                </p>
                                            )}
                                        </div>
                                    </article>
                                )
                            })
                        )}
                    </div>
                </section>
            </main>
        </div>
    )
}

export default MoodTracker
