from django.contrib import admin
from .models import ResourceCategory, Resource


@admin.register(ResourceCategory)
class ResourceCategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "created_at"]
    search_fields = ["name", "description"]
    readonly_fields = ["created_at"]
    ordering = ["name"]
    list_per_page = 25


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "title",
        "category",
        "resource_type",
        "audio_file",
        "video_file",
        "thumbnail_file",
        "is_published",
        "created_at"
    ]
    list_filter = [
        "resource_type",
        "category",
        "is_published",
        "created_at"
    ]
    search_fields = [
        "title",
        "description",
        "content"
    ]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]
    list_per_page = 25
    date_hierarchy = "created_at"
