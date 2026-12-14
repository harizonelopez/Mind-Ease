from django.contrib import admin
from .models import SupportGroup, GroupMembership, GroupPost, GroupComment


@admin.register(SupportGroup)
class SupportGroupAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "name",
        "created_by",
        "is_private",
        "is_active",
        "created_at",
    ]
    list_filter = ["is_private", "is_active", "created_at"]
    search_fields = ["name", "description", "created_by__email"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]
    list_per_page = 25


@admin.register(GroupMembership)
class GroupMembershipAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "group",
        "user",
        "status",
        "role",
        "joined_at",
    ]
    list_filter = ["status", "role", "joined_at"]
    search_fields = ["group__name", "user__email"]
    readonly_fields = ["joined_at"]
    list_per_page = 25


@admin.register(GroupPost)
class GroupPostAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "group",
        "author",
        "is_hidden",
        "created_at",
    ]
    list_filter = ["is_hidden", "created_at"]
    search_fields = ["group__name", "author__email", "content"]
    readonly_fields = ["created_at", "updated_at"]
    list_per_page = 25


@admin.register(GroupComment)
class GroupCommentAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "post",
        "author",
        "is_hidden",
        "created_at",
    ]
    list_filter = ["is_hidden", "created_at"]
    search_fields = ["author__email", "content"]
    readonly_fields = ["created_at", "updated_at"]
    list_per_page = 25
