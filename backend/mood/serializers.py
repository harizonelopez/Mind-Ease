from rest_framework import serializers
from .models import MoodEntry


class MoodEntrySerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = MoodEntry
        fields = [
            "id",
            "user",
            "mood",
            "note",
            "created_at",
            "updated_at"
        ]
        read_only_fields = [
            "id",
            "user",
            "created_at",
            "updated_at"
        ]
