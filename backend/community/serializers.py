from rest_framework import serializers
from .models import (
    SupportGroup,
    GroupMembership,
    GroupPost,
    GroupComment
)

class SupportGroupSerializer(serializers.ModelSerializer):
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = SupportGroup
        fields = [
            "id",
            "name",
            "description",
            "is_private",
            "created_by",
            "is_active",
            "created_at",
            "updated_at"
        ]
        read_only_fields = [
            "id",
            "created_by",
            "is_active",
            "created_at",
            "updated_at"
        ]


class GroupMembershipSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    group = serializers.PrimaryKeyRelatedField(read_only=True)
    group_details = SupportGroupSerializer(source='group', read_only=True)
    user_name = serializers.SerializerMethodField()
    class Meta:
        model = GroupMembership
        fields = [
            "id",
            "group",
            "user",
            "user_name",
            "status",
            "role",
            "joined_at",
            "group_details"
        ]
        read_only_fields = [
            "id",
            "group",
            "user",
            "user_name",
            "status",
            "role",
            "joined_at",
            "group_details"
        ]

    def get_user_name(self, obj):
        full_name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return full_name or "Community Member"


class GroupPostSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(read_only=True)
    author_name = serializers.SerializerMethodField()
    class Meta:
        model = GroupPost
        fields = [
            "id",
            "group",
            "author",
            "author_name",
            "content",
            "is_hidden",
            "created_at",
            "updated_at",
            "author_profile_picture"
        ]
        read_only_fields = [
            "id",
            "group",
            "author",
            "author_name",
            "is_hidden",
            "created_at",
            "updated_at",
            "author_profile_picture"
        ]

    def get_author_name(self, obj):
        return obj.author.get_full_name() or obj.author.email

    author_profile_picture = serializers.ImageField(
        source="author.profile_picture",
        read_only=True
    )


class GroupCommentSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(read_only=True)
    author_name = serializers.SerializerMethodField()
    author_profile_picture = serializers.ImageField(
        source="author.profile_picture", read_only=True
    )

    class Meta:
        model = GroupComment
        fields = [
            "id",
            "post",
            "author",
            "author_name",
            "author_profile_picture",
            "content",
            "is_hidden",
            "created_at",
            "updated_at"
        ]
        read_only_fields = [
            "id",
            "post",
            "author",
            "author_name",
            "author_profile_picture",
            "is_hidden",
            "created_at",
            "updated_at"
        ]

    def get_author_name(self, obj):
        return obj.author.get_full_name() or obj.author.email
