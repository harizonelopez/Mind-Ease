from django.urls import path
from .views import (
    SupportGroupListCreateView,
    GroupJoinView,
    GroupMembershipListView,
    GroupMembershipManageView,
    GroupPostListCreateView,
    GroupCommentListCreateView,
)

urlpatterns = [
    path("groups/", SupportGroupListCreateView.as_view(), name="support-group-list-create"),
    path("groups/<int:group_id>/join/", GroupJoinView.as_view(), name="group-join"),
    path("groups/<int:group_id>/members/", GroupMembershipListView.as_view(), name="group-members"),
    path("memberships/<int:membership_id>/manage/", GroupMembershipManageView.as_view(), name="group-membership-manage"),
    path("groups/<int:group_id>/posts/", GroupPostListCreateView.as_view(), name="group-posts"),
    path("posts/<int:post_id>/comments/", GroupCommentListCreateView.as_view(), name="group-comments"),
]
