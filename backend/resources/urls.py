from django.urls import path
from .views import ResourceListView, ResourceCategoryListView

urlpatterns = [
    path("", ResourceListView.as_view(), name="resource-list"),
    path("categories/", ResourceCategoryListView.as_view(), name="resource-categories"),
]
