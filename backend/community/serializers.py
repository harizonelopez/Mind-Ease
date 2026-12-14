from rest_framework import serializers
from .models import (
    SupportGroup,
    GroupMembership,
    GroupPost,
    GroupComment,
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
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_by",
            "is_active",
            "created_at",
            "updated_at",
        ]


class GroupMembershipSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    group = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = GroupMembership
        fields = [
            "id",
            "group",
            "user",
            "status",
            "role",
            "joined_at",
        ]
        read_only_fields = [
            "id",
            "group",
            "user",
            "status",
            "role",
            "joined_at",
        ]


class GroupPostSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = GroupPost
        fields = [
            "id",
            "group",
            "author",
            "content",
            "is_hidden",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "group",
            "author",
            "is_hidden",
            "created_at",
            "updated_at",
        ]


class GroupCommentSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = GroupComment
        fields = [
            "id",
            "post",
            "author",
            "content",
            "is_hidden",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "post",
            "author",
            "is_hidden",
            "created_at",
            "updated_at",
        ]
