
import logging
from rest_framework.response import Response
from rest_framework import generics, status
from .models import Conversation, Message
from .serializers import MessageSerializer
from apps.ai_engine.services import (
    generate_ai_response,
    generate_conversation_title,
)
logger = logging.getLogger(__name__)
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from .serializers import UserRegistrationSerializer
from apps.ai_engine.services import generate_ai_response

from .serializers import (
    ConversationSerializer,
    ConversationDetailSerializer,
    MessageSerializer
)

class ConversationListCreateView(generics.ListCreateAPIView):
    serializer_class = ConversationSerializer

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ConversationDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = ConversationDetailSerializer

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user)

class MessageCreateView(generics.CreateAPIView):

    serializer_class = MessageSerializer

    def create(self, request, *args, **kwargs):

        conversation_id = self.kwargs['conversation_id']

        # 1. Find the conversation
        try:
            conversation = get_object_or_404(
                Conversation,
                id=conversation_id,
                user=request.user
            )
        except Conversation.DoesNotExist:
            return Response(
                {"error": "Conversation not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # 2. Validate user message
        content = request.data.get('message', '')

        if not isinstance(content, str) or not content.strip():
            return Response(
                {"error": "Message cannot be empty"},
                status=status.HTTP_400_BAD_REQUEST
            )

        content = content.strip()

        # 3. Retrieve previous conversation history
        previous_messages = list(
            conversation.messages.order_by('created_at').values(
                'role',
                'content'
            )
        )
        # Generate a title only for the first user message
        is_first_message = not conversation.messages.filter(
            role='user'
        ).exists()

        # Keep the most recent 20 messages as context
        previous_messages = previous_messages[-20:]

        # 4. Save user message
        user_message = Message.objects.create(
            conversation=conversation,
            role='user',
            content=content
        )

        if is_first_message:
            try:
                generated_title = generate_conversation_title(content)

                conversation.title = generated_title[:255]
                conversation.save()

            except Exception:
                logger.exception("Conversation title generation failed.")
                conversation.save()

        else:
            conversation.save()

        # 5. Prepare conversation history for Groq
        conversation_messages = [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in previous_messages
        ]

        conversation_messages.append({
            "role": "user",
            "content": content
        })

        # 6. Generate AI response
        try:
            ai_response = generate_ai_response(
                conversation_messages
            )

            if not ai_response or not ai_response.strip():
                raise ValueError("AI returned an empty response.")

        except Exception:
            logger.exception("AI response generation failed.")

            return Response(
                {
                    "error": (
                        "AI service is temporarily unavailable. "
                        "Your message was saved. Please try again."
                    )
                },
                status=status.HTTP_502_BAD_GATEWAY
            )

        # 7. Save assistant response
        assistant_message = Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=ai_response.strip()
        )

        conversation.save()

        # 8. Return both messages
        return Response(
            {
                "user_message": MessageSerializer(
                    user_message
                ).data,

                "assistant_message": MessageSerializer(
                    assistant_message
                ).data
            },
            status=status.HTTP_201_CREATED
        )

class UserRegistrationView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]