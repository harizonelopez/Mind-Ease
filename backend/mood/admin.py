from django.contrib import admin
from .models import MoodEntry

@admin.register(MoodEntry)
class MoodEntryAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "user",
        "mood",
        "created_at",
    ]
    list_filter = [
        "mood",
        "created_at",
    ]
    search_fields = [
        "user__email",
        "note",
    ]
    readonly_fields = [
        "created_at",
        "updated_at",
    ]

    ordering = ["-created_at"]
    list_per_page = 25
    date_hierarchy = "created_at"
