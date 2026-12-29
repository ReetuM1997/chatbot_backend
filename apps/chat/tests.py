from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from apps.chat.models import Conversation
from unittest.mock import patch

class UserRegistrationTest(APITestCase):

    # Test 1: User registration
    def test_user_registration(self):
        data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "Test@12345"
        }

        response = self.client.post(
            "/api/chat/register/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            User.objects.filter(username="testuser").exists()
        )

    # Test 2: Duplicate username registration
    def test_duplicate_username_registration(self):
        User.objects.create_user(
            username="testuser",
            password="Test@12345"
        )

        data = {
            "username": "testuser",
            "email": "another@example.com",
            "password": "Test@12345"
        }

        response = self.client.post(
            "/api/chat/register/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # Test 3: User login
    def test_user_login(self):
        User.objects.create_user(
            username="loginuser",
            password="Test@12345"
        )

        response = self.client.post(
            "/api/token/",
            {
                "username": "loginuser",
                "password": "Test@12345"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertNotIn("refresh", response.data)
        self.assertIn("refresh_token", response.cookies)
    def test_user_login_invalid_password(self):
        User.objects.create_user(
            username="loginuser",
            password="Test@12345"
        )

        response = self.client.post(
            "/api/token/",
            {
                "username": "loginuser",
                "password": "WrongPassword123"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    def test_create_conversation(self):
        user = User.objects.create_user(
            username="chatuser",
            password="Test@12345"
        )

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.post(
            "/api/chat/conversations/",
            {"title": "Python Learning"},
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.assertTrue(
            Conversation.objects.filter(
                title="Python Learning",
                user=user
            ).exists()
        )
    def test_user_cannot_access_another_users_conversation(self):
        user1 = User.objects.create_user(
            username="user1",
            password="Test@12345"
        )

        user2 = User.objects.create_user(
            username="user2",
            password="Test@12345"
        )

        conversation = Conversation.objects.create(
            title="Private Conversation",
            user=user1
        )

        refresh = RefreshToken.for_user(user2)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.get(
            f"/api/chat/conversations/{conversation.id}/"
        )

        self.assertEqual(response.status_code, 404)
    
    @patch(
    "apps.chat.views.generate_ai_response",
    return_value="Python decorators allow us to modify functions."
    )
    @patch(
        "apps.chat.views.generate_conversation_title",
        return_value="Python Decorators"
    )
    def test_create_message(self, mock_title, mock_ai):
        user = User.objects.create_user(
            username="messageuser",
            password="Test@12345"
        )

        conversation = Conversation.objects.create(
            title="Python Learning",
            user=user
        )

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.post(
            f"/api/chat/conversations/{conversation.id}/messages/",
            {"message": "Explain Python decorators"},
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.assertIn("user_message", response.data)
        self.assertIn("assistant_message", response.data)
    
    def test_unauthenticated_user_cannot_create_conversation(self):
        response = self.client.post(
            "/api/chat/conversations/",
            {"title": "Unauthorized Chat"},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    def test_user_can_only_see_own_conversations(self):
        user1 = User.objects.create_user(
            username="user1",
            password="Test@12345"
        )

        user2 = User.objects.create_user(
            username="user2",
            password="Test@12345"
        )

        Conversation.objects.create(
            title="User 1 Private Chat",
            user=user1
        )

        Conversation.objects.create(
            title="User 2 Private Chat",
            user=user2
        )

        refresh = RefreshToken.for_user(user1)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.get("/api/chat/conversations/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["title"],
            "User 1 Private Chat"
        )

    def test_user_can_delete_own_conversation(self):
        user = User.objects.create_user(
            username="deleteuser",
            password="Test@12345"
        )

        conversation = Conversation.objects.create(
            title="Delete This Chat",
            user=user
        )

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.delete(
            f"/api/chat/conversations/{conversation.id}/"
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            Conversation.objects.filter(id=conversation.id).exists()
        )

    def test_user_cannot_delete_another_users_conversation(self):
        user1 = User.objects.create_user(
            username="owner",
            password="Test@12345"
        )

        user2 = User.objects.create_user(
            username="otheruser",
            password="Test@12345"
        )

        conversation = Conversation.objects.create(
            title="Private Chat",
            user=user1
        )

        refresh = RefreshToken.for_user(user2)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.delete(
            f"/api/chat/conversations/{conversation.id}/"
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Conversation.objects.filter(id=conversation.id).exists()
        )

    def test_user_logout(self):
        response = self.client.post("/api/logout/")

        self.assertEqual(response.status_code, 200)

        self.assertIn("refresh_token", response.cookies)

        self.assertEqual(
            response.cookies["refresh_token"]["max-age"],
            0
        )
    def test_refresh_access_token(self):
        user = User.objects.create_user(
            username="refreshuser",
            password="Test@12345"
        )

        refresh = RefreshToken.for_user(user)

        self.client.cookies["refresh_token"] = str(refresh)

        response = self.client.post(
            "/api/token/refresh/",
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)

    def test_invalid_refresh_token(self):
        self.client.cookies["refresh_token"] = "invalid-refresh-token"

        response = self.client.post(
            "/api/token/refresh/",
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 401)
    
    def test_unauthenticated_user_cannot_send_message(self):
        user = User.objects.create_user(
            username="messageowner",
            password="Test@12345"
        )

        conversation = Conversation.objects.create(
            title="Private Chat",
            user=user
        )

        response = self.client.post(
            f"/api/chat/conversations/{conversation.id}/messages/",
            {"message": "Hello AI"},
            format="json"
        )

        self.assertEqual(response.status_code, 401)
    
    def test_user_cannot_send_message_to_another_users_conversation(self):
        user1 = User.objects.create_user(
            username="messageowner1",
            password="Test@12345"
        )

        user2 = User.objects.create_user(
            username="messageowner2",
            password="Test@12345"
        )

        conversation = Conversation.objects.create(
            title="Private Chat",
            user=user1
        )

        refresh = RefreshToken.for_user(user2)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.post(
            f"/api/chat/conversations/{conversation.id}/messages/",
            {"message": "Hello AI"},
            format="json"
        )

        self.assertEqual(response.status_code, 404)
   