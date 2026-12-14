from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    RegisterView,
    LogoutView,
    UserProfileView,
    TherapistApplicationView,
    TherapistApplicationStatusView,
)


urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("profile/", UserProfileView.as_view(), name="profile"),
    path("therapist/apply/", TherapistApplicationView.as_view(), name="therapist-apply"),
    path("therapist/application-status/", TherapistApplicationStatusView.as_view(), name="therapist-application-status"),
]
