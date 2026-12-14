from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Conversation, ChatMessage
from .crisis import detect_crisis, CRISIS_RESPONSE
from unittest.mock import patch, Mock, MagicMock
import json
from resources.models import Resource, ResourceCategory
from .views import get_relevant_resources, generate_ai_response
from urllib.error import URLError
from .serializers import SendMessageSerializer
from rest_framework.exceptions import ValidationError


User = get_user_model()

class CrisisDetectionTests(APITestCase):
    def test_detects_crisis_phrases(self):
        self.assertTrue(detect_crisis("I want to end my life."))
        self.assertTrue(detect_crisis("I have been thinking about suicide."))

    def test_does_not_flag_normal_messages(self):
        self.assertFalse(detect_crisis("I have been feeling stressed about exams."))


class SendMessageTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="chatuser@example.com",
            password="TestPassword123!",
        )
        self.client.force_authenticate(user=self.user)
        self.conversation = Conversation.objects.create(
            user=self.user,
            title="My first conversation"
        )

        self.url = reverse("send-message", kwargs={"conversation_id": self.conversation.id})

    @patch("chatbot.views.generate_ai_response", return_value="I'm sorry you're feeling stressed. I'm here to listen.")
    def test_normal_message_is_saved(self, mock_ai):
        response = self.client.post(
            self.url, 
            {"content": "I have been feeling stressed lately."}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertFalse(response.data["crisis_detected"])
        self.assertIsNotNone(response.data["assistant_message"])
        self.assertEqual(response.data["assistant_message"]["sender"], "ASSISTANT")
        self.assertEqual(response.data["assistant_message"]["content"], "I'm sorry you're feeling stressed. I'm here to listen.")
        self.assertFalse(response.data["assistant_message"]["is_crisis"])

        mock_ai.assert_called_once()

    def test_crisis_message_triggers_safety_response(self):
        response = self.client.post(
            self.url, {"content": "I want to end my life."}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data["crisis_detected"])
        self.assertEqual(ChatMessage.objects.count(), 2)

        user_message = ChatMessage.objects.get(sender=ChatMessage.Sender.USER)
        assistant_message = ChatMessage.objects.get(sender=ChatMessage.Sender.ASSISTANT)

        self.assertTrue(user_message.is_crisis)
        self.assertTrue(assistant_message.is_crisis)
        self.assertEqual(assistant_message.content, CRISIS_RESPONSE)

    def test_empty_message_is_rejected(self):
        response = self.client.post(
            self.url, {"content": "   "}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(ChatMessage.objects.count(), 0)

    def test_user_cannot_message_another_users_conversation(self):
        another_user = User.objects.create_user(
            email="anotheruser@example.com", 
            password="TestPassword123!"
        )
        another_conversation = Conversation.objects.create(user=another_user)
        url = reverse("send-message", kwargs={"conversation_id": another_conversation.id})
        response = self.client.post(
            url, {"content": "Hello"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(ChatMessage.objects.count(), 0)

    def test_user_can_delete_own_message(self):
        message = ChatMessage.objects.create(
            conversation=self.conversation,
            sender=ChatMessage.Sender.USER,
            content="I feel stressed."
        )
        url = reverse("chat-message-delete", kwargs={"pk": message.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(ChatMessage.objects.filter(pk=message.id).exists())

    def test_user_cannot_delete_another_users_message(self):
        another_user = User.objects.create_user(
            email="messageowner@example.com",
            password="TestPassword123!"
        )
        another_conversation = Conversation.objects.create(user=another_user)
        message = ChatMessage.objects.create(
            conversation=another_conversation,
            sender=ChatMessage.Sender.USER,
            content="Private message."
        )
        url = reverse("chat-message-delete", kwargs={"pk": message.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(ChatMessage.objects.filter(pk=message.id).exists())
    
    @patch("chatbot.views.generate_ai_response", side_effect=URLError("Ollama is unavailable"))
    def test_ollama_connection_failure_returns_503(self, mock_ai):
        response = self.client.post(
            self.url, {"content": "I have been feeling stressed lately."}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertFalse(response.data["crisis_detected"])
        self.assertIsNotNone(response.data["user_message"])
        self.assertIsNone(response.data["assistant_message"])
        mock_ai.assert_called_once()

    @patch("chatbot.views.generate_ai_response", side_effect=TimeoutError("Ollama request timed out"))
    def test_ollama_timeout_returns_503(self, mock_ai):
        response = self.client.post(
            self.url, {"content": "I have been feeling anxious lately."}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertFalse(response.data["crisis_detected"])
        self.assertIsNotNone(response.data["user_message"])
        self.assertIsNone(response.data["assistant_message"])
        mock_ai.assert_called_once()

    def test_whitespace_message_fails_serializer_validation(self):
        serializer = SendMessageSerializer()
        with self.assertRaises(ValidationError) as context:
            serializer.validate_content("   ")
            
        self.assertEqual(
            str(context.exception.detail[0]), "Message can't be empty."
        )


class ConversationManagementTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="conversationuser@example.com", 
            password="TestPassword123!"
        )

        self.client.force_authenticate(user=self.user)
        self.list_url = reverse("conversation-list-create")

    def test_user_can_create_conversation(self):
        response = self.client.post(
            self.list_url, {"title": "My wellness journey"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Conversation.objects.count(), 1)
        self.assertEqual(Conversation.objects.first().user, self.user)

    def test_user_can_list_own_conversations(self):
        Conversation.objects.create(
            user=self.user, 
            title="My conversation"
        )

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_user_cannot_see_another_users_conversations(self):
        another_user = User.objects.create_user(
            email="privateuser@example.com",
            password="TestPassword123!"
        )

        Conversation.objects.create(
            user=another_user,
            title="Private conversation"
        )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 0)

    def test_user_can_retrieve_conversation_with_messages(self):
        conversation = Conversation.objects.create(
            user=self.user,
            title="My conversation"
        )

        ChatMessage.objects.create(
            conversation=conversation,
            sender=ChatMessage.Sender.USER,
            content="I feel stressed.",
        )

        url = reverse("conversation-detail", kwargs={"pk": conversation.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["messages"]), 1)

    def test_user_can_delete_own_conversation(self):
        conversation = Conversation.objects.create(user=self.user)
        url = reverse("conversation-detail", kwargs={"pk": conversation.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Conversation.objects.filter(pk=conversation.id).exists()
        )

    def test_user_cannot_retrieve_another_users_conversation(self):
        another_user = User.objects.create_user(
            email="otherconversation@example.com",
            password="TestPassword123!"
        )
        conversation = Conversation.objects.create(user=another_user)
        url = reverse("conversation-detail", kwargs={"pk": conversation.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_can_rename_own_conversation(self):
        conversation = Conversation.objects.create(
            user=self.user,
            title="Old title"
        )
        url = reverse("conversation-update", kwargs={"pk": conversation.id})
        response = self.client.patch(
            url, {"title": "My wellness journey"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        conversation.refresh_from_db()
        self.assertEqual(conversation.title, "My wellness journey")

    def test_user_cannot_rename_another_users_conversation(self):
        another_user = User.objects.create_user(
            email="renameuser@example.com",
            password="TestPassword123!"
        )
        conversation = Conversation.objects.create(
            user=another_user,
            title="Private title",
        )
        url = reverse("conversation-update", kwargs={"pk": conversation.id})
        response = self.client.patch(
            url, {"title": "Changed title"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        conversation.refresh_from_db()
        self.assertEqual(conversation.title, "Private title")

    def test_empty_conversation_title_is_rejected(self):
        conversation = Conversation.objects.create(
            user=self.user,
            title="Original title",
        )
        url = reverse("conversation-update", kwargs={"pk": conversation.id})

        response = self.client.patch(
            url, {"title": "   "}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        conversation.refresh_from_db()
        self.assertEqual(conversation.title, "Original title")


class RelevantResourceTests(APITestCase):
    def setUp(self):
        self.category = ResourceCategory.objects.create(
            name="Sleep and Relaxation",
            description="Resources about healthy sleep and relaxation."
        )
        self.sleep_resource = Resource.objects.create(
            category=self.category,
            title="Improving Sleep and Practising Relaxation",
            description="Learn healthy sleep habits and improve sleep quality.",
            content="Maintain a regular sleep schedule and create a relaxing bedtime routine.",
            is_published=True,
        )
        self.unpublished_resource = Resource.objects.create(
            category=self.category,
            title="Advanced Sleep Techniques",
            description="Additional sleep guidance.",
            content="Improve your sleep habits.",
            is_published=False,
        )

    def test_retrieves_relevant_published_resource(self):
        result = get_relevant_resources("What healthy sleep habits can improve my sleep?")
        self.assertIn(self.sleep_resource.title, result)
        self.assertNotIn(self.unpublished_resource.title, result)

    def test_returns_empty_string_when_no_keywords_exist(self):
        result = get_relevant_resources("how can you help me?")
        self.assertEqual(result, "")

    def test_returns_empty_string_when_no_resource_matches(self):
        result = get_relevant_resources("What can I do about gardening?")
        self.assertEqual(result, "")

    def test_prioritises_title_matches(self):
        category = ResourceCategory.objects.create(
            name="General Wellness",
            description="General wellness information."
        )

        general_resource = Resource.objects.create(
            category=category,
            title="General Wellness Guide",
            description="Information about sleep and healthy habits.",
            content="General advice.",
            is_published=True
        )

        result = get_relevant_resources("sleep")

        self.assertLess(
            result.find(self.sleep_resource.title),
            result.find(general_resource.title),
        )


class AIResponseGenerationTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="aiuser@example.com",
            password="TestPassword123!"
        )
        self.conversation = Conversation.objects.create(
            user=self.user,
            title="AI test conversation",
        )

    @patch("chatbot.views.urlopen")
    @patch("chatbot.views.get_relevant_resources", return_value="")
    def test_generates_response_using_ollama(self, mock_resources, mock_urlopen):
        ChatMessage.objects.create(
            conversation=self.conversation,
            sender=ChatMessage.Sender.USER,
            content="How can I manage stress?"
        )

        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "message": {"content": "Try taking slow, deep breaths."}
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = mock_response
        result = generate_ai_response(self.conversation)

        self.assertEqual(result, "Try taking slow, deep breaths.")
        mock_urlopen.assert_called_once()
        mock_resources.assert_called_once()

    @patch("chatbot.views.urlopen")
    @patch("chatbot.views.get_relevant_resources", return_value="Title: Stress Management\nContent: Practice relaxation.")
    def test_includes_relevant_resources_in_system_prompt(self, mock_resources, mock_urlopen):
        ChatMessage.objects.create(
            conversation=self.conversation,
            sender=ChatMessage.Sender.USER,
            content="How can I manage stress?"
        )

        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "message": {"content": "Practice relaxation techniques."}
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = mock_response
        generate_ai_response(self.conversation)

        request = mock_urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        system_message = payload["messages"][0]["content"]

        self.assertIn("Stress Management", system_message)
        self.assertIn("Practice relaxation", system_message)
        self.assertIn("Prioritize relevant information", system_message)

    @patch("chatbot.views.urlopen")
    @patch("chatbot.views.get_relevant_resources", return_value="")
    def test_raises_error_when_ollama_returns_empty_response( self, mock_resources, mock_urlopen):
        ChatMessage.objects.create(
            conversation=self.conversation,
            sender=ChatMessage.Sender.USER,
            content="How can I manage stress?"
        )

        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "message": {"content": ""}
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = mock_response
        with self.assertRaises(ValueError):
            generate_ai_response(self.conversation)

    @patch("chatbot.views.urlopen")
    @patch("chatbot.views.get_relevant_resources", return_value="")
    def test_sends_recent_conversation_history(self, mock_resources, mock_urlopen):
        ChatMessage.objects.create(
            conversation=self.conversation,
            sender=ChatMessage.Sender.USER,
            content="I have been stressed."
        )
        ChatMessage.objects.create(
            conversation=self.conversation,
            sender=ChatMessage.Sender.ASSISTANT,
            content="What has been causing the stress?"
        )
        ChatMessage.objects.create(
            conversation=self.conversation,
            sender=ChatMessage.Sender.USER,
            content="My exams are approaching."
        )

        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "message": {"content": "Let's discuss your exams."}
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = mock_response
        generate_ai_response(self.conversation)

        request = mock_urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        messages = payload["messages"]

        self.assertEqual(messages[0]["role"], "system")
        self.assertEqual(messages[1]["role"], "user")
        self.assertEqual(messages[2]["role"], "assistant")
        self.assertEqual(messages[3]["role"], "user")
        self.assertEqual(messages[3]["content"], "My exams are approaching.")

    @patch("chatbot.views.urlopen")
    def test_skips_messages_with_unknown_sender(self, mock_urlopen):
        ChatMessage.objects.create(
            conversation=self.conversation,
            sender="UNKNOWN",
            content="This message should be skipped."
        )

        mock_response = Mock()
        mock_response.read.return_value = json.dumps({
            "message": {"content": "I can help with that."}
        }).encode("utf-8")
        mock_urlopen.return_value.__enter__.return_value = mock_response

        result = generate_ai_response(self.conversation)
        self.assertEqual(result, "I can help with that.")

        request = mock_urlopen.call_args[0][0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertNotIn("This message should be skipped.", str(payload["messages"]))


class ChatbotModelStringTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="modeltest@example.com",
            password="TestPassword123!"
        )
        self.conversation = Conversation.objects.create(
            user=self.user,
            title="Model test conversation"
        )

    def test_conversation_string_representation(self):
        self.assertEqual(
            str(self.conversation), f"Conversation {self.conversation.id} - {self.user.email}"
        )

    def test_chat_message_string_representation(self):
        message = ChatMessage.objects.create(
            conversation=self.conversation,
            sender=ChatMessage.Sender.USER,
            content="Testing model string representation."
        )

        self.assertEqual(
            str(message), f"USER message in conversation {self.conversation.id}"
        )


class SendMessageSerializerTests(APITestCase):
    def test_rejects_whitespace_only_content(self):
        serializer = SendMessageSerializer(data={"content": "     "})
        self.assertFalse(serializer.is_valid())
        self.assertIn("content", serializer.errors)
        self.assertEqual(
            str(serializer.errors["content"][0]), "This field may not be blank."
        )
