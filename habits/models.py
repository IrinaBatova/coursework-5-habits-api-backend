from datetime import date, time
from typing import TYPE_CHECKING

from django.conf import settings
from django.db import models

if TYPE_CHECKING:
    from users.models import User


# Модель полезной или приятной привычки по методологии книги «Атомные привычки»
class Habit(models.Model):
    """Модель привычки пользователя."""

    # Владелец (создатель) привычки; при удалении пользователя удаляются и все его привычки
    user: "models.ForeignKey[User]" = models.ForeignKey(  # type: ignore[type-arg]
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
        help_text="Создатель привычки",
    )
    # Место, в котором необходимо выполнять привычку (например, «дома», «в парке»)
    place: str = models.CharField(  # type: ignore[assignment]
        max_length=255,
        verbose_name="Место",
        help_text="Место, в котором необходимо выполнять привычку",
    )
    # Время суток, когда необходимо выполнять привычку (например, 08:30:00)
    time: time = models.TimeField(  # type: ignore[assignment]
        verbose_name="Время",
        help_text="Время, когда необходимо выполнять привычку",
    )
    # Конкретное действие, которое представляет собой привычка (например, «выпить стакан воды»)
    action: str = models.CharField(  # type: ignore[assignment]
        max_length=255,
        verbose_name="Действие",
        help_text="Действие, которое представляет собой привычка",
    )
    # Флаг, указывающий, является ли привычка приятной (вознаграждением за выполнение полезной)
    is_pleasant: bool = models.BooleanField(  # type: ignore[assignment]
        default=False,
        verbose_name="Признак приятной привычки",
        help_text="Привычка, которую можно привязать к выполнению полезной привычки",
    )
    # Ссылка на другую привычку (только приятную), которая служит наградой за выполнение текущей полезной
    related_habit: "models.ForeignKey[Habit | None]" = models.ForeignKey(  # type: ignore[type-arg]
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="main_habits",
        verbose_name="Связанная привычка",
        help_text="Приятная привычка, которая связана с выполнением полезной привычки",
    )
    # Периодичность выполнения привычки в днях (по умолчанию — каждый день, то есть раз в 1 день)
    periodicity: int = models.PositiveSmallIntegerField(  # type: ignore[assignment]
        default=1,
        verbose_name="Периодичность (в днях)",
        help_text="Периодичность выполнения привычки для напоминания в днях (от 1 до 7)",
    )
    # Текстовое вознаграждение, чем пользователь себя порадует после выполнения привычки
    reward: str | None = models.CharField(  # type: ignore[assignment]
        max_length=255,
        null=True,
        blank=True,
        verbose_name="Вознаграждение",
        help_text="Чем пользователь должен себя вознаградить после выполнения",
    )
    # Оценочное время в секундах, которое пользователь потратит на выполнение привычки (не более 120 сек)
    time_to_complete: int = models.PositiveSmallIntegerField(  # type: ignore[assignment]
        verbose_name="Время на выполнение (в секундах)",
        help_text="Время, которое предположительно потратит пользователь на выполнение привычки",
    )
    # Флаг публичности: публичные привычки видны всем авторизованным пользователям для примера
    is_public: bool = models.BooleanField(  # type: ignore[assignment]
        default=False,
        verbose_name="Признак публичности",
        help_text="Привычки можно публиковать в общий доступ",
    )
    # Когда привычка отправлялась в последний раз
    last_sent: date | None = models.DateField(  # type: ignore[assignment]
        null=True,
        blank=True,
        verbose_name="Дата последней отправки",
    )

    class Meta:
        verbose_name: str = "Привычка"
        verbose_name_plural: str = "Привычки"
        # Сортируем привычки по ID по возрастанию для стабильной работы пагинации
        ordering: tuple[str, ...] = ("id",)

    def __str__(self) -> str:
        return f"Я буду {self.action} в {self.time} в {self.place}"
