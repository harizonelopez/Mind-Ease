from django.urls import path
from .views import MoodEntryListCreateView, MoodStatisticsView

urlpatterns = [
    path("entries/", MoodEntryListCreateView.as_view(), name="mood-entry-list-create"),
    path("statistics/", MoodStatisticsView.as_view(), name="mood-statistics"),
]
