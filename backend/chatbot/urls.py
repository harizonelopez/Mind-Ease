from django.urls import path
from .views import (
    ConversationListCreateView, 
    ConversationDetailView,
    SendMessageView,
    ConversationUpdateView,
    ChatMessageDeleteView,
)


urlpatterns = [
    path("conversations/", ConversationListCreateView.as_view(), name="conversation-list-create"),
    path("conversations/<int:pk>/", ConversationDetailView.as_view(), name="conversation-detail"),
    path("conversations/<int:conversation_id>/messages/", SendMessageView.as_view(), name="send-message"),
    path("conversations/<int:pk>/update/", ConversationUpdateView.as_view(), name="conversation-update"),
    path("messages/<int:pk>/", ChatMessageDeleteView.as_view(), name="chat-message-delete"),
]
