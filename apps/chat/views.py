from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status

from .models import Conversation, Message

from .serializers import (
    ConversationSerializer,
    ConversationDetailSerializer,
    MessageSerializer
)

class ConversationListCreateView(generics.ListCreateAPIView):

    queryset = Conversation.objects.all()

    serializer_class = ConversationSerializer

class ConversationDetailView(generics.RetrieveDestroyAPIView):

    queryset = Conversation.objects.all()

    serializer_class = ConversationDetailSerializer

class MessageCreateView(generics.CreateAPIView):

    serializer_class = MessageSerializer

    def create(self, request, *args, **kwargs):

        conversation_id = self.kwargs['conversation_id']

        try:
            conversation = Conversation.objects.get(
                id=conversation_id
            )

        except Conversation.DoesNotExist:
            return Response(
                {"error": "Conversation not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        content = request.data.get('message', '').strip()

        if not content:
            return Response(
                {"error": "Message cannot be empty"},
                status=status.HTTP_400_BAD_REQUEST
            )

        message = Message.objects.create(
            conversation=conversation,
            role='user',
            content=content
        )

        conversation.save()

        serializer = self.get_serializer(message)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )