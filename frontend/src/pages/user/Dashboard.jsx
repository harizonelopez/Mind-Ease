import DashboardNavbar from '../../components/DashboardNavbar'
import { useAuth } from '../../context/AuthContext'
import { Link } from 'react-router-dom'
import './Dashboard.css'
import { useEffect, useRef, useState } from 'react'
import api from '../../api/axios'


function Dashboard() {
    const { user } = useAuth()
    const firstName = user?.first_name || 'there'

    const [moodStatistics, setMoodStatistics] = useState(null)
    const [moodLoading, setMoodLoading] = useState(true)
    const [moodError, setMoodError] = useState('')
    const [moodEntries, setMoodEntries] = useState([])
    const [moodEntriesLoading, setMoodEntriesLoading] = useState(true)
    const [moodEntriesError, setMoodEntriesError] = useState('')

    const [journalEntries, setJournalEntries] = useState([])
    const [journalTotalEntries, setJournalTotalEntries] = useState(0)
    const [journalLoading, setJournalLoading] = useState(true)
    const [journalError, setJournalError] = useState('')

    const [moodReminderOpen, setMoodReminderOpen] = useState(false)
    const moodReminderRef = useRef(null)
    const [hoveredMoodPoint, setHoveredMoodPoint] = useState(null)

    useEffect(() => {
        const fetchMoodStatistics = async () => {
            try {
                setMoodLoading(true)
                setMoodError('')

                const response = await api.get('/api/mood/statistics/')
                setMoodStatistics(response.data)
            } catch (error) {
                console.error('Unable to fetch mood statistics:', error)
                setMoodError('Unable to load your mood statistics.')
            } finally {
                setMoodLoading(false)
            }
        }
        const fetchMoodEntries = async () => {
            try {
                setMoodEntriesLoading(true)
                setMoodEntriesError('')

                const response = await api.get('/api/mood/entries/')
                const data = response.data
                setMoodEntries(
                    Array.isArray(data)
                        ? data
                        : data.results || []
                )
            } catch (error) {
                console.error('Unable to fetch mood entries:', error)
                setMoodEntriesError('Unable to load recent mood entries.')
            } finally {
                setMoodEntriesLoading(false)
            }
        }
        const fetchJournalEntries = async () => {
            try {
                setJournalLoading(true)
                setJournalError('')

                const response = await api.get('/api/journal/entries/')
                const data = response.data
                const results = Array.isArray(data)
                    ? data
                    : data.results || []

                setJournalEntries(results)
                setJournalTotalEntries(
                    Array.isArray(data)
                        ? data.length
                        : data.count ?? results.length
                )
            } catch (error) {
                console.error('Unable to fetch journal entries:', error)
                setJournalError('Unable to load your journal entries.')
            } finally {
                setJournalLoading(false)
            }
        }

        fetchMoodStatistics()
        fetchMoodEntries()
        fetchJournalEntries()
    }, [])
    useEffect(() => {
        const handleOutsideClick = (event) => {
            if (moodReminderRef.current && !moodReminderRef.current.contains(event.target)) {
                setMoodReminderOpen(false)
            }
        }
        const handleEscape = (event) => {
            if (event.key === 'Escape') {
                setMoodReminderOpen(false)
            }
        }
        document.addEventListener('mousedown', handleOutsideClick)
        document.addEventListener('keydown', handleEscape)

        return () => {
            document.removeEventListener('mousedown', handleOutsideClick)
            document.removeEventListener('keydown', handleEscape)
        }
    }, [])
    useEffect(() => {
        document.title = 'Dashboard | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/dashboard.svg'
    }, [])

    const moodBreakdown = moodStatistics?.mood_breakdown || []
    const totalMoodEntries = moodStatistics?.total_entries ?? 0

    const daysWithCheckIns = new Set(
        moodEntries.map((entry) => {
            const date = new Date(entry.created_at)
            return [
                date.getFullYear(),
                date.getMonth(),
                date.getDate()
            ].join('-')
        })
    ).size

    const hasCheckedInToday = moodEntries.some((entry) => {
        const entryDate = new Date(entry.created_at)
        const today = new Date()

        return (
            entryDate.getFullYear() === today.getFullYear() &&
            entryDate.getMonth() === today.getMonth() &&
            entryDate.getDate() === today.getDate()
        )
    })
    const moodPending = !moodEntriesLoading && !moodEntriesError && !hasCheckedInToday

    const formatMood = (mood) => {
        return mood
            .toLowerCase()
            .replace(/_/g, ' ')
            .replace(/\b\w/g, (letter) => letter.toUpperCase())
    }
    const moodScores = {
        VERY_BAD: 1,
        BAD: 2,
        NEUTRAL: 3,
        GOOD: 4,
        VERY_GOOD: 5
    }

    const moodTrendEntries = [...moodEntries].reverse()
    const chartPoints = moodTrendEntries.map((entry, index) => {
        const x = moodTrendEntries.length === 1
            ? 350
            : 55 + index * (590 / (moodTrendEntries.length - 1))

        const y = 190 - ((moodScores[entry.mood] || 3) - 1) * 40
        return { x, y, entry }
    })

    const chartPolyline = chartPoints
        .map((point) => `${point.x},${point.y}`).join(' ')

    const formatMoodDate = (dateValue) => {
        return new Date(dateValue).toLocaleDateString(undefined, {
            month: 'short',
            day: 'numeric',
        })
    }

    const getMoodIcon = (mood) => {
        const icons = {
            VERY_BAD: 'bi-emoji-frown',
            BAD: 'bi-emoji-expressionless',
            NEUTRAL: 'bi-emoji-neutral',
            GOOD: 'bi-emoji-smile',
            VERY_GOOD: 'bi-emoji-laughing',
        }
        return icons[mood] || 'bi-emoji-neutral'
    }

    return (
        <main className="dashboard-page">
            <DashboardNavbar />

            {/* Welcome Header */}
            <section className="dashboard-welcome">
                <div className="dashboard-welcome-content">
                    <span className="dashboard-eyebrow">
                        <i className="bi bi-sunrise"></i>
                        YOUR PERSONAL WELLNESS OVERVIEW
                    </span>

                    <h1>Welcome back, {firstName}.</h1>
                    <p>
                        Your well-being matters. 
                        Take a moment to see how you've been doing and celebrate the little steps you're taking towards a healthier you.
                    </p>
                    <span className="dashboard-welcome-note">
                        <i className="bi bi-hearts"></i>
                        Every step towards yourself counts.
                    </span>
                </div>

                <div className="dashboard-welcome-icon">
                    <i className="bi bi-cloud-sun-fill"></i>
                </div>
            </section>

            {/* Dashboard Heading */}
            <section className="dashboard-analytics-heading">
                <div>
                    <span className="dashboard-section-eyebrow">
                        YOUR WELLNESS AT A GLANCE
                    </span>
                    <h2>Your wellness overview</h2>
                    <p>A little insight into your journey so far.</p>
                </div>

                <div className="dashboard-period">
                    <i className="bi bi-calendar3"></i>
                    Your activity
                </div>
            </section>

            {/* Metric Cards */}
            <section className="dashboard-metrics">
                <article className="dashboard-metric-card metric-mood">
                    <div className="dashboard-metric-top">
                        <div className="dashboard-metric-icon">
                            <i className="bi bi-emoji-smile"></i>
                        </div>
                        <span>MOOD TRACKING</span>
                    </div>

                    <h3> {moodLoading ? '...' : moodError ? '--' : totalMoodEntries} </h3>
                    <p>Total mood check-ins</p>
                    <span className="dashboard-metric-footer">
                        <i className="bi bi-activity"></i>
                        Your emotional journey
                    </span>

                    {/* Daily Mood Reminder */}
                    <div className="dashboard-mood-reminder" ref={moodReminderRef}>
                        <button
                            type="button"
                            className={`dashboard-mood-reminder-button ${moodReminderOpen ? 'reminder-active' : ''}`}
                            onClick={() => setMoodReminderOpen((previous) => !previous)}
                            aria-label="Open daily mood reminder"
                            aria-expanded={moodReminderOpen}>
                        
                            <i className="bi bi-bell-fill"></i>
                            {moodPending && (
                                <span className="dashboard-mood-reminder-badge">1</span>
                            )}
                        </button>

                        {moodReminderOpen && (
                            <div className="dashboard-mood-reminder-panel">
                                <div className="dashboard-reminder-header">
                                    <div className="dashboard-reminder-header-icon">
                                        <i className="bi bi-sun-fill"></i>
                                    </div>

                                    <div>
                                        <span>YOUR DAILY WELLNESS</span>
                                        <h4>Daily reminder</h4>
                                    </div>
                                </div>

                                {moodEntriesLoading ? (
                                    <div className="dashboard-reminder-message">
                                        <div className="spinner-border spinner-border-sm"></div>
                                        <p>Checking your mood check-in...</p>
                                    </div>
                                ) : moodEntriesError ? (
                                    <div className="dashboard-reminder-message">
                                        <i className="bi bi-exclamation-circle"></i>
                                        <p>We couldn't check your mood status. Please try again later.</p>
                                    </div>
                                ) : moodPending ? (
                                    <div className="dashboard-reminder-content">
                                        <div className="dashboard-reminder-mood-icon">
                                            <i className="bi bi-emoji-smile"></i>
                                        </div>

                                        <strong>Your daily mood check-in is waiting!</strong>
                                        <p>Take a little moment for yourself. How are you feeling today?</p>

                                        <Link to="/mood" onClick={() => setMoodReminderOpen(false)}>
                                            Record today's mood
                                            <i className="bi bi-arrow-right"></i>
                                        </Link>
                                    </div>
                                ) : (
                                    <div className="dashboard-reminder-message reminder-complete">
                                        <i className="bi bi-check-circle-fill"></i>
                                        <h5>You're all caught up!</h5>
                                        <p>You've completed today's mood check-in. Keep taking care of yourself.</p>
                                    </div>
                                )}

                                <div className="dashboard-reminder-footer">
                                    Small steps make a meaningful difference.
                                </div>
                            </div>
                        )}
                    </div>
                </article>

                <article className="dashboard-metric-card metric-journal">
                    <div className="dashboard-metric-top">
                        <div className="dashboard-metric-icon">
                            <i className="bi bi-journal-text"></i>
                        </div>
                        <span>JOURNAL</span>
                    </div>

                    <h3>
                        {journalLoading
                            ? '...'
                            : journalError
                                ? '--'
                                : journalTotalEntries}
                    </h3>
                    <p>Journal entries</p>
                    <span className="dashboard-metric-footer">
                        <i className="bi bi-pencil-square"></i>
                        Your moments of reflection
                    </span>
                </article>

                <article className="dashboard-metric-card metric-appointments">
                    <div className="dashboard-metric-top">
                        <div className="dashboard-metric-icon">
                            <i className="bi bi-calendar-heart"></i>
                        </div>
                        <span>THERAPY</span>
                    </div>

                    <h3>--</h3>
                    <p>Upcoming appointments</p>
                    <span className="dashboard-metric-footer">
                        <i className="bi bi-heart-pulse"></i>
                        Your professional support
                    </span>
                </article>

                <article className="dashboard-metric-card metric-activity">
                    <div className="dashboard-metric-top">
                        <div className="dashboard-metric-icon">
                            <i className="bi bi-graph-up-arrow"></i>
                        </div>
                        <span>WELLNESS ACTIVITY</span>
                    </div>

                    <h3>{moodEntriesLoading ? '...' : moodEntriesError ? '--' : daysWithCheckIns}</h3>
                    <p>Days with check-ins</p>
                    <span className="dashboard-metric-footer">
                        <i className="bi bi-calendar-check"></i>
                        Consistency over perfection
                    </span>
                </article>
            </section>

            {/* Analytics Charts */}
            <section className="dashboard-charts-grid">
            
                {/* Mood Trend */}
                <article className="dashboard-chart-card dashboard-mood-trend">
                    <div className="dashboard-card-heading">
                        <div>
                            <span className="dashboard-section-eyebrow mood-trend-eyebrow">
                                EMOTIONAL WELLNESS
                            </span>
                            <h3 className="mood-trend-title">Your mood journey</h3>
                            <p className="mood-trend-description">See how your moods change over time.</p>
                        </div>

                        <div className="dashboard-chart-heading-icon">
                            <i className="bi bi-activity"></i>
                        </div>
                    </div>

                    <div className="dashboard-mood-trend-chart mood-chart-interactive">
                        {moodEntriesLoading ? (
                            <div className="dashboard-data-message">
                                <div className="spinner-border text-success"></div>
                                <p>Loading your mood journey...</p>
                            </div>
                        ) : moodEntriesError ? (
                            <div className="dashboard-data-message">
                                <i className="bi bi-exclamation-circle"></i>
                                <p>{moodEntriesError}</p>
                            </div>
                        ) : moodEntries.length === 0 ? (
                            <div className="dashboard-data-message">
                                <i className="bi bi-graph-up"></i>
                                <h4>Your mood trend will appear here</h4>
                                <p>Start recording your moods to see your emotional patterns over time.</p>
                            </div>
                        ) : (
                            <>
                                <div className="dashboard-trend-summary">
                                    <span>
                                        Showing your latest {moodEntries.length} check-ins
                                    </span>
                                    <span className='mood-chart-label'>
                                        <i className="bi bi-graph-up-arrow"></i> 
                                    </span>
                                </div>

                                <svg className="dashboard-trend-svg"  viewBox="0 0 700 245" role="img" aria-label="Mood trend showing your recorded mood levels over time">                                    
                                    <defs>
                                        <linearGradient id="moodTrendGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                                            <stop offset="0%" stopColor="#8b5cf6"/>
                                            <stop offset="50%" stopColor="#ec4899"/>
                                            <stop offset="100%" stopColor="#0ea5e9"/>
                                        </linearGradient>
                                    </defs>

                                    {[30, 70, 110, 150, 190].map((y) => (
                                        <line
                                            key={y}
                                            x1="55"
                                            y1={y}
                                            x2="645"
                                            y2={y}
                                            stroke="#e6eee9"
                                            strokeWidth="1"
                                            strokeDasharray="5 5"/>
                                    ))}

                                    {['Very good', 'Good', 'Neutral', 'Bad', 'Very bad'].map(
                                        (label, index) => (
                                            <text
                                                key={label}
                                                x="45"
                                                y={35 + index * 40}
                                                textAnchor="end"
                                                className={`dashboard-trend-axis-label mood-axis-${index}`}>
                                                {label}
                                            </text>
                                        )
                                    )}

                                    {chartPoints.length > 1 && (
                                        <polyline
                                            points={chartPolyline}
                                            fill="none"
                                            stroke="url(#moodTrendGradient)"
                                            strokeWidth="4"
                                            strokeLinecap="round"
                                            strokeLinejoin="round"/>
                                    )}

                                    {chartPoints.map((point, index) => (
                                        <g
                                            key={point.entry.id}
                                            className="dashboard-mood-point"
                                            onMouseEnter={() => setHoveredMoodPoint(point)}
                                            onMouseLeave={() => setHoveredMoodPoint(null)}
                                            onFocus={() => setHoveredMoodPoint(point)}
                                            onBlur={() => setHoveredMoodPoint(null)}
                                            tabIndex={0}
                                            aria-label={`${formatMood(point.entry.mood)}, ${formatMoodDate(point.entry.created_at)}`}>
                                        
                                            <circle
                                                cx={point.x}
                                                cy={point.y}
                                                r="17"
                                                fill="transparent"/>                                            

                                            <circle
                                                cx={point.x}
                                                cy={point.y}
                                                r={hoveredMoodPoint?.entry.id === point.entry.id ? 10 : 7}
                                                fill="#ffffff"
                                                stroke="#9564d5"
                                                strokeWidth="4"
                                                className="dashboard-interactive-point"/>

                                            <text
                                                x={point.x}
                                                y="225"
                                                textAnchor="middle"
                                                className={`dashboard-trend-date-label mood-date-${index % 4}`}>
                                            
                                                {formatMoodDate(point.entry.created_at)}
                                            </text>
                                        </g>
                                    ))}
                                </svg>

                                {hoveredMoodPoint && (
                                    <div className="mood-chart-tooltip">
                                        <div className="mood-tooltip-heading">
                                            <i className="bi bi-calendar-heart"></i>
                                            <span>
                                                {new Date(hoveredMoodPoint.entry.created_at).toLocaleDateString('en-GB', {
                                                    weekday: 'long',
                                                    day: 'numeric',
                                                    month: 'long',
                                                    year: 'numeric'
                                                })}
                                            </span>
                                        </div>

                                        <div className="mood-tooltip-mood">
                                            <i className="bi bi-emoji-smile"></i>
                                            <strong> {formatMood(hoveredMoodPoint.entry.mood)} </strong>
                                        </div>

                                        {hoveredMoodPoint.entry.note && (
                                            <p className="mood-tooltip-note"> {hoveredMoodPoint.entry.note} </p>
                                        )}
                                    </div>
                                )}
                                
                                <div className="dashboard-trend-footer">
                                    <span>
                                        <i className="bi bi-info-circle"></i>
                                        Higher points represent more positive moods.
                                    </span>
                                </div>
                            </>
                        )}
                    </div>
                </article>

                {/* Mood Distribution */}
                <article className="dashboard-chart-card dashboard-mood-distribution">
                    <div className="dashboard-card-heading">
                        <div>
                            <span className="dashboard-section-eyebrow">
                                MOOD BREAKDOWN
                            </span>
                            <h3>How you've been feeling</h3>
                            <p>A breakdown of your recorded moods.</p>
                        </div>

                        <div className="dashboard-chart-heading-icon">
                            <i className="bi bi-pie-chart"></i>
                        </div>
                    </div>

                    {/* Mood Chart Distribution */}
                    <div className="dashboard-mood-breakdown">
                        {moodLoading ? (
                            <div className="dashboard-data-message">
                                <div className="spinner-border text-success" role="status">
                                    <span className="visually-hidden">Loading...</span>
                                </div>
                                <p>Loading your mood history...</p>
                            </div>
                        ) : moodError ? (
                            <div className="dashboard-data-message">
                                <i className="bi bi-exclamation-circle"></i>
                                <p>{moodError}</p>
                            </div>
                        ) : moodBreakdown.length === 0 ? (
                            <div className="dashboard-data-message">
                                <i className="bi bi-pie-chart"></i>
                                <h4>No mood records yet</h4>
                                <p>Record your first mood to start seeing your emotional wellness patterns.</p>
                            </div>
                        ) : (
                            <div className="dashboard-mood-list">
                                {moodBreakdown.map((item) => {
                                    const percentage = totalMoodEntries > 0
                                        ? (item.count / totalMoodEntries) * 100 : 0

                                    return (
                                        <div className="dashboard-mood-item" key={item.mood}>
                                            <div className="dashboard-mood-item-heading">
                                                <span>{formatMood(item.mood)}</span>
                                                <strong>
                                                    {item.count} ({percentage.toFixed(1)}%)
                                                </strong>
                                            </div>

                                            <div className="dashboard-mood-progress">
                                                <div className="dashboard-mood-progress-fill" style={{ width: `${percentage}%` }}></div>
                                            </div>
                                        </div>
                                    )
                                })}
                            </div>
                        )}
                    </div>
                </article>
            </section>

            {/* Recent Activity */}
            <section className="dashboard-activity-grid">
                <article className="dashboard-activity-card">
                    <div className="dashboard-card-heading">
                        <div>
                            <span className="dashboard-section-eyebrow">
                                YOUR RECENT ACTIVITY
                            </span>
                            <h3>Recent mood check-ins</h3>
                        </div>

                        <i className="bi bi-emoji-smile dashboard-activity-heading-icon"></i>
                    </div>

                    <div className="dashboard-recent-moods">
                        {moodEntriesLoading ? (
                            <div className="dashboard-data-message">
                                <div className="spinner-border text-success"></div>
                                <p>Loading recent check-ins...</p>
                            </div>
                        ) : moodEntriesError ? (
                            <div className="dashboard-data-message">
                                <p>{moodEntriesError}</p>
                            </div>
                        ) : moodEntries.length === 0 ? (
                            <div className="dashboard-activity-empty">
                                <i className="bi bi-cloud-sun"></i>
                                <p>No mood check-ins to display yet.</p>
                                <span>Your recorded moods will appear here.</span>
                            </div>
                        ) : (
                            moodEntries.slice(0, 6).map((entry) => (
                                <div className="dashboard-recent-mood-item" key={entry.id}>
                                    <div className="dashboard-recent-mood-icon">
                                        <i className={`bi ${getMoodIcon(entry.mood)}`}></i>
                                    </div>

                                    <div className="dashboard-recent-mood-details">
                                        <strong>{formatMood(entry.mood)}</strong>
                                        <span className='mood-entry-date'>{formatMoodDate(entry.created_at)}</span>
                                        {entry.note && <p>{entry.note}</p>}
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </article>

                <article className="dashboard-activity-card">
                    <div className="dashboard-card-heading">
                        <div>
                            <span className="dashboard-section-eyebrow">
                                PERSONAL REFLECTIONS
                            </span>
                            <h3>Recent journal entries</h3>
                        </div>

                        <i className="bi bi-journal-text dashboard-activity-heading-icon"></i>
                    </div>

                    <div className="dashboard-recent-journals">
                        {journalLoading ? (
                            <div className="dashboard-data-message">
                                <div className="spinner-border text-success"></div>
                                <p>Loading your journal entries...</p>
                            </div>
                        ) : journalError ? (
                            <div className="dashboard-data-message">
                                <i className="bi bi-exclamation-circle"></i>
                                <p>{journalError}</p>
                            </div>
                        ) : journalEntries.length === 0 ? (
                            <div className="dashboard-activity-empty">
                                <i className="bi bi-journal-plus"></i>
                                <p>Your journal is waiting for you.</p>
                                <span>Your latest reflections will appear here.</span>
                                <Link to="/journal" className="dashboard-journal-action">
                                    Write your first entry
                                    <i className="bi bi-arrow-right"></i>
                                </Link>
                            </div>
                        ) : (
                            <>
                                {journalEntries.slice(0, 3).map((entry) => (
                                    <article className="dashboard-recent-journal-item" key={entry.id}>
                                        <div className="dashboard-recent-journal-icon">
                                            <i className="bi bi-journal-text"></i>
                                        </div>

                                        <div className="dashboard-recent-journal-details">
                                            <strong>{entry.title}</strong>
                                            <span> {formatMoodDate(entry.created_at)} </span>
                                            <p>
                                                {entry.content.length > 100
                                                    ? `${entry.content.substring(0, 100)}...`
                                                    : entry.content}
                                            </p>
                                        </div>
                                    </article>
                                ))}

                                <Link to="/journal" className="dashboard-journal-action">
                                    View all journal entries
                                    <i className="bi bi-arrow-right"></i>
                                </Link>
                            </>
                        )}
                    </div>
                </article>
            </section>

            {/* Support and Quick Access */}
            <section className="dashboard-bottom-grid">
                <article className="dashboard-next-appointment">
                    <div className="dashboard-support-icon">
                        <i className="bi bi-calendar-heart"></i>
                    </div>

                    <span>PROFESSIONAL SUPPORT</span>
                    <h3>Your next appointment</h3>
                    <p>Your upcoming therapy appointments will appear here.</p>
                </article>

                <article className="dashboard-quick-access">
                    <span className="dashboard-section-eyebrow">
                        YOUR WELLNESS TOOLS
                    </span>
                    <h3>Make space for yourself.</h3>
                    <div className="dashboard-quick-links">
                        <Link to="/mood" className="dashboard-quick-link">
                            <i className="bi bi-activity"></i>
                            <span>Mood tracker</span>
                        </Link>

                        <Link to="/journal" className="dashboard-quick-link">
                            <i className="bi bi-journal-text"></i>
                            <span>My journal</span>
                        </Link>

                        <Link to="/resources" className="dashboard-quick-link">
                            <i className="bi bi-book-half"></i>
                            <span>Resources</span>
                        </Link>                        

                        <Link to="/community" className="dashboard-quick-link">
                            <i className="bi bi-people"></i>
                            <span>Community</span>
                        </Link>

                        <Link to="/therapists" className="dashboard-quick-link">
                            <i className="bi bi-person-heart"></i>
                            <span>Find a Therapist</span>
                        </Link>
                    
                        <Link to="/chatbot" className="dashboard-quick-link">
                            <i className="bi bi-chat-heart"></i>
                            <span>AI companion</span>
                        </Link>
                    </div>
                </article>
            </section>

            {/* Encouragement */}
            <section className="dashboard-encouragement">
                <i className="bi bi-quote"></i>
                <div>
                    <span>A GENTLE REMINDER</span>
                    <h2>Your progress doesn't have to look like anyone else's.</h2>
                    <p>Some days you grow, some days you rest. Both are part of taking care of yourself.</p>
                </div>

                <i className="bi bi-flower3 dashboard-encouragement-decoration"></i>
            </section>
        </main>
    )
}

export default Dashboard
