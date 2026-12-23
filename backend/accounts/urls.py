from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    RegisterView,
    LogoutView,
    PasswordResetView,
    UserProfileView,
    TherapistApplicationView,
    TherapistApplicationStatusView,
    ChangePasswordView,
    PublicUserProfileView
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password-reset/", PasswordResetView.as_view(), name="password-reset"),
    path("profile/", UserProfileView.as_view(), name="profile"),
    path("profile/<int:pk>/", PublicUserProfileView.as_view(), name="public-profile"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("therapist/apply/", TherapistApplicationView.as_view(), name="therapist-apply"),
    path("therapist/application-status/", TherapistApplicationStatusView.as_view(), name="therapist-application-status"),
]
