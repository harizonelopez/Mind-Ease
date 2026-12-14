from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, TherapistProfile
from .forms import CustomUserCreationForm, CustomUserChangeForm

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = User
    ordering = ["email"]
    list_display = [
        "email",
        "first_name",
        "last_name",
        "role",
        "is_active",
        "is_staff",
    ]

    list_filter = [
        "role",
        "is_active",
        "is_staff",
    ]

    search_fields = [
        "email",
        "first_name",
        "last_name",
    ]

    fieldsets = (
        (None, {
            "fields": ("email", "password")
        }),
        ("Personal information", {
            "fields": (
                "first_name",
                "last_name",
                "profile_picture",
                "phone_number",
                "bio",
                "date_of_birth",
            )
        }),
        ("Permissions", {
            "fields": (
                "role",
                "is_active",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",
            )
        }),
        ("Important dates", {
            "fields": (
                "last_login",
                "date_joined",
                "created_at",
                "updated_at",
            )
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "email",
                "first_name",
                "last_name",
                "role",
                "password1",
                "password2",
            ),
        }),
    )

    readonly_fields = [
        "last_login",
        "date_joined",
        "created_at",
        "updated_at",
    ]


@admin.register(TherapistProfile)
class TherapistProfileAdmin(admin.ModelAdmin):
    list_display = [
        "user",
        "professional_title",
        "specialization",
        "license_number",
        "application_status",
        "is_verified",
        "is_accepting_appointments",
    ]

    list_filter = [
        "is_verified",
        "is_accepting_appointments",
        "specialization",
        "application_status",
    ]

    search_fields = [
        "user__email",
        "user__first_name",
        "user__last_name",
        "license_number",
    ]

    readonly_fields = [
        "application_status",
        "is_verified",
        "is_accepting_appointments",
        "created_at",
        "updated_at"
    ]

    actions = [
        "approve_therapists",
        "reject_therapists",
    ]

    @admin.action(description="Approve selected therapist applications")
    def approve_therapists(self, request, queryset):
        approved_count = 0
        for profile in queryset.select_related("user"):
            profile.application_status = TherapistProfile.ApplicationStatus.APPROVED
            profile.is_verified = True
            profile.is_accepting_appointments = True
            profile.save(
                update_fields=[
                    "is_verified",
                    "is_accepting_appointments",
                    "updated_at",
                    "application_status"
                ]
            )

            profile.user.role = User.Role.THERAPIST
            profile.user.save(update_fields=["role"])

            approved_count += 1
        self.message_user(request, f"{approved_count} therapist application(s) approved.")

    @admin.action(description="Reject selected therapist applications")
    def reject_therapists(self, request, queryset):
        rejected_count = 0
        for profile in queryset.select_related("user"):
            profile.application_status = TherapistProfile.ApplicationStatus.REJECTED
            profile.is_verified = False
            profile.is_accepting_appointments = False
            profile.save(
                update_fields=[
                    "is_verified",
                    "is_accepting_appointments",
                    "updated_at",
                    "application_status"
                ]
            )

            profile.user.role = User.Role.USER
            profile.user.save(update_fields=["role"])

            rejected_count += 1
        self.message_user(request, f"{rejected_count} therapist application(s) rejected.")
