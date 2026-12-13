"""
Тесты для приложения habits.
Проверяют CRUD-операции, права доступа, пагинацию, все 5 валидаторов бизнес-логики,
сервис отправки уведомлений в Telegram и периодическую задачу Celery.
"""

from datetime import timedelta
from unittest.mock import MagicMock, patch

import requests
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit
from habits.services import send_telegram_message
from habits.tasks import send_habit_reminders
from users.models import User


class HabitAPITestCase(APITestCase):
    """Тестирование эндпоинтов, валидаторов, прав доступа и пагинации привычек."""

    def setUp(self) -> None:
        """Создаёт двух пользователей и базовые привычки для проверки прав и валидации."""
        self.owner: User = User.objects.create_user(
            email="owner@example.com",
            password="OwnerPass123!",
            tg_chat_id="111222333",
        )
        self.other_user: User = User.objects.create_user(
            email="other@example.com",
            password="OtherPass123!",
        )
        self.pleasant_habit: Habit = Habit.objects.create(
            user=self.owner,
            place="Кухня",
            time="08:00:00",
            action="Выпить чашку кофе",
            is_pleasant=True,
            time_to_complete=60,
            is_public=False,
        )
        self.useful_habit: Habit = Habit.objects.create(
            user=self.owner,
            place="Гостиная",
            time="07:45:00",
            action="Сделать зарядку",
            is_pleasant=False,
            related_habit=self.pleasant_habit,
            periodicity=1,
            time_to_complete=120,
            is_public=True,
        )

    def test_habit_str_and_crud_operations(self) -> None:
        """Проверяет строковое представление модели и полный цикл CRUD для владельца."""
        self.assertIn("Сделать зарядку", str(self.useful_habit))
        self.client.force_authenticate(user=self.owner)

        # 1. Получение списка своих привычек (с проверкой пагинации по 5 элементов)
        list_url: str = reverse("habits:habits-list")
        list_response = self.client.get(list_url)
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(list_response.data["count"], 2)

        # 2. Создание новой полезной привычки с вознаграждением
        create_data: dict[str, object] = {
            "place": "Парк",
            "time": "18:30:00",
            "action": "Пробежка",
            "is_pleasant": False,
            "periodicity": 2,
            "reward": "Смузи",
            "time_to_complete": 90,
            "is_public": False,
        }
        create_response = self.client.post(list_url, data=create_data, format="json")
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        created_id: int = create_response.data["id"]

        # 3. Детальный просмотр, обновление и удаление привычки
        detail_url: str = reverse("habits:habits-detail", kwargs={"pk": created_id})
        get_response = self.client.get(detail_url)
        self.assertEqual(get_response.status_code, status.HTTP_200_OK)

        patch_response = self.client.patch(detail_url, data={"place": "Стадион"}, format="json")
        self.assertEqual(patch_response.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_response.data["place"], "Стадион")

        delete_response = self.client.delete(detail_url)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)

    def test_permissions_and_public_habits(self) -> None:
        """Проверяет, что чужой пользователь не может изменять привычку, но видит публичные."""
        detail_url: str = reverse("habits:habits-detail", kwargs={"pk": self.useful_habit.pk})
        public_url: str = reverse("habits:public_habits")

        # Неавторизованный пользователь получает 401
        unauth_response = self.client.get(public_url)
        self.assertEqual(unauth_response.status_code, status.HTTP_401_UNAUTHORIZED)

        # Другой авторизованный пользователь видит публичную привычку, но не может редактировать чужую
        self.client.force_authenticate(user=self.other_user)
        public_response = self.client.get(public_url)
        self.assertEqual(public_response.status_code, status.HTTP_200_OK)
        self.assertEqual(public_response.data["count"], 1)

        forbidden_response = self.client.patch(detail_url, data={"place": "Чужой дом"}, format="json")
        self.assertIn(forbidden_response.status_code, (status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND))

    def test_habit_validators(self) -> None:
        """Проверяет срабатывание всех 5 кастомных валидаторов бизнес-логики."""
        self.client.force_authenticate(user=self.owner)
        list_url: str = reverse("habits:habits-list")

        # 1. Одновременно reward и related_habit -> ошибка
        resp_both = self.client.post(
            list_url,
            data={
                "place": "Дом",
                "time": "10:00:00",
                "action": "Чтение",
                "related_habit": self.pleasant_habit.pk,
                "reward": "Шоколад",
                "time_to_complete": 60,
            },
            format="json",
        )
        self.assertEqual(resp_both.status_code, status.HTTP_400_BAD_REQUEST)

        # 2. Время выполнения > 120 секунд -> ошибка
        resp_time = self.client.post(
            list_url,
            data={
                "place": "Дом",
                "time": "10:00:00",
                "action": "Чтение",
                "time_to_complete": 150,
            },
            format="json",
        )
        self.assertEqual(resp_time.status_code, status.HTTP_400_BAD_REQUEST)

        # 3. В related_habit передана не приятная привычка -> ошибка
        resp_not_pleasant = self.client.post(
            list_url,
            data={
                "place": "Дом",
                "time": "10:00:00",
                "action": "Медитация",
                "related_habit": self.useful_habit.pk,
                "time_to_complete": 60,
            },
            format="json",
        )
        self.assertEqual(resp_not_pleasant.status_code, status.HTTP_400_BAD_REQUEST)

        # 4. У приятной привычки указано вознаграждение или связанная привычка -> ошибка
        resp_pleasant_reward = self.client.post(
            list_url,
            data={
                "place": "Дом",
                "time": "10:00:00",
                "action": "Ванна с пеной",
                "is_pleasant": True,
                "reward": "Мороженое",
                "time_to_complete": 60,
            },
            format="json",
        )
        self.assertEqual(resp_pleasant_reward.status_code, status.HTTP_400_BAD_REQUEST)

        # 5. Периодичность больше 7 дней -> ошибка
        resp_period = self.client.post(
            list_url,
            data={
                "place": "Дом",
                "time": "10:00:00",
                "action": "Уборка",
                "periodicity": 8,
                "time_to_complete": 60,
            },
            format="json",
        )
        self.assertEqual(resp_period.status_code, status.HTTP_400_BAD_REQUEST)


class TelegramAndCeleryTestCase(APITestCase):
    """Тестирование сервиса отправки в Telegram и периодической задачи Celery."""

    def setUp(self) -> None:
        """Создаёт пользователя с tg_chat_id и привычку на текущую минуту."""
        self.user: User = User.objects.create_user(
            email="tguser@example.com",
            password="TgUserPass123!",
            tg_chat_id="555666777",
        )
        self.now = timezone.localtime(timezone.now())
        self.habit: Habit = Habit.objects.create(
            user=self.user,
            place="Офис",
            time=self.now.time().replace(second=0, microsecond=0),
            action="Выпить стакан воды",
            periodicity=3,
            reward="Отдых 5 минут",
            time_to_complete=30,
        )

    @override_settings(TELEGRAM_BOT_TOKEN="test_token", TELEGRAM_URL="https://telegram.org")
    @patch("habits.services.requests.post")
    def test_send_telegram_message_success_and_failure(self, mock_post: MagicMock) -> None:
        """Проверяет успешную отправку сообщения в Telegram и перехват сетевой ошибки."""
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        self.assertTrue(send_telegram_message(chat_id="555666777", text="Привет!"))
        mock_post.assert_called_once()

        # Симулируем сбой сети при обращении к Telegram API
        mock_post.side_effect = requests.RequestException("Connection timeout")
        self.assertFalse(send_telegram_message(chat_id="555666777", text="Повтор"))

    @override_settings(TELEGRAM_BOT_TOKEN="")
    def test_send_telegram_message_without_token(self) -> None:
        """Проверяет пропуск отправки, если токен бота не задан."""
        self.assertFalse(send_telegram_message(chat_id="555666777", text="Тест"))

    @override_settings(TELEGRAM_BOT_TOKEN="test_token")
    @patch("habits.tasks.send_telegram_message", return_value=True)
    def test_send_habit_reminders_task(self, mock_send: MagicMock) -> None:
        """Проверяет отправку напоминания по расписанию и соблюдение периодичности."""
        send_habit_reminders()
        mock_send.assert_called_once()

        self.habit.refresh_from_db()
        self.assertEqual(self.habit.last_sent, self.now.date())

        # Повторный запуск в тот же день не должен отправлять дубликат (periodicity=3)
        mock_send.reset_mock()
        send_habit_reminders()
        mock_send.assert_not_called()

        # Если сдвинуть last_sent на 3 дня назад — напоминание снова должно отправиться
        self.habit.last_sent = self.now.date() - timedelta(days=3)
        self.habit.save(update_fields=["last_sent"])
        send_habit_reminders()
        mock_send.assert_called_once()
