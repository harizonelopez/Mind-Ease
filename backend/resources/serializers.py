from rest_framework import serializers
from .models import ResourceCategory, Resource


class ResourceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ResourceCategory
        fields = [
            "id",
            "name",
            "description",
        ]


class ResourceSerializer(serializers.ModelSerializer):
    category = ResourceCategorySerializer(read_only=True)
    class Meta:
        model = Resource
        fields = [
            "id",
            "category",
            "title",
            "description",
            "resource_type",
            "content",
            "external_url",
            "audio_file",
            "video_file",
            "thumbnail",
            "thumbnail_file",
            "created_at",
            "updated_at",
        ]
