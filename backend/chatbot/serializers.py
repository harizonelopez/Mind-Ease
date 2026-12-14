from rest_framework import serializers
from .models import Conversation, ChatMessage


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = [
            "id",
            "sender",
            "content",
            "is_crisis",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "sender",
            "is_crisis",
            "created_at",
        ]


class ConversationSerializer(serializers.ModelSerializer):
    messages = ChatMessageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Conversation
        fields = [
            "id",
            "title",
            "is_active",
            "messages",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "is_active",
            "messages",
            "created_at",
            "updated_at",
        ]


class SendMessageSerializer(serializers.Serializer):
    content = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        max_length=5000,
    )

    def validate_content(self, value):
        if not value.strip():
            raise serializers.ValidationError("Message can't be empty.")
        return value


class UpdateConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = ["title"]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Conversation title can't be empty.")
        return value.strip()
