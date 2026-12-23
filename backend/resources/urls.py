from django.urls import path
from .views import (
    ResourceListView,
    ResourceCategoryListView,
    ResourceDetailView
)

urlpatterns = [
    path("", ResourceListView.as_view(), name="resource-list"),
    path("categories/", ResourceCategoryListView.as_view(), name="resource-categories"),
    path("<int:pk>/", ResourceDetailView.as_view(), name="resource-detail")
]
