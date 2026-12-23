from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Resource, ResourceCategory
from .serializers import ResourceSerializer, ResourceCategorySerializer


class ResourceCategoryListView(generics.ListAPIView):
    serializer_class = ResourceCategorySerializer
    permission_classes = [IsAuthenticated]
    queryset = ResourceCategory.objects.all()


class ResourceListView(generics.ListAPIView):
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Resource.objects.filter(is_published=True).select_related("category")
        category_id = self.request.query_params.get("category")
        resource_type = self.request.query_params.get("type")

        if category_id:
            queryset = queryset.filter(category_id=category_id)

        if resource_type:
            queryset = queryset.filter(resource_type=resource_type.upper())

        return queryset


class ResourceDetailView(generics.RetrieveAPIView):
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Resource.objects.filter(
            is_published=True
        ).select_related("category")

