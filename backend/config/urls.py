from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("core.urls")),
    path("api/mood/", include("mood.urls")),
    path("api-auth/", include("rest_framework.urls")),
    path("api/journal/", include("journal.urls")),
    path("api/resources/", include("resources.urls")),
    path("api/community/", include("community.urls")),
    path("api/chatbot/", include("chatbot.urls")),
]