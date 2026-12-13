"""
Модульные и интеграционные тесты для приложения users.
Проверяют регистрацию пользователей, работу кастомного менеджера UserManager и получение JWT-токенов.
"""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class UserAPITestCase(APITestCase):
    """Тесты API и модели пользователей."""

    def test_create_user_and_superuser(self) -> None:
        """Проверяет создание обычного пользователя и суперпользователя через UserManager."""
        user: User = User.objects.create_user(email="simple@example.com", password="StrongPassword123!")
        self.assertEqual(user.email, "simple@example.com")
        self.assertTrue(user.check_password("StrongPassword123!"))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(str(user), "simple@example.com")

        admin: User = User.objects.create_superuser(email="admin@example.com", password="AdminPassword123!")
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_user_registration_and_login(self) -> None:
        """Проверяет регистрацию пользователя по API и выдачу пары JWT-токенов."""
        register_url: str = reverse("users:users-list")
        payload: dict[str, str] = {
            "email": "newuser@example.com",
            "password": "NewUserPass123!",
            "tg_chat_id": "987654321",
        }
        response = self.client.post(register_url, data=payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)

        login_url: str = reverse("users:login")
        login_response = self.client.post(
            login_url,
            data={"email": "newuser@example.com", "password": "NewUserPass123!"},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_response.data)
        self.assertIn("refresh", login_response.data)
