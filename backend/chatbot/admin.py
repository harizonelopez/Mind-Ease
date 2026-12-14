from django.contrib import admin
from .models import Conversation, ChatMessage


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = [
        "sender", 
        "content", 
        "is_crisis", 
        "created_at",
    ]
    can_delete = False


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "user",
        "title",
        "is_active",
        "created_at",
        "updated_at",
    ]
    list_filter = ["is_active", "created_at"]
    search_fields = ["user__email", "title"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-updated_at"]
    list_per_page = 25
    inlines = [ChatMessageInline]


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "conversation",
        "sender",
        "is_crisis",
        "created_at",
    ]
    list_filter = ["sender", "is_crisis", "created_at"]
    search_fields = [
        "content",
        "conversation__user__email",
    ]
    readonly_fields = [
        "conversation",
        "sender",
        "content",
        "is_crisis",
        "created_at",
    ]
    ordering = ["-created_at"]
    list_per_page = 25
