from datetime import datetime, timedelta

from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from habits.services import send_telegram_message


# Периодическая фоновая задача Celery, которая запускается каждую минуту по расписанию Celery Beat
@shared_task
def send_habit_reminders() -> None:
    """Находит привычки, время выполнения которых наступило, и отправляет напоминания в Telegram."""
    # Получаем текущие локальные дату и время с учётом часового пояса из settings.TIME_ZONE
    now: datetime = timezone.localtime(timezone.now())
    current_time = now.time().replace(second=0, microsecond=0)
    today = now.date()

    # Выбираем только полезные (или все активные) привычки, у которых:
    # 1. Время выполнения (часы и минуты) совпадает с текущей минутой
    # 2. У владельца привычки заполнен tg_chat_id в профиле
    habits = (
        Habit.objects.select_related("user", "related_habit")
        .filter(
            time__hour=current_time.hour,
            time__minute=current_time.minute,
            user__tg_chat_id__isnull=False,
        )
        .exclude(user__tg_chat_id="")
    )

    for habit in habits:
        # Учитываем периодичность привычки (раз в 1..7 дней):
        # если добавим поле last_sent (или считаем от даты создания), проверяем, пора ли отправлять сегодня
        if hasattr(habit, "last_sent") and habit.last_sent is not None:
            next_send_date = habit.last_sent + timedelta(days=habit.periodicity)
            if today < next_send_date:
                continue

        # Формируем текст вознаграждения или связанной приятной привычки для мотивации пользователя
        reward_text: str = ""
        if habit.reward:
            reward_text = f"\nВознаграждение после выполнения: {habit.reward}"
        elif habit.related_habit:
            reward_text = f"\nПриятная привычка после выполнения: {habit.related_habit.action}"

        # Собираем понятное и дружелюбное сообщение-напоминание
        message: str = (
            f"Напоминание о привычке!\n"
            f"Я буду {habit.action} в {habit.time.strftime('%H:%M')} в {habit.place}.\n"
            f"Время на выполнение: {habit.time_to_complete} сек."
            f"{reward_text}"
        )

        # Отправляем сообщение через сервисный слой Telegram
        is_sent: bool = send_telegram_message(chat_id=str(habit.user.tg_chat_id), text=message)

        # Если сообщение успешно доставлено и у модели есть поле last_sent — обновляем дату отправки
        if is_sent and hasattr(habit, "last_sent"):
            habit.last_sent = today
            habit.save(update_fields=["last_sent"])
