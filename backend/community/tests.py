from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import User
from .models import (
    SupportGroup,
    GroupMembership,
    GroupPost,
    GroupComment
)


class CommunityAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="community.user@example.com",
            password="TestPassword123!",
        )
        self.other_user = User.objects.create_user(
            email="community.other@example.com",
            password="TestPassword123!",
        )
        self.public_group = SupportGroup.objects.create(
            name="Stress Support",
            description="A group for stress management.",
            created_by=self.user,
        )
        self.private_group = SupportGroup.objects.create(
            name="Private Support",
            description="A private support group.",
            is_private=True,
            created_by=self.other_user
        )
        self.group_url = reverse("support-group-list-create")
        self.client.force_authenticate(user=self.user)

    def test_authenticated_user_can_list_public_groups(self):
        response = self.client.get(self.group_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        group_ids = [item["id"] for item in response.data["results"]]
        self.assertIn(self.public_group.id, group_ids)
        self.assertNotIn(self.private_group.id, group_ids)

    def test_approved_member_can_view_private_group(self):
        GroupMembership.objects.create(
            group=self.private_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
        )
        response = self.client.get(self.group_url)
        group_ids = [item["id"] for item in response.data["results"]]
        self.assertIn(self.private_group.id, group_ids)

    def test_group_creator_becomes_moderator(self):
        response = self.client.post(
            self.group_url,
            {
                "name": "Anxiety Support",
                "description": "A supportive community.",
                "is_private": False,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        group = SupportGroup.objects.get(name="Anxiety Support")
        membership = GroupMembership.objects.get(
            group=group,
            user=self.user,
        )
        self.assertEqual(
            membership.status,
            GroupMembership.Status.APPROVED,
        )
        self.assertEqual(
            membership.role,
            GroupMembership.Role.MODERATOR,
        )

    def test_user_can_join_public_group(self):
        url = reverse("group-join", kwargs={"group_id": self.public_group.id})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], GroupMembership.Status.APPROVED)

    def test_user_requesting_private_group_gets_pending_status(self):
        url = reverse("group-join", kwargs={"group_id": self.private_group.id})
        response = self.client.post(url)        

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], GroupMembership.Status.PENDING)

    def test_user_cannot_join_same_group_twice(self):
        url = reverse("group-join", kwargs={"group_id": self.public_group.id})
        self.client.post(url)
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_member_cannot_create_group_post(self):
        url = reverse("group-posts", kwargs={"group_id": self.public_group.id})
        response = self.client.post(url, {"content": "My first support group post."})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_approved_member_can_create_group_post(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
        )

        url = reverse("group-posts", kwargs={"group_id": self.public_group.id})
        response = self.client.post(url, {"content": "Sharing my experience."})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["author"], self.user.id)
        self.assertEqual(response.data["group"], self.public_group.id)

    def test_group_post_list_excludes_hidden_posts(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
        )
        GroupPost.objects.create(
            group=self.public_group,
            author=self.user,
            content="Visible post.",
        )
        GroupPost.objects.create(
            group=self.public_group,
            author=self.user,
            content="Hidden post.",
            is_hidden=True,
        )

        url = reverse("group-posts", kwargs={"group_id": self.public_group.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["content"], "Visible post.")

    def test_approved_member_can_comment_on_group_post(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
        )

        post = GroupPost.objects.create(
            group=self.public_group,
            author=self.user,
            content="A support group post.",
        )
        url = reverse("group-comments", kwargs={"post_id": post.id})
        response = self.client.post(url, {"content": "Thank you for sharing."})

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["author"], self.user.id)

    def test_non_member_cannot_comment_on_group_post(self):
        post = GroupPost.objects.create(
            group=self.public_group,
            author=self.other_user,
            content="A support group post.",
        )
        url = reverse("group-comments", kwargs={"post_id": post.id})
        response = self.client.post(url, {"content": "My comment."})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_access_groups(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.group_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_non_moderator_cannot_view_all_group_members(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.other_user,
            status=GroupMembership.Status.APPROVED
        )

        self.client.force_authenticate(user=self.other_user)
        url = reverse("group-members", kwargs={"group_id": self.public_group.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 0)

    def test_moderator_can_view_all_group_members(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR
        )
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.other_user,
            status=GroupMembership.Status.PENDING
        )

        url = reverse("group-members", kwargs={"group_id": self.public_group.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)

    def test_moderator_can_approve_membership_request(self):
        moderator_membership = GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR,
        )
        membership = GroupMembership.objects.create(
            group=self.public_group,
            user=self.other_user,
            status=GroupMembership.Status.PENDING,
        )

        url = reverse("group-membership-manage", kwargs={"membership_id": membership.id})
        response = self.client.patch(url, {"status": "APPROVED"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        membership.refresh_from_db()
        self.assertEqual(membership.status, GroupMembership.Status.APPROVED)

    def test_moderator_can_reject_membership_request(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR
        )
        membership = GroupMembership.objects.create(
            group=self.public_group,
            user=self.other_user,
            status=GroupMembership.Status.PENDING
        )

        url = reverse("group-membership-manage", kwargs={"membership_id": membership.id})
        response = self.client.patch(url, {"status": "REJECTED"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        membership.refresh_from_db()
        self.assertEqual(membership.status, GroupMembership.Status.REJECTED)

    def test_non_moderator_cannot_manage_membership(self):
        membership = GroupMembership.objects.create(
            group=self.public_group,
            user=self.other_user,
            status=GroupMembership.Status.PENDING
        )
        self.client.force_authenticate(user=self.other_user)

        url = reverse("group-membership-manage", kwargs={"membership_id": membership.id})
        response = self.client.patch(url, {"status": "APPROVED"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_moderator_cannot_use_invalid_membership_status(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR,
        )
        membership = GroupMembership.objects.create(
            group=self.public_group,
            user=self.other_user,
            status=GroupMembership.Status.PENDING,
        )

        url = reverse("group-membership-manage", kwargs={"membership_id": membership.id})
        response = self.client.patch(url, {"status": "CANCELLED"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_moderator_cannot_process_already_processed_request(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
            role=GroupMembership.Role.MODERATOR,
        )
        membership = GroupMembership.objects.create(
            group=self.public_group,
            user=self.other_user,
            status=GroupMembership.Status.APPROVED,
        )

        url = reverse("group-membership-manage", kwargs={"membership_id": membership.id})
        response = self.client.patch(url, {"status": "REJECTED"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_member_cannot_create_comment(self):
        post = GroupPost.objects.create(
            group=self.public_group,
            author=self.other_user,
            content="A support group post.",
        )

        url = reverse("group-comments", kwargs={"post_id": post.id})
        response = self.client.post(url, {"content": "My comment."})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_comment_list_excludes_hidden_comments(self):
        GroupMembership.objects.create(
            group=self.public_group,
            user=self.user,
            status=GroupMembership.Status.APPROVED,
        )
        post = GroupPost.objects.create(
            group=self.public_group,
            author=self.user,
            content="A support group post.",
        )
        GroupComment.objects.create(
            post=post,
            author=self.user,
            content="Visible comment.",
        )
        GroupComment.objects.create(
            post=post,
            author=self.user,
            content="Hidden comment.",
            is_hidden=True,
        )

        url = reverse("group-comments", kwargs={"post_id": post.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["content"], "Visible comment.")

    def test_non_member_cannot_list_group_posts(self):
        url = reverse("group-posts", kwargs={"group_id": self.public_group.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 0)

    def test_non_member_cannot_list_group_comments(self):
        post = GroupPost.objects.create(
            group=self.public_group,
            author=self.other_user,
            content="A support group post"
        )
        GroupComment.objects.create(
            post=post,
            author=self.other_user,
            content="A supportive comment"
        )
        url = reverse("group-comments", kwargs={"post_id": post.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 0)


class CommunityModelStringTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="community.models@example.com",
            password="TestPassword123!"
        )
        self.group = SupportGroup.objects.create(
            name="Model Test Group",
            description="Testing community model representations.",
            created_by=self.user
        )
        self.membership = GroupMembership.objects.create(
            group=self.group,
            user=self.user
        )
        self.post = GroupPost.objects.create(
            group=self.group,
            author=self.user,
            content="Testing post representation."
        )
        self.comment = GroupComment.objects.create(
            post=self.post,
            author=self.user,
            content="Testing comment representation."
        )

    def test_support_group_string_representation(self):
        self.assertEqual(
            str(self.group), "Model Test Group"
        )

    def test_group_membership_string_representation(self):
        self.assertEqual(
            str(self.membership), f"{self.user} - {self.group}"
        )

    def test_group_post_string_representation(self):
        self.assertEqual(
            str(self.post), f"Post by {self.user} in {self.group}"
        )

    def test_group_comment_string_representation(self):
        self.assertEqual(
            str(self.comment), f"Comment by {self.user} on post {self.post.id}"
        )
