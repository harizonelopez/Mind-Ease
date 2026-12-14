from rest_framework.permissions import BasePermission
from .models import User, TherapistProfile


class IsApprovedTherapist(BasePermission):
    message = "Only approved & verified therapists can access this resource."
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        if user.role != User.Role.THERAPIST:
            return False
        profile = getattr(user, "therapist_profile", None)

        if not profile:
            return False

        return (profile.application_status == TherapistProfile.ApplicationStatus.APPROVED and profile.is_verified)
