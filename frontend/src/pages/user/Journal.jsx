import { useEffect, useState } from 'react'
import api from '../../api/axios'
import './Journal.css'
import DashboardNavbar from '../../components/DashboardNavbar'


function Journal() {
    const [entries, setEntries] = useState([])
    const [loading, setLoading] = useState(true)
    const [saving, setSaving] = useState(false)
    const [error, setError] = useState('')
    const [success, setSuccess] = useState('')

    const [title, setTitle] = useState('')
    const [content, setContent] = useState('')
    const [editingId, setEditingId] = useState(null)
    const [selectedEntry, setSelectedEntry] = useState(null)
    const [entryToDelete, setEntryToDelete] = useState(null)
    const [deleting, setDeleting] = useState(false)

    useEffect(() => {
        fetchEntries()
    }, [])

    useEffect(() => {
        document.title = 'My Journal | MindEase'
        
        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) {
            favicon.href = '/journal.svg'
        }
    }, [])

    const fetchEntries = async () => {
        try {
            setLoading(true)
            setError('')

            const response = await api.get('/api/journal/entries/')
            setEntries(
                Array.isArray(response.data)
                    ? response.data
                    : response.data.results || []
            )
        } catch (err) {
            console.error('Unable to fetch journal entries:', err)
            setError('Unable to load your journal entries. Please try again.')
        } finally {
            setLoading(false)
        }
    }
    const resetForm = () => {
        setTitle('')
        setContent('')
        setEditingId(null)
        setError('')
    }
    const handleSubmit = async (event) => {
        event.preventDefault()
        if (!title.trim() || !content.trim()) {
            setError('Please provide both a title and journal entry.')
            return
        }

        if (title.trim().length > 200) {
            setError('Your title cannot exceed 200 characters.')
            return
        }
        try {
            setSaving(true)
            setError('')
            setSuccess('')

            const payload = {
                title: title.trim(), content: content.trim()
            }

            if (editingId) {
                await api.patch(`/api/journal/entries/${editingId}/`, payload)
                setSuccess('Your journal entry has been updated.')
            } else {
                await api.post('/api/journal/entries/', payload)
                setSuccess('Your journal entry has been saved.')
            }

            resetForm()
            setSelectedEntry(null)
            await fetchEntries()
        } catch (err) {
            console.error('Unable to save journal entry:', err)

            const errors = err.response?.data
            const message =
                errors?.title?.[0] ||
                errors?.content?.[0] || 'Unable to save your entry. Please try again.'
            setError(message)
        } finally {
            setSaving(false)
        }
    }
    const handleEdit = (entry) => {
        setTitle(entry.title)
        setContent(entry.content)
        setEditingId(entry.id)
        setSelectedEntry(null)
        setError('')
        setSuccess('')

        window.scrollTo({ top: 0, behavior: 'smooth' })
    }
    const handleDelete = async () => {
        if (entryToDelete === null) 
            return
        const entryId = entryToDelete
        try {
            setDeleting(true)
            setError('')
            setSuccess('')

            await api.delete(`/api/journal/entries/${entryId}/`)
            if (selectedEntry?.id === entryId) {
                setSelectedEntry(null)
            }
            if (editingId === entryId) {
                resetForm()
            }
            setEntryToDelete(null)
            setSuccess('Your journal entry has been deleted.')

            await fetchEntries()
        } catch (err) {
            console.error('Unable to delete journal entry:', err)
            setError('Unable to delete this entry. Please try again.')
        } finally {
            setDeleting(false)
        }
    }
    const formatDate = (dateValue) => {
        return new Date(dateValue).toLocaleDateString(undefined, {
            weekday: 'short',
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        })
    }
    const formatTime = (dateValue) => {
        return new Date(dateValue).toLocaleTimeString(undefined, {
            hour: '2-digit', minute: '2-digit'
        })
    }
    const getPreview = (text) => {
        return text.length > 150
            ? `${text.substring(0, 150)}...`
            : text
    }

    return (
        <main className="journal-page">
            <DashboardNavbar/>

            <div className="journal-overlay">
                <header className="journal-header">
                    <div className="journal-brand">
                        <i className="bi bi-brain-fill"></i>
                        <span>MindEase</span>
                    </div>

                    <p className="journal-eyebrow">
                        YOUR PERSONAL SPACE
                    </p>
                    <h1>Your thoughts deserve a place.</h1>
                    <p className="journal-subtitle">
                        Take a moment to reflect, express yourself & let your thoughts flow freely.
                    </p>
                </header>

                <section className="journal-content">
                    <div className="journal-editor-card">
                        <div className="journal-section-heading">
                            <div>
                                <span className="journal-section-eyebrow">
                                    A MOMENT FOR YOU
                                </span>
                                <h2> {editingId ? 'Edit your reflection' : 'Write your thoughts'} </h2>
                                <p>
                                    There is no right or wrong way to journal.
                                    Just be yourself.
                                </p>
                            </div>

                            <i className="bi bi-journal-richtext"></i>
                        </div>

                        {error && (
                            <div className="journal-alert journal-alert-error">
                                <i className="bi bi-exclamation-circle"></i>
                                {error}
                            </div>
                        )}
                        {success && (
                            <div className="journal-alert journal-alert-success">
                                <i className="bi bi-check-circle"></i>
                                {success}
                            </div>
                        )}

                        <form onSubmit={handleSubmit}>
                            <div className="journal-form-group">
                                <label htmlFor="journal-title">Give your entry a title</label>
                                <input
                                    id="journal-title"
                                    type="text"
                                    value={title}
                                    onChange={(event) => setTitle(event.target.value)}
                                    placeholder="What's on your mind today?"
                                    maxLength={200}
                                    required/>
                                <small>{title.length}/200 characters</small>
                            </div>

                            <div className="journal-form-group">
                                <label htmlFor="journal-content">Your thoughts</label>
                                <textarea
                                    id="journal-content"
                                    value={content}
                                    onChange={(event) => setContent(event.target.value)}
                                    placeholder="Start writing... This space is yours."
                                    rows={5}
                                    required>
                                </textarea>
                            </div>

                            <div className="journal-form-actions">
                                {editingId && (
                                    <button type="button" className="journal-cancel-button" onClick={resetForm}>
                                        Cancel editing
                                    </button>
                                )}

                                <button type="submit" className="journal-save-button" disabled={deleting}>
                                    <i className={`bi ${saving ? 'bi-hourglass-split' : 'bi-journal-check'}`}></i>
                                    {saving
                                        ? 'Saving...'
                                        : editingId
                                            ? 'Update Entry'
                                            : 'Save Entry'}
                                </button>
                            </div>
                        </form>
                    </div>

                    <section className="journal-history">
                        <div className="journal-history-heading">
                            <div>
                                <span className="journal-section-eyebrow">
                                    YOUR JOURNEY
                                </span>
                                <h2>Previous reflections</h2>
                                <p>Every entry is a small part of your story.</p>
                            </div>

                            <span className="journal-entry-count">
                                {entries.length} {entries.length === 1 ? 'entry' : 'entries'}
                            </span>
                        </div>

                        {loading ? (
                            <div className="journal-empty-state">
                                <div className="spinner-border text-success"></div>
                                <p>Loading your reflections...</p>
                            </div>
                        ) : entries.length === 0 ? (
                            <div className="journal-empty-state">
                                <i className="bi bi-journal-plus"></i>
                                <h3>Your journal starts here.</h3>
                                <p>
                                    You haven't written any entries yet.
                                    Take a moment to write your first reflection.
                                </p>
                            </div>
                        ) : (
                            <div className="journal-entry-grid">
                                {entries.map((entry) => (
                                    <article className="journal-entry-card" key={entry.id}>
                                        <div className="journal-entry-date">
                                            <i className="bi bi-calendar3"></i>
                                            {formatDate(entry.created_at)}
                                        </div>

                                        <h3>{entry.title}</h3>
                                        <p className="journal-entry-preview">
                                            {getPreview(entry.content)}
                                        </p>

                                        <div className="journal-entry-footer">
                                            <button type="button" onClick={() => setSelectedEntry(entry)}>
                                                Read entry
                                                <i className="bi bi-arrow-right"></i>
                                            </button>

                                            <div>
                                                <button type="button" aria-label="Edit entry" onClick={() => handleEdit(entry)}>
                                                    <i className="bi bi-pencil-square"></i>
                                                </button>

                                                <button type="button" aria-label="Delete entry" onClick={() => setEntryToDelete(entry.id)}>
                                                    <i className="bi bi-trash3"></i>
                                                </button>
                                            </div>
                                        </div>

                                        {entry.updated_at !== entry.created_at && (
                                            <small className="journal-updated-label">
                                                Edited {formatTime(entry.updated_at)}
                                            </small>
                                        )}
                                    </article>
                                ))}
                            </div>
                        )}
                    </section>
                </section>

                {selectedEntry && (
                    <div className="journal-modal-backdrop" onClick={() => setSelectedEntry(null)}>
                        <div
                            className="journal-reading-modal"
                            role="dialog"
                            aria-modal="true"
                            aria-labelledby="journal-reading-title"
                            onClick={(event) => event.stopPropagation()}>

                            <button
                                type="button"
                                className="journal-modal-close"
                                onClick={() => setSelectedEntry(null)}
                                aria-label="Close entry">
                                <i className="bi bi-x-lg"></i>
                            </button>

                            <span className="journal-section-eyebrow">
                                YOUR REFLECTION
                            </span>
                            <h2 id="journal-reading-title">
                                {selectedEntry.title}
                            </h2>
                            <p className="journal-modal-date">
                                {formatDate(selectedEntry.created_at)}
                            </p>

                            <div className="journal-modal-content">
                                {selectedEntry.content}
                            </div>

                            <button type="button" className="journal-save-button" onClick={() => handleEdit(selectedEntry)}>
                                <i className="bi bi-pencil-square"></i>
                                Edit Entry
                            </button>
                        </div>
                    </div>
                )}

                <footer className="journal-footer">
                    <i className="bi bi-shield-lock"></i>
                    Your journal is personal and private. Only you can access your entries.
                </footer>
            </div>

            {entryToDelete !== null && (
                <div className="journal-delete-backdrop" onClick={() => setEntryToDelete(null)}>
                    <div className="journal-delete-modal" onClick={(event) => event.stopPropagation()} role="dialog" aria-modal="true" aria-labelledby="journal-delete-title">
                        <div className="journal-delete-header">
                            <div className="journal-delete-brand">
                                <i className="bi bi-brain-fill"></i>
                                <span>MindEase Journal</span>
                            </div>
                            <span className="journal-delete-label">
                                Confirmation
                            </span>
                            <h2>A moment before you let go.</h2>
                            <p>
                                Your reflections are personal.
                                Take a moment before removing one.
                            </p>
                        </div>

                        <div className="journal-delete-body">
                            <div className="journal-delete-icon">
                                <i className="bi bi-trash3-fill"></i>
                            </div>
                            <h3 id="journal-delete-title">
                                Delete this journal entry?
                            </h3>
                            <p>
                                This reflection will be permanently deleted.
                                Once removed, you won't be able to recover it.
                            </p>

                            <div className="journal-delete-actions">
                                <button type="button" className="journal-delete-cancel" onClick={() => setEntryToDelete(null)}>
                                    <i className="bi bi-arrow-left"></i>
                                    Cancel
                                </button>
                                <button type="button" className="journal-delete-confirm" onClick={handleDelete} disabled={saving}>
                                    <i className="bi bi-trash3"></i>
                                    Delete
                                </button>
                            </div>

                            <span className="journal-delete-reassurance">
                                <i className="bi bi-shield-check"></i>
                                Your journal belongs to you.
                            </span>
                        </div>
                    </div>
                </div>
            )}
        </main>
    )
}

export default Journal
