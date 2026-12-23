import { useEffect, useMemo, useState } from 'react'
import { useAuth } from '../../context/AuthContext'
import { Link, useNavigate } from 'react-router-dom'
import api from '../../api/axios'
import DashboardNavbar from '../../components/DashboardNavbar'
import './Community.css'


function Community() {
    const navigate = useNavigate()
    const { user } = useAuth()
    const [groups, setGroups] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')
    const [searchTerm, setSearchTerm] = useState('')
    const [activeFilter, setActiveFilter] = useState('ALL')
    const [joiningGroupId, setJoiningGroupId] = useState(null)
    const [myMemberships, setMyMemberships] = useState([])
    const [membershipStatus, setMembershipStatus] = useState({})
    const [successMessage, setSuccessMessage] = useState('')
    const [groupMembers, setGroupMembers] = useState({})
    const [managingGroup, setManagingGroup] = useState(null)
    const [membershipLoading, setMembershipLoading] = useState(false)
    const [deleteGroupId, setDeleteGroupId] = useState(null)
    const [deletingGroup, setDeletingGroup] = useState(false)

    useEffect(() => {
        const fetchGroups = async () => {
            try {
                setLoading(true)
                setError('')

                const response = await api.get('/api/community/groups/')
                const groupData = response.data.results || response.data
                setGroups(groupData)
            } catch (err) {
                setError(
                    err.response?.data?.detail || 'We could not load the support groups. Please try again.'
                )
            } finally {
                setLoading(false)
            }
        }

        fetchGroups()
    }, [])
        
    useEffect(() => {
        const fetchMyMemberships = async () => {
            try {
                let url = '/api/community/my-memberships/'
                const memberships = []
                while (url) {
                    const response = await api.get(url)
                    memberships.push(...(response.data.results || response.data))
                    url = response.data.next || null
                }
                setMyMemberships(memberships)

                const statuses = {}
                memberships.forEach((membership) => {
                    statuses[membership.group] = membership.status
                })
                setMembershipStatus(statuses)

                // Fetch members for groups managed by the current user
                const managedGroups = memberships.filter(
                    (membership) =>
                        membership.status === 'APPROVED' &&
                        membership.role === 'MODERATOR'
                )
                const membersByGroup = {}
                for (const membership of managedGroups) {
                    let membersUrl = `/api/community/groups/${membership.group}/members/`
                    const members = []
                    while (membersUrl) {
                        const response = await api.get(membersUrl)
                        members.push(...(response.data.results || response.data))
                        membersUrl = response.data.next || null
                    }
                    membersByGroup[membership.group] = members
                }

                setGroupMembers((previous) => ({
                    ...previous, ...membersByGroup
                }))

            } catch (err) {
                console.error('Failed to load memberships:', err)
            }
        }
        if (user?.id) {
            fetchMyMemberships()
        }
    }, [user?.id])

    useEffect(() => {
        document.title = 'Community | MindEase'

        const favicon = document.querySelector("link[rel='icon']")
        if (favicon) favicon.href = '/community.svg'
    }, [])

    const filteredGroups = useMemo(() => {
        return groups.filter((group) => {
            const matchesSearch =
                group.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                group.description.toLowerCase().includes(searchTerm.toLowerCase())

            const matchesFilter =
                activeFilter === 'ALL' ||
                (activeFilter === 'PUBLIC' && !group.is_private) ||
                (activeFilter === 'PRIVATE' && group.is_private)

            return matchesSearch && matchesFilter
        })
    }, [groups, searchTerm, activeFilter])

    const handleJoinGroup = async (group) => {
        try {
            setJoiningGroupId(group.id)
            setError('')
            setSuccessMessage('')

            const response = await api.post(`/api/community/groups/${group.id}/join/`)
            const status = response.data.status
            setMembershipStatus((previous) => ({
                ...previous, [group.id]: status
            }))

            setMyMemberships((previous) => {
                const existing = previous.find((item) => item.group === group.id)
                if (existing) {
                    return previous.map((item) =>
                        item.group === group.id
                            ? { ...item, status }
                            : item
                    )
                }

                return [
                    ...previous,
                    {
                        ...response.data,
                        group: group.id,
                        group_details: group
                    }
                ]
            })

            setSuccessMessage(
                status === 'PENDING'
                    ? `Your request to join ${group.name} has been sent.`
                    : `You have successfully joined ${group.name}.`
            )
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                err.response?.data?.error || 'Request could not be processed. You may already have a membership record.'
            )
        } finally {
            setJoiningGroupId(null)
        }
    }
    const scrollToGroups = () => {
        document.getElementById('community-groups')?.scrollIntoView({
            behavior: 'smooth'
        })
    }
    const handleManageGroup = async (groupId) => {
        let url = `/api/community/groups/${groupId}/members/`
        const members = []
        while (url) {
            const response = await api.get(url)
            members.push(...(response.data.results || response.data))
            url = response.data.next || null
        }
        setGroupMembers((prev) => ({
            ...prev, [groupId]: members
        }))

        try {
            setMembershipLoading(true)
            setManagingGroup(groupId)

            const response = await api.get(`/api/community/groups/${groupId}/members/`)
            const members = response.data.results || response.data

            setGroupMembers((prev) => ({
                ...prev, [groupId]: members
            }))
        } catch (error) {
            console.error('Failed to load group members:', error)
            setError(error.response?.data?.detail || 'Could not load group members. Please try again.')            
            setManagingGroup(null)
        } finally {
            setMembershipLoading(false)
        }
    }
    const handleMembershipDecision = async (membershipId, decision) => {
        try {
            await api.patch(`/api/community/memberships/${membershipId}/manage/`, { status: decision })
            await handleManageGroup(managingGroup)
            const response = await api.get('/api/community/my-memberships/')
            const memberships = response.data.results || response.data
            setMyMemberships(memberships)

            const statuses = {}
            memberships.forEach((membership) => {
                statuses[membership.group] = membership.status
            })

            setMembershipStatus(statuses)
        } catch (error) {
            console.error('Failed to update membership:', error)
            setError(
                error.response?.data?.detail || 'Could not update this membership. Please try again.'
            )
        }
    }
    const handleDeleteGroup = async () => {
        if (deleteGroupId === null || deletingGroup) return
        try {
            setDeletingGroup(true)
            await api.delete(`/api/community/groups/${deleteGroupId}/delete/`)
            setGroups(
                (previous) => previous.filter((group) => group.id !== deleteGroupId)
            )
            setMyMemberships(
                (previous) => previous.filter((membership) => membership.group !== deleteGroupId)
            )

            setGroupMembers((previous) => {
                const updated = { ...previous }
                delete updated[deleteGroupId]
                return updated
            })

            setManagingGroup(null)
            setDeleteGroupId(null)
            setSuccessMessage('Group deleted successfully.')
            setError('')
        } catch (err) {
            console.error('Failed to delete group:', err)
            setError(err.response?.data?.detail || 'Failed to delete group.')
            setDeleteGroupId(null)
        } finally {
            setDeletingGroup(false)
        }
    }

    return (
        <div className="community-page">
            <DashboardNavbar/>
            <main className="community-main">

                {/* Community Hero */}
                <section className="community-hero">
                    <div className="community-hero-content">
                        <span className="community-eyebrow">
                            <i className="bi bi-people-fill"></i>
                            YOU ARE NOT ALONE
                        </span>
                        <h1>A little support can make <span> a big difference.</span></h1>
                        <p>
                            Connect with people who understand your journey.
                            Find a supportive space, share experiences, & grow together at your own pace.
                        </p>

                        <button type="button" className="community-explore-btn" onClick={scrollToGroups}>
                            Explore support groups
                            <i className="bi bi-arrow-down-right"></i>
                        </button>
                    </div>

                    <div className="community-hero-decoration">
                        <div className="community-hero-icon">
                            <i className="bi bi-people-fill"></i>
                        </div>

                        <div className="community-floating-note note-one">
                            <i className="bi bi-heart-fill"></i>
                            A safe space to grow
                        </div>

                        <div className="community-floating-note note-two">
                            <i className="bi bi-chat-heart-fill"></i>
                            Shared understanding
                        </div>
                    </div>
                </section>

                {/* Introduction */}
                <section className="community-intro">
                    <div>
                        <span className="community-section-label">
                            YOUR SUPPORT NETWORK
                        </span>
                        <h2>Welcome{user?.first_name ? `, ${user.first_name}` : ''} . Find your people.</h2>
                        <p>Everyone deserves a place where they can feel heard, understood & supported.</p>
                    </div>

                    <div className="community-group-count">
                        <div className="community-count-icon">
                            <i className="bi bi-people"></i>
                        </div>

                        <div>
                            <strong>{groups.length}</strong>
                            <span>Available groups</span>
                        </div>
                    </div>
                </section>

                {/* My Groups */}
                <section className="community-my-groups">
                    <div className="community-groups-heading">
                        <div>
                            <span className="community-section-label">
                                YOUR MEMBERSHIPS
                            </span>
                            <h2>My Groups</h2>
                            <p>Support groups you are an approved member of.</p>
                        </div>
                    </div>

                    {myMemberships.filter((membership) => membership.status === 'APPROVED').length > 0 ? (
                        <div className="community-groups-grid">
                            {myMemberships
                                .filter((membership) => membership.status === 'APPROVED')
                                .map((membership) => (
                                    <article
                                        key={membership.id}
                                        className="community-group-card my-group-card"
                                        onClick={() => navigate(`/community/groups/${membership.group}`)}
                                        role="button"
                                        tabIndex={0}
                                        onKeyDown={(event) => {
                                            if (event.key === 'Enter' || event.key === ' ') {
                                                event.preventDefault()
                                                navigate(`/community/groups/${membership.group}`)
                                            }
                                        }}>
                                        <div className="community-group-card-top">
                                            <div className="community-group-icon">
                                                <i className="bi bi-people-fill"></i>
                                            </div>

                                            <span className="community-membership-status approved">
                                                <i className="bi bi-check-circle-fill"></i>
                                                Joined
                                            </span>
                                        </div>

                                        <h3>{membership.group_details.name}</h3>
                                        <p className="community-group-description">
                                            {membership.group_details.description}
                                        </p>

                                        <span className="community-visibility">
                                            <i className="bi bi-shield-check"></i>
                                            {membership.role === 'MODERATOR' ? 'Group Moderator' : 'Group Member'}
                                        </span>
                                        
                                        {String(membership.group_details.created_by) === String(user?.id) && (
                                            <button type="button" className="community-manage-button"
                                                onClick={(event) => {
                                                    event.stopPropagation()
                                                    handleManageGroup(membership.group)
                                                }}>
                                                <i className="bi bi-gear-fill"></i>
                                                Manage Requests

                                                {(() => {
                                                    const pendingCount = groupMembers[membership.group]?.filter(
                                                        (member) => member.status === 'PENDING'
                                                    ).length || 0

                                                    return pendingCount > 0 && (
                                                        <span className="community-pending-notification">
                                                            <i className="bi bi-bell-fill"></i>
                                                            <span>{pendingCount}</span>
                                                        </span>
                                                    )
                                                })()}
                                            </button>
                                        )}
                                    </article>
                                ))
                            }
                        </div>
                    ) : (
                        <div className="community-empty-state">
                            <div className="community-empty-icon">
                                <i className="bi bi-people"></i>
                            </div>
                            <h3>No joined groups yet</h3>
                            <p>Explore the available support groups below.</p>
                        </div>
                    )}
                </section>

                {/* Groups */}
                <section className="community-groups-section" id="community-groups">
                    <div className="community-groups-heading">
                        <div>
                            <span className="community-section-label">
                                FIND YOUR SPACE
                            </span>
                            <h2>Explore support groups</h2>
                            <p>Discover a community that feels right for you.</p>
                        </div>

                        <Link to="/community/create" className="community-create-btn">
                            <i className="bi bi-plus-circle"></i>
                            Create a Group
                        </Link>
                    </div>

                    {/* Search & filters */}
                    <div className="community-toolbar">
                        <div className="community-search">
                            <i className="bi bi-search"></i>
                            <input
                                type="text"
                                placeholder="Search groups or topics..."
                                value={searchTerm}
                                onChange={(event) => setSearchTerm(event.target.value)}/>

                            {searchTerm && (
                                <button type="button" onClick={() => setSearchTerm('')} aria-label="Clear search">                                
                                    <i className="bi bi-x-lg"></i>
                                </button>
                            )}
                        </div>

                        <div className="community-filters">
                            {[
                                { label: 'All groups', value: 'ALL' },
                                { label: 'Public', value: 'PUBLIC' },
                                { label: 'Private', value: 'PRIVATE' }
                            ].map((filter) => (
                                <button
                                    type="button"
                                    key={filter.value}
                                    className={activeFilter === filter.value ? 'active' : ''}
                                    onClick={() => setActiveFilter(filter.value)}>
                                    
                                    {filter.label}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Feedback messages */}
                    {error && (
                        <div className="community-alert community-error">
                            <i className="bi bi-exclamation-circle-fill"></i>
                            <span>{error}</span>
                            <button type="button" onClick={() => setError('')} aria-label="Dismiss error">
                                <i className="bi bi-x-lg"></i>
                            </button>
                        </div>
                    )}

                    {successMessage && (
                        <div className="community-alert community-success">
                            <i className="bi bi-check-circle-fill"></i>
                            <span>{successMessage}</span>
                            <button type="button" onClick={() => setSuccessMessage('')} aria-label="Dismiss message">
                                <i className="bi bi-x-lg"></i>
                            </button>
                        </div>
                    )}

                    {/* Loading */}
                    {loading && (
                        <div className="community-loading">
                            <div className="community-spinner"></div>
                            <p>Finding supportive spaces for you...</p>
                        </div>
                    )}

                    {/* Group Cards */}
                    {!loading && !error && filteredGroups.length > 0 && (
                        <div className="community-groups-grid">
                            {filteredGroups.map((group, index) => {
                                const membership = myMemberships.find((item) => item.group === group.id)

                                return (
                                    <article className={`community-group-card group-card-${index % 4}`} key={group.id}>
                                        <div className="community-group-card-top">
                                            <div className="community-group-icon">
                                                <i className="bi bi-people-fill"></i>
                                            </div>

                                            <span
                                                className={`community-visibility ${
                                                    group.is_private
                                                        ? 'private'
                                                        : 'public'
                                                }`}>
                                                <i className={`bi ${group.is_private ? 'bi-lock-fill' : 'bi-globe2'}`}></i>

                                                {group.is_private
                                                    ? 'Private'
                                                    : 'Public'}
                                            </span>
                                        </div>

                                        <h3>{group.name}</h3>
                                        <p className="community-group-description">{group.description}</p>

                                        <div className="community-group-footer">
                                            <span className="community-group-date">
                                                <i className="bi bi-calendar3"></i>
                                                Created{' '}
                                                {new Date(
                                                    group.created_at
                                                ).toLocaleDateString('en-GB', {
                                                    day: 'numeric',
                                                    month: 'short',
                                                    year: 'numeric'
                                                })}
                                            </span>

                                            {membership?.status === 'APPROVED' ? (
                                                <span className="community-membership-status approved">
                                                    <i className="bi bi-check-circle-fill"></i>
                                                    Joined
                                                </span>
                                            ) : membership?.status === 'PENDING' ? (
                                                <span className="community-membership-status pending">
                                                    <i className="bi bi-clock-fill"></i>
                                                    Request Pending
                                                </span>
                                            ) : (
                                                <div className="community-join-area">
                                                    {membership?.status === 'REJECTED' && (
                                                        <span className="community-membership-status rejected">
                                                            <i className="bi bi-x-circle-fill"></i>
                                                            Request Rejected
                                                        </span>
                                                    )}

                                                    <button
                                                        type="button"
                                                        className="community-join-btn"
                                                        onClick={() => handleJoinGroup(group)}
                                                        disabled={joiningGroupId === group.id}>
                                                    
                                                        {joiningGroupId === group.id
                                                            ? 'Please wait...'
                                                            : membership?.status === 'REJECTED'
                                                                ? group.is_private
                                                                    ? 'Request Access Again'
                                                                    : 'Join Again'
                                                                : group.is_private
                                                                    ? 'Request to join'
                                                                    : 'Join group'
                                                        }

                                                        {joiningGroupId !== group.id && (
                                                            <i className="bi bi-arrow-up-right"></i>
                                                        )}
                                                    </button>
                                                </div>
                                            )}
                                        </div>
                                    </article>
                                )
                            })}
                        </div>
                    )}

                    {/* Empty state */}
                    {!loading && !error && filteredGroups.length === 0 && (
                        <div className="community-empty-state">
                            <div className="community-empty-icon">
                                <i className="bi bi-search-heart"></i>
                            </div>

                            <h3>No groups found</h3>
                            <p>We couldn't find any groups matching your search. Try another keyword or change the filter.</p>
                            <button type="button" onClick={() => {
                                    setSearchTerm('')
                                    setActiveFilter('ALL')
                                }}>
                                Clear filters
                            </button>
                        </div>
                    )}

                    {/* Load error retry */}
                    {!loading && error && groups.length === 0 && (
                        <div className="community-retry">
                            <button type="button" onClick={() => window.location.reload()}>
                                <i className="bi bi-arrow-clockwise"></i>
                                Reload page
                            </button>
                        </div>
                    )}
                </section>

                {/* Closing encouragement */}
                <section className="community-encouragement">
                    <div className="community-encouragement-icon">
                        <i className="bi bi-heart-fill"></i>
                    </div>

                    <div>
                        <h3>Every journey deserves support.</h3>
                        <p>Take your time. You are welcome here, exactly as you are.</p>
                    </div>
                </section>

                {managingGroup !== null && (
                    <div className="community-modal-overlay" onClick={() => setManagingGroup(null)}>
                        <div
                            className="community-manage-modal"
                            role="dialog"
                            aria-modal="true"
                            aria-labelledby="manage-group-title"
                            onClick={(event) => event.stopPropagation()}>
                        
                            <div className="community-modal-header">
                                <div>
                                    <span className="community-section-label">GROUP MANAGEMENT</span>
                                    <h2 id="manage-group-title">
                                        {groups.find(
                                            (group) => group.id === managingGroup
                                        )?.name || 'Manage group'}
                                    </h2>
                                    <p>Manage members and review joining requests.</p>
                                </div>

                                <button
                                    type="button"
                                    className="community-modal-close"
                                    onClick={() => setManagingGroup(null)}
                                    aria-label="Close group management">
                                
                                    <i className="bi bi-x-lg"></i>
                                </button>
                            </div>

                            <div className="community-modal-content">
                                {membershipLoading ? (
                                    <div className="community-modal-loading">
                                        <div className="community-spinner"></div>
                                        <p>Loading group members...</p>
                                    </div>
                                ) : (
                                    <>
                                        <div className="community-member-summary">
                                            <div>
                                                <i className="bi bi-people-fill"></i>
                                                <span>All Members</span>
                                            </div>
                                            <strong>
                                                {groupMembers[managingGroup]?.filter(
                                                    (member) => member.status === 'APPROVED'
                                                ).length || 0}
                                            </strong>
                                        </div>

                                        <div className="community-member-summary pending-summary">
                                            <div>
                                                <i className="bi bi-hourglass-split"></i>
                                                <span>Pending Requests</span>
                                            </div>

                                            <strong>
                                                {groupMembers[managingGroup]?.filter(
                                                    (member) => member.status === 'PENDING'
                                                ).length || 0}
                                            </strong>
                                        </div>

                                        <h3 className="community-modal-subheading">
                                            Group Members
                                        </h3>

                                        {groupMembers[managingGroup]?.length > 0 ? (
                                            <div className="community-modal-member-list">
                                                {groupMembers[managingGroup].map((member) => (
                                                    <div key={member.id} className="community-modal-member">
                                                        <div className="community-modal-member-info">
                                                            <div className="community-modal-avatar">
                                                                <i className="bi bi-person-fill"></i>
                                                            </div>

                                                            <div className="community-member-details">
                                                                <Link to="/profile" className="community-member-name">
                                                                    {member.user_name}
                                                                </Link>
                                                                <span>
                                                                    {member.role === 'MODERATOR' ? 'Group Moderator' : 'Group Member'}
                                                                </span>
                                                            </div>
                                                        </div>

                                                        <div className="community-modal-member-actions">
                                                            <span className={`community-member-status ${member.status.toLowerCase()}`}>                                                            
                                                                {member.status === 'APPROVED'
                                                                    ? 'Approved'
                                                                    : member.status === 'PENDING'
                                                                        ? 'Pending'
                                                                        : 'Rejected'}
                                                            </span>

                                                            {member.status === 'PENDING' && (
                                                                <div className="community-request-actions">
                                                                    <button type="button" className="community-approve-button"
                                                                        onClick={() => handleMembershipDecision(member.id, 'APPROVED')}>                                                                                                                                    
                                                                        Approve
                                                                    </button>

                                                                    <button type="button" className="community-reject-button"
                                                                        onClick={() => handleMembershipDecision(member.id, 'REJECTED')}>                                                                        
                                                                        Reject
                                                                    </button>
                                                                </div>
                                                            )}
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>
                                        ) : (
                                            <div className="community-modal-empty">
                                                <i className="bi bi-people"></i>
                                                <p>No membership records found.</p>
                                            </div>
                                        )}
                                    </>
                                )}
                            </div>

                            <div className="community-modal-footer">
                                <button className="community-delete-group-button" onClick={() => setDeleteGroupId(managingGroup)}>                                                                    
                                    <i className="bi bi-trash3-fill"></i>
                                    Delete Group
                                </button>
                            </div>
                        </div>
                    </div>
                )}

                {deleteGroupId !== null && (
                    <div className="community-delete-overlay" onClick={() => !deletingGroup && setDeleteGroupId(null)}>
                        <div
                            className="community-delete-dialog"
                            role="alertdialog"
                            aria-modal="true"
                            aria-labelledby="delete-group-title"
                            onClick={(event) => event.stopPropagation()}>
                        
                            <div className="community-delete-icon">
                                <i className="bi bi-trash3-fill"></i>
                            </div>

                            <h2 id="delete-group-title">Delete Group?</h2>
                            <p>
                                Are you sure you want to delete
                                {' '}
                                <strong>
                                    {groups.find((group) => group.id === deleteGroupId)?.name}
                                </strong>
                                ?
                            </p>
                            <p className="community-delete-warning">
                                This action is permanent. The group, its memberships, posts and comments will be deleted.
                            </p>

                            <div className="community-delete-actions">
                                <button className="community-delete-cancel"
                                    onClick={() => setDeleteGroupId(null)} disabled={deletingGroup}>
                                    Cancel
                                </button>

                                <button className="community-delete-confirm"
                                    onClick={handleDeleteGroup} disabled={deletingGroup}>                                
                                    <i className="bi bi-trash3-fill"></i>
                                    {deletingGroup ? 'Deleting...' : 'Delete'}
                                </button>
                            </div>
                        </div>
                    </div>
                )}
            </main>
        </div>
    )
}

export default Community
