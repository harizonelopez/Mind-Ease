from django.shortcuts import get_object_or_404
from django.db.models import Q
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import (
    SupportGroup,
    GroupMembership,
    GroupPost,
    GroupComment,
)
from .serializers import (
    SupportGroupSerializer,
    GroupMembershipSerializer,
    GroupPostSerializer,
    GroupCommentSerializer,
)


class SupportGroupListCreateView(generics.ListCreateAPIView):
    serializer_class = SupportGroupSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return SupportGroup.objects.filter(
            is_active=True
        ).filter(
            Q(is_private=False) | Q(memberships__user=self.request.user, memberships__status=GroupMembership.Status.APPROVED)
        ).distinct()

    def perform_create(self, serializer):
        group = serializer.save(created_by=self.request.user)
        GroupMembership.objects.create(
            group=group,
            user=self.request.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR,
        )


class GroupJoinView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, group_id):
        group = get_object_or_404(SupportGroup, id=group_id, is_active=True)
        membership, created = GroupMembership.objects.get_or_create(
            group=group,
            user=request.user,
            defaults={
                "status": (
                    GroupMembership.Status.PENDING
                    if group.is_private
                    else GroupMembership.Status.APPROVED
                )
            },
        )

        if not created:
            return Response(
                {"detail": "You already have a membership record for this group."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(GroupMembershipSerializer(membership).data, status=status.HTTP_201_CREATED)


class GroupMembershipListView(generics.ListAPIView):
    serializer_class = GroupMembershipSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        group = get_object_or_404(
            SupportGroup,
            id=self.kwargs["group_id"],
            is_active=True,
        )
        is_moderator = GroupMembership.objects.filter(
            group=group,
            user=self.request.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR,
        ).exists()

        if is_moderator:
            return GroupMembership.objects.filter(group=group)

        return GroupMembership.objects.filter(group=group, user=self.request.user)


class GroupMembershipManageView(APIView):
    permission_classes = [IsAuthenticated]
    def patch(self, request, membership_id):
        membership = get_object_or_404(GroupMembership, id=membership_id)

        is_moderator = GroupMembership.objects.filter(
            group=membership.group,
            user=request.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR,
        ).exists()

        if not is_moderator:
            return Response(
                {"detail": "Only group moderators can manage membership requests."},
                status=status.HTTP_403_FORBIDDEN,
            )
        
        new_status = request.data.get("status")
        if new_status not in [GroupMembership.Status.APPROVED, GroupMembership.Status.REJECTED]:
            return Response(
                {"detail": "Choose APPROVED or REJECTED."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        if membership.status != GroupMembership.Status.PENDING:
            return Response(
                {"detail": "This membership request has already been processed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        membership.status = new_status
        membership.save(update_fields=["status"])

        return Response(GroupMembershipSerializer(membership).data)


class GroupPostListCreateView(generics.ListCreateAPIView):
    serializer_class = GroupPostSerializer
    permission_classes = [IsAuthenticated]
    def get_group(self):
        return get_object_or_404(
            SupportGroup,
            id=self.kwargs["group_id"],
            is_active=True,
        )

    def check_membership(self):
        return GroupMembership.objects.filter(
            group=self.get_group(),
            user=self.request.user,
            status=GroupMembership.Status.APPROVED,
        ).exists()

    def get_queryset(self):
        if not self.check_membership():
            return GroupPost.objects.none()

        return GroupPost.objects.filter(
            group=self.get_group(),
            is_hidden=False,
        ).select_related("author")

    def create(self, request, *args, **kwargs):
        if not self.check_membership():
            return Response(
                {"detail": "You must be an approved group member to post."},
                status=status.HTTP_403_FORBIDDEN,
            )

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(
            group=self.get_group(),
            author=self.request.user,
        )


class GroupCommentListCreateView(generics.ListCreateAPIView):
    serializer_class = GroupCommentSerializer
    permission_classes = [IsAuthenticated]
    def get_post(self):
        return get_object_or_404(
            GroupPost,
            id=self.kwargs["post_id"],
            is_hidden=False,
            group__is_active=True,
        )

    def check_membership(self):
        return GroupMembership.objects.filter(
            group=self.get_post().group,
            user=self.request.user,
            status=GroupMembership.Status.APPROVED,
        ).exists()

    def get_queryset(self):
        if not self.check_membership():
            return GroupComment.objects.none()
        
        return GroupComment.objects.filter(post=self.get_post(), is_hidden=False).select_related("author")

    def create(self, request, *args, **kwargs):
        if not self.check_membership():
            return Response(
                {"detail": "You must be an approved group member to comment."},
                status=status.HTTP_403_FORBIDDEN,
            )

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(post=self.get_post(), author=self.request.user)
