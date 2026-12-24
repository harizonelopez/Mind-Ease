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
    GroupComment
)
from .serializers import (
    SupportGroupSerializer,
    GroupMembershipSerializer,
    GroupPostSerializer,
    GroupCommentSerializer
)


class SupportGroupListCreateView(generics.ListCreateAPIView):
    serializer_class = SupportGroupSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        return SupportGroup.objects.filter(
            is_active=True
        ).filter(
            Q(is_private=False) |
            Q(
                is_private=True,
                memberships__user=user,
                memberships__status=GroupMembership.Status.APPROVED
            )
        ).distinct()

    def perform_create(self, serializer):
        group = serializer.save(created_by=self.request.user)
        GroupMembership.objects.create(
            group=group,
            user=self.request.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR
        )


class GroupJoinView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, group_id):
        group = get_object_or_404(
            SupportGroup,
            id=group_id,
            is_active=True
        )

        membership, created = GroupMembership.objects.get_or_create(
            group=group,
            user=request.user,
            defaults={
                "status": (
                    GroupMembership.Status.PENDING
                    if group.is_private
                    else GroupMembership.Status.APPROVED
                )
            }
        )

        if not created:
            if membership.status == GroupMembership.Status.REJECTED:
                membership.status = (
                    GroupMembership.Status.PENDING
                    if group.is_private
                    else GroupMembership.Status.APPROVED
                )
                membership.save(update_fields=["status"])

                return Response(
                    GroupMembershipSerializer(membership).data, 
                    status=status.HTTP_200_OK
                )

            return Response({"detail": "You already have a membership record for this group."}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            GroupMembershipSerializer(membership).data,
            status=status.HTTP_201_CREATED
        )


class MyGroupMembershipsView(generics.ListAPIView):
    serializer_class = GroupMembershipSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return GroupMembership.objects.filter(
            user=self.request.user
        ).select_related("group").order_by("-joined_at")


class GroupMembershipListView(generics.ListAPIView):
    serializer_class = GroupMembershipSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        group = get_object_or_404(
            SupportGroup,
            id=self.kwargs["group_id"],
            is_active=True
        )

        if group.created_by != self.request.user:
            return GroupMembership.objects.none()

        return GroupMembership.objects.filter(
            group=group
        ).select_related("user", "group").order_by("-joined_at")


class GroupMembershipManageView(APIView):
    permission_classes = [IsAuthenticated]
    def patch(self, request, membership_id):
        membership = get_object_or_404(GroupMembership, id=membership_id)
        if membership.group.created_by != request.user:
            return Response(
                {"detail": "Only group moderators can manage membership requests."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        new_status = request.data.get("status")
        if new_status not in [GroupMembership.Status.APPROVED, GroupMembership.Status.REJECTED]:
            return Response(
                {"detail": "Choose APPROVED or REJECTED."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if membership.status != GroupMembership.Status.PENDING:
            return Response(
                {"detail": "This membership request has already been processed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        membership.status = new_status
        membership.save(update_fields=["status"])

        return Response(GroupMembershipSerializer(membership).data)


class GroupDeleteView(APIView):
    permission_classes = [IsAuthenticated]
    def delete(self, request, group_id):
        group = get_object_or_404(SupportGroup, id=group_id)
        if group.created_by != request.user:
            return Response(
                {"detail": "Only the group creator can delete this group."}, status=status.HTTP_403_FORBIDDEN
            )

        group.delete()
        return Response(
            {"detail": "Group deleted successfully."}, status=status.HTTP_200_OK
        )


class GroupPostListCreateView(generics.ListCreateAPIView):
    serializer_class = GroupPostSerializer
    permission_classes = [IsAuthenticated]
    def get_group(self):
        return get_object_or_404(
            SupportGroup,
            id=self.kwargs["group_id"],
            is_active=True
        )

    def check_membership(self):
        return GroupMembership.objects.filter(
            group=self.get_group(),
            user=self.request.user,
            status=GroupMembership.Status.APPROVED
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
                status=status.HTTP_403_FORBIDDEN
            )

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(
            group=self.get_group(),
            author=self.request.user
        )


class GroupCommentListCreateView(generics.ListCreateAPIView):
    serializer_class = GroupCommentSerializer
    permission_classes = [IsAuthenticated]
    def get_post(self):
        return get_object_or_404(
            GroupPost,
            id=self.kwargs["post_id"],
            is_hidden=False,
            group__is_active=True
        )

    def check_membership(self):
        return GroupMembership.objects.filter(
            group=self.get_post().group,
            user=self.request.user,
            status=GroupMembership.Status.APPROVED
        ).exists()

    def get_queryset(self):
        if not self.check_membership():
            return GroupComment.objects.none()
        
        return GroupComment.objects.filter(post=self.get_post(), is_hidden=False).select_related("author")

    def create(self, request, *args, **kwargs):
        if not self.check_membership():
            return Response(
                {"detail": "You must be an approved group member to comment."},
                status=status.HTTP_403_FORBIDDEN
            )

        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(post=self.get_post(), author=self.request.user)


class GroupPostDeleteView(APIView):
    permission_classes = [IsAuthenticated]
    def delete(self, request, post_id):
        post = get_object_or_404(GroupPost, id=post_id)
        if post.author != request.user:
            return Response({"detail": "You can only delete your own posts."}, status=status.HTTP_403_FORBIDDEN)
        
        post.delete()
        return Response({"detail": "Post deleted successfully."}, status=status.HTTP_200_OK)


class GroupCommentDeleteView(APIView):
    permission_classes = [IsAuthenticated]
    def delete(self, request, comment_id):
        comment = get_object_or_404(GroupComment, id=comment_id)
        if comment.author != request.user:
            return Response({"detail": "You can only delete your own comments."}, status=status.HTTP_403_FORBIDDEN)

        comment.delete()
        return Response({"detail": "Comment deleted successfully."}, status=status.HTTP_200_OK)
