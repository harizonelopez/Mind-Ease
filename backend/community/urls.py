from django.urls import path
from .views import (
    SupportGroupListCreateView,
    GroupJoinView,
    MyGroupMembershipsView,
    GroupMembershipListView,
    GroupMembershipManageView,
    GroupPostListCreateView,
    GroupCommentListCreateView,
    GroupDeleteView,
    GroupPostDeleteView,
    GroupCommentDeleteView
)


urlpatterns = [
    path("groups/", SupportGroupListCreateView.as_view(), name="support-group-list-create"),
    path("groups/<int:group_id>/join/", GroupJoinView.as_view(), name="group-join"),
    path("my-memberships/", MyGroupMembershipsView.as_view(), name="my-group-memberships"),
    path("groups/<int:group_id>/members/", GroupMembershipListView.as_view(), name="group-members"),
    path("memberships/<int:membership_id>/manage/", GroupMembershipManageView.as_view(), name="group-membership-manage"),
    path("groups/<int:group_id>/posts/", GroupPostListCreateView.as_view(), name="group-posts"),
    path("posts/<int:post_id>/comments/", GroupCommentListCreateView.as_view(), name="group-comments"),
    path("groups/<int:group_id>/delete/", GroupDeleteView.as_view(), name="group-delete"),
    path("posts/<int:post_id>/delete/", GroupPostDeleteView.as_view(), name="group-post-delete"),
    path("comments/<int:comment_id>/delete/", GroupCommentDeleteView.as_view(), name="group-comment-delete")
]