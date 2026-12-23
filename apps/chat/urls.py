from django.urls import path

from .views import (
    ConversationListCreateView,
    ConversationDetailView,
    MessageCreateView
)

urlpatterns = [

    path(
        'conversations/',
        ConversationListCreateView.as_view(),
        name='conversation-list'
    ),

    path(
        'conversations/<uuid:pk>/',
        ConversationDetailView.as_view(),
        name='conversation-detail'
    ),

    path(
        'conversations/<uuid:conversation_id>/messages/',
        MessageCreateView.as_view(),
        name='message-create'
    ),

]