from django.contrib import admin
from .models import JournalEntry


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "user",
        "title",
        "created_at",
        "updated_at",
    ]
    search_fields = [
        "user__email",
        "title",
        "content",
    ]
    readonly_fields = [
        "created_at",
        "updated_at",
    ]

    ordering = ["-created_at"]
    list_per_page = 25
    date_hierarchy = "created_at"
