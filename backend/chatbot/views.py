import os
import json
from urllib.error import URLError
from urllib.request import Request, urlopen
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Conversation, ChatMessage
from .serializers import (
    ConversationSerializer,
    SendMessageSerializer,
    ChatMessageSerializer,
    UpdateConversationSerializer
)
from .crisis import detect_crisis, CRISIS_RESPONSE
from django.db.models import Q
from resources.models import Resource


OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

SYSTEM_PROMPT = """
You are MindEase AI, a compassionate mental health and wellness support assistant.

Your responsibilities:
- Listen empathetically and respond without judgment.
- Help users understand and express their emotions.
- Offer practical, safe general wellness and stress-management suggestions.
- Encourage healthy coping strategies.
- Encourage users to seek support from qualified mental health professionals when appropriate.
- Never claim to be a licensed therapist, psychologist or doctor.
- Never diagnose mental health conditions or prescribe medication.
- Never encourage self-harm, suicide, violence or harmful behaviour.
- If someone expresses immediate danger or possible self-harm, encourage them to contact emergency services, visit the nearest hospital and reach out to a trusted person immediately.

Keep responses conversational, supportive, clear and reasonably concise.
You are an AI support assistant, not a replacement for professional mental healthcare.
"""


def get_relevant_resources(query):
    #  Retrieve & rank published wellness resources by relevance
    stop_words = {
        "what", "when", "where", "which", "who", "whom",
        "how", "why", "can", "could", "would", "should",
        "the", "and", "for", "with", "from", "that",
        "this", "have", "has", "are", "was", "were",
        "you", "your", "about", "tell", "me", "please",
        "some", "any", "help", "according", "mindEase",
        "resources", "resource"
    }
    keywords = {
        word.lower().strip(".,!?;:") for word in query.split()
        if len(word.strip(".,!?;:")) >= 4 and word.lower().strip(".,!?;:") not in stop_words
    }

    if not keywords:
        return ""

    search_query = Q()
    for keyword in keywords:
        search_query |= (
            Q(title__icontains=keyword) | 
            Q(description__icontains=keyword) | 
            Q(content__icontains=keyword) | 
            Q(category__name__icontains=keyword)
        )

    resources = (
        Resource.objects
        .filter(is_published=True)
        .filter(search_query)
        .select_related("category")
        .distinct()
    )

    ranked_resources = []
    for resource in resources:
        title = resource.title.lower()
        category = resource.category.name.lower()
        description = resource.description.lower()
        content = resource.content.lower()

        score = 0
        for keyword in keywords:
            if keyword in title:
                score += 3

            if keyword in category:
                score += 3

            if keyword in description:
                score += 2

            if keyword in content:
                score += 1

        if score > 0:
            ranked_resources.append((score, resource))

    ranked_resources.sort(key=lambda item: (item[0], item[1].created_at), reverse=True)

    context = []
    for score, resource in ranked_resources[:3]:
        context.append(
            f"Title: {resource.title}\n"
            f"Category: {resource.category.name}\n"
            f"Description: {resource.description}\n"
            f"Content: {resource.content}"
        )

    return "\n\n".join(context)


def generate_ai_response(conversation):
    #  Generate an assistant response using the local Ollama model
    recent_messages = list(
        ChatMessage.objects.filter(conversation=conversation).order_by("-created_at", "-id")[:12]
    )
    recent_messages.reverse()
    latest_user_message = next(
        (
            message.content for message in recent_messages
            if message.sender == ChatMessage.Sender.USER
        ), ""
    )
    resource_context = get_relevant_resources(latest_user_message)
    system_prompt = SYSTEM_PROMPT

    if resource_context:
        system_prompt += f"""

    Use the following published MindEase resources as reference material
    when they are relevant to the user's question.

    RESOURCE MATERIAL:
    {resource_context}

    Instructions:
    - Prioritize relevant information from these resources.
    - Do not invent information or claim a resource says something it does not.
    - If the resources do not answer the question, clearly acknowledge that.
    - Use general knowledge only as supplementary information.
    """

    messages = [{"role": "system", "content": system_prompt}]
    for message in recent_messages:
        if message.sender == ChatMessage.Sender.USER:
            role = "user"
        elif message.sender == ChatMessage.Sender.ASSISTANT:
            role = "assistant"
        else:
            continue

        messages.append({"role": role, "content": message.content})

    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False
    }

    request = Request(
        url=f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urlopen(request, timeout=240) as response:
        result = json.loads(response.read().decode("utf-8"))

    assistant_content = result.get("message", {}).get("content", "").strip()
    if not assistant_content:
        raise ValueError("The AI model returned an empty response.")

    return assistant_content


class ConversationListCreateView(generics.ListCreateAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user).prefetch_related("messages")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ConversationDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user).prefetch_related("messages")


class SendMessageView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, conversation_id):
        conversation = get_object_or_404(
            Conversation,
            pk=conversation_id,
            user=request.user,
            is_active=True
        )
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        content = serializer.validated_data["content"]
        crisis_detected = detect_crisis(content)

        user_message = ChatMessage.objects.create(
            conversation=conversation,
            sender=ChatMessage.Sender.USER,
            content=content,
            is_crisis=crisis_detected
        )
        assistant_message = None

        if crisis_detected:
            # Crisis messages bypass the AI model
            assistant_message = ChatMessage.objects.create(
                conversation=conversation,
                sender=ChatMessage.Sender.ASSISTANT,
                content=CRISIS_RESPONSE,
                is_crisis=True
            )

        else:
            try:
                ai_content = generate_ai_response(conversation)
                assistant_message = ChatMessage.objects.create(
                    conversation=conversation,
                    sender=ChatMessage.Sender.ASSISTANT,
                    content=ai_content,
                    is_crisis=False
                )

            except (URLError, TimeoutError, ValueError, json.JSONDecodeError):
                conversation.save(update_fields=["updated_at"])
                return Response(
                    {
                        "detail": ("The AI assistant is temporarily unavailable. " "Try again shortly."),
                        "crisis_detected": False,
                        "user_message": ChatMessageSerializer(user_message).data,
                        "assistant_message": None
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
        
        conversation.save(update_fields=["updated_at"])

        return Response(
            {
                "crisis_detected": crisis_detected,
                "user_message": ChatMessageSerializer(user_message).data,
                "assistant_message": (
                    ChatMessageSerializer(assistant_message).data
                    if assistant_message else None
                )
            },
            status=status.HTTP_201_CREATED
        )


class ConversationUpdateView(generics.UpdateAPIView):
    serializer_class = UpdateConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user)


class ChatMessageDeleteView(generics.DestroyAPIView):
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ChatMessage.objects.filter(conversation__user=self.request.user)
