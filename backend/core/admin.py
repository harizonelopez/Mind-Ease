from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "patient",
        "therapist",
        "start_at",
        "end_at",
        "status",
        "created_at",
    ]

    list_filter = [
        "status",
        "start_at",
        "created_at",
    ]

    search_fields = [
        "patient__email",
        "patient__first_name",
        "patient__last_name",
        "therapist__user__email",
        "therapist__license_number",
    ]

    readonly_fields = [
        "created_at",
        "updated_at",
    ]

    ordering = ["-created_at"]

    list_per_page = 25

    date_hierarchy = "start_at"
