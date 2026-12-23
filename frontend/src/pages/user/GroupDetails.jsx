import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import api from '../../api/axios'
import DashboardNavbar from '../../components/DashboardNavbar'
import './GroupDetails.css'


function GroupDetails() {
    const location = useLocation()
    const { groupId } = useParams()
    const { user } = useAuth()
    const navigate = useNavigate()

    const [group, setGroup] = useState(null)
    const [posts, setPosts] = useState([])
    const [comments, setComments] = useState({})
    const [expandedPosts, setExpandedPosts] = useState([])
    const [newPost, setNewPost] = useState('')
    const [newComments, setNewComments] = useState({})
    const [loading, setLoading] = useState(true)
    const [submittingPost, setSubmittingPost] = useState(false)
    const [submittingComment, setSubmittingComment] = useState(null)
    const [deletingItem, setDeletingItem] = useState(null)
    const [error, setError] = useState('')
    const [successMessage, setSuccessMessage] = useState('')

    const getAllPages = async (initialUrl) => {
        let url = initialUrl
        const results = []

        while (url) {
            const response = await api.get(url)
            const data = response.data

            results.push(...(data.results || data))
            url = data.next || null
        }
        return results
    }

    const fetchGroupData = useCallback(async () => {
        try {
            setLoading(true)
            setError('')

            const [groups, memberships] = await Promise.all([
                getAllPages('/api/community/groups/'),
                getAllPages('/api/community/my-memberships/')
            ])

            const selectedGroup = groups.find(
                (item) => String(item.id) === String(groupId)
            )

            if (!selectedGroup) {
                setError('This community could not be found.')
                return
            }

            const membership = memberships.find(
                (item) =>
                    String(item.group) === String(groupId) &&
                    item.status === 'APPROVED'
            )

            if (!membership) {
                setError('You must be an approved member to view this community.')
                return
            }
            setGroup(selectedGroup)

            const groupPosts = await getAllPages(
                `/api/community/groups/${groupId}/posts/`
            )
            setPosts(groupPosts)
        } catch (err) {
            setError(
                err.response?.data?.detail || 'We could not load this community. Please try again.'
            )
        } finally {
            setLoading(false)
        }
    }, [groupId])

    useEffect(() => {
        fetchGroupData()
    }, [fetchGroupData])

    const fetchComments = async (postId) => {
        try {
            const data = await getAllPages(
                `/api/community/posts/${postId}/comments/`
            )

            setComments((previous) => ({
                ...previous, [postId]: data
            }))
        } catch (err) {
            setError(
                err.response?.data?.detail || 'Could not load comments.'
            )
        }
    }

    const toggleComments = async (postId) => {
        const isExpanded = expandedPosts.includes(postId)
        if (isExpanded) {
            setExpandedPosts((previous) =>
                previous.filter((id) => id !== postId)
            )
            return
        }

        setExpandedPosts((previous) => [...previous, postId])
        if (!comments[postId]) {
            await fetchComments(postId)
        }
    }

    const handleCreatePost = async (event) => {
        event.preventDefault()
        if (!newPost.trim() || submittingPost) return

        try {
            setSubmittingPost(true)
            setError('')
            const response = await api.post(
                `/api/community/groups/${groupId}/posts/`,
                { content: newPost.trim() }
            )

            setPosts((previous) => [response.data, ...previous])
            setNewPost('')
            setSuccessMessage('Your post has been published.')
        } catch (err) {
            setError(
                err.response?.data?.detail || 'We could not publish your post.'
            )
        } finally {
            setSubmittingPost(false)
        }
    }

    const handleCreateComment = async (event, postId) => {
        event.preventDefault()
        const content = newComments[postId]?.trim()

        if (!content || submittingComment !== null) 
            return

        try {
            setSubmittingComment(postId)
            setError('')
            const response = await api.post(
                `/api/community/posts/${postId}/comments/`,
                { content }
            )

            setComments((previous) => ({
                ...previous, [postId]: [...(previous[postId] || []), response.data]
            }))

            setNewComments((previous) => ({
                ...previous, [postId]: ''
            }))

            setSuccessMessage('Your comment has been added.')
        } catch (err) {
            setError(
                err.response?.data?.detail || 'We could not add your comment.'
            )
        } finally {
            setSubmittingComment(null)
        }
    }

    const handleDeletePost = async (postId) => {
        if (deletingItem !== null) 
            return
        if (!window.confirm('Are you sure you want to delete this post?')) {
            return
        }

        try {
            setDeletingItem(postId)
            await api.delete(
                `/api/community/posts/${postId}/delete/`
            )
            setPosts((previous) =>
                previous.filter((post) => post.id !== postId)
            )
            setSuccessMessage('Post deleted successfully.')
        } catch (err) {
            setError(
                err.response?.data?.detail || 'We could not delete this post.'
            )
        } finally {
            setDeletingItem(null)
        }
    }

    const handleDeleteComment = async (commentId, postId) => {
        if (deletingItem !== null) 
            return
        if (!window.confirm('Are you sure you want to delete this comment?')) {
            return
        }

        try {
            setDeletingItem(commentId)
            await api.delete(
                `/api/community/comments/${commentId}/delete/`
            )
            setComments((previous) => ({
                ...previous, [postId]: (previous[postId] || []).filter(
                    (comment) => comment.id !== commentId
                )
            }))

            setSuccessMessage('Comment deleted successfully.')
        } catch (err) {
            setError(
                err.response?.data?.detail ||  'We could not delete this comment.'
            )
        } finally {
            setDeletingItem(null)
        }
    }

    const formatDate = (date) => {
        if (!date) return ''

        return new Date(date).toLocaleString([], {
            dateStyle: 'medium',
            timeStyle: 'short'
        })
    }

    if (loading) {
        return (
            <>
                <DashboardNavbar/>
                <main className="group-details-page">
                    <div className="group-details-loading">
                        <i className="bi bi-arrow-repeat"></i>
                        <p>Loading community...</p>
                    </div>
                </main>
            </>
        )
    }

    if (error && !group) {
        return (
            <>
                <DashboardNavbar/>
                <main className="group-details-page">
                    <div className="group-details-error">
                        <i className="bi bi-exclamation-circle"></i>
                        <h2>Community unavailable</h2>
                        <p>{error}</p>
                        <Link to="/community" className="group-back-button">
                            Back to Communities
                        </Link>
                    </div>
                </main>
            </>
        )
    }

    return (
        <>
            <DashboardNavbar/>
            <main className="group-details-page">
                <div className="group-details-container">
                    <button type="button" className="group-back-link" onClick={() => navigate('/community')}>                    
                        <i className="bi bi-arrow-left"></i>
                        Back to Communities
                    </button>

                    {group && (
                        <section className="group-details-header">
                            <div className="group-details-icon">
                                <i className="bi bi-people-fill"></i>
                            </div>

                            <div className="group-details-heading">
                                <span className="group-details-eyebrow">
                                    COMMUNITY SPACE
                                </span>
                                <h1>{group.name}</h1>
                                <p>{group.description || 'A welcoming space to connect and support one another.'}</p>

                                <div className="group-details-meta">
                                    <span>
                                        <i className="bi bi-calendar3"></i>
                                        Created {formatDate(group.created_at)}
                                    </span>
                                    <span>
                                        <i className="bi bi-lock-fill"></i>
                                        {group.is_private ? 'Private community' : 'Public community'}
                                    </span>
                                </div>
                            </div>
                        </section>
                    )}

                    {error && (
                        <div className="group-details-alert error">
                            {error}
                        </div>
                    )}

                    {successMessage && (
                        <div className="group-details-alert success">
                            {successMessage}
                            <button type="button" onClick={() => setSuccessMessage('')} aria-label="Dismiss message">                            
                                ×
                            </button>
                        </div>
                    )}

                    <section className="group-post-composer">
                        <div className="group-section-heading">
                            <div>
                                <span>SHARE WITH YOUR COMMUNITY</span>
                                <h2>Start a conversation</h2>
                            </div>
                            <i className="bi bi-chat-heart-fill"></i>
                        </div>

                        <form onSubmit={handleCreatePost}>
                            <textarea
                                value={newPost}
                                onChange={(event) => setNewPost(event.target.value)}
                                placeholder="What's on your mind? Share something supportive, helpful or encouraging..."
                                rows="4"
                                maxLength="5000"/>                            

                            <div className="group-composer-footer">
                                <span>{newPost.length}/5000 characters</span>
                                <button type="submit" disabled={!newPost.trim() || submittingPost}>                                
                                    {submittingPost ? 'Publishing...' : 'Publish post'}
                                    <i className="bi bi-send-fill"></i>
                                </button>
                            </div>
                        </form>
                    </section>

                    <section className="group-posts-section">
                        <div className="group-posts-heading">
                            <div>
                                <span>COMMUNITY DISCUSSIONS</span>
                                <h2>Recent posts</h2>
                            </div>

                            <span className="group-post-count">
                                {posts.length} {posts.length === 1 ? 'Post' : 'Posts'}
                            </span>
                        </div>

                        {posts.length === 0 ? (
                            <div className="group-empty-posts">
                                <i className="bi bi-chat-square-heart"></i>
                                <h3>Be the first to start a conversation</h3>
                                <p>
                                    Your community is waiting for its first post.
                                    Share something encouraging or start a discussion.
                                </p>
                            </div>
                        ) : (
                            <div className="group-post-list">
                                {posts.map((post) => (
                                    <article className="group-post-card" key={post.id}>
                                        <div className="group-post-top">
                                            <div className="group-post-avatar">
                                                {post.author_profile_picture ? (
                                                    <img
                                                        src={post.author_profile_picture}
                                                        alt={post.author_name || 'Community member'}/>
                                                ) : (
                                                    <i className="bi bi-person-fill"></i>
                                                )}
                                            </div>

                                            <div className="group-post-author">
                                                <Link to={`/profile/${post.author}`} state={{ from: location.pathname }} className="group-post-author-link">
                                                    {post.author_name || 'Community member'}
                                                </Link>
                                                <span>{formatDate(post.created_at)}</span>
                                            </div>

                                            {String(post.author) === String(user?.id) && (
                                                <button type="button" className="group-delete-button"
                                                    onClick={() => handleDeletePost(post.id)}
                                                    disabled={deletingItem === post.id}
                                                    title="Delete your post">                                                
                                                    <i className="bi bi-trash3"></i>
                                                </button>
                                            )}
                                        </div>

                                        <div className="group-post-content">
                                            {post.content}
                                        </div>

                                        <div className="group-post-actions">
                                            <button type="button" onClick={() => toggleComments(post.id)}>
                                                <i className="bi bi-chat-dots"></i>
                                                {expandedPosts.includes(post.id)
                                                    ? 'Hide comments'
                                                    : 'View comments'}
                                            </button>

                                            <span>
                                                <i className="bi bi-chat-heart"></i>
                                                {comments[post.id]?.length ?? '—'}
                                            </span>
                                        </div>

                                        {expandedPosts.includes(post.id) && (
                                            <div className="group-comments-area">
                                                <h3>Comments</h3>

                                                {!comments[post.id] ? (
                                                    <p className="group-comments-loading">
                                                        Loading comments...
                                                    </p>
                                                ) : comments[post.id].length === 0 ? (
                                                    <p className="group-no-comments">
                                                        No comments yet. Start the conversation.
                                                    </p>
                                                ) : (
                                                    <div className="group-comment-list">
                                                        {comments[post.id].map((comment) => (
                                                            <div className="group-comment" key={comment.id}>                                                            
                                                                <div className="group-comment-avatar">
                                                                    {comment.author_profile_picture ? (
                                                                        <img
                                                                            src={comment.author_profile_picture}
                                                                            alt={comment.author_name || 'Community member'}/>
                                                                    ) : (
                                                                        <i className="bi bi-person-fill"></i>
                                                                    )}
                                                                </div>

                                                                <div className="group-comment-body">
                                                                    <div className="group-comment-heading">
                                                                        <Link to={`/profile/${comment.author}`} state={{ from: location.pathname }} className="group-post-author-link">
                                                                            {comment.author_name || 'Community member'}
                                                                        </Link>
                                                                        <span>
                                                                            {formatDate(comment.created_at)}
                                                                        </span>

                                                                        {String(comment.author) === String(user?.id) && (
                                                                            <button type="button"
                                                                                onClick={() => handleDeleteComment(comment.id, post.id)}                                                                                
                                                                                disabled={deletingItem === comment.id}
                                                                                title="Delete your comment">                                                                            
                                                                                <i className="bi bi-trash3"></i>
                                                                            </button>
                                                                        )}
                                                                    </div>

                                                                    <p>{comment.content}</p>
                                                                </div>
                                                            </div>
                                                        ))}
                                                    </div>
                                                )}

                                                <form className="group-comment-form" onSubmit={(event) => handleCreateComment(event, post.id)}>
                                                    <input
                                                        type="text"
                                                        value={newComments[post.id] || ''}
                                                        onChange={(event) =>
                                                            setNewComments((previous) => ({
                                                                ...previous, [post.id]: event.target.value
                                                            }))
                                                        }
                                                        placeholder="Write a supportive comment..."
                                                        maxLength="2000"/>

                                                    <button type="submit"
                                                        disabled={
                                                            !newComments[post.id]?.trim() || submittingComment === post.id
                                                        }>
                                                        <i className="bi bi-send-fill"></i>
                                                    </button>
                                                </form>
                                            </div>
                                        )}
                                    </article>
                                ))}
                            </div>
                        )}
                    </section>
                </div>
            </main>
        </>
    )
}

export default GroupDetails
