from django.conf import settings
from django.db import models


# Модель полезной или приятной привычки по методологии книги «Атомные привычки»
class Habit(models.Model):
    """Модель привычки пользователя."""

    # Владелец (создатель) привычки; при удалении пользователя удаляются и все его привычки
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
        help_text="Создатель привычки",
    )
    # Место, в котором необходимо выполнять привычку (например, «дома», «в парке»)
    place = models.CharField(
        max_length=255,
        verbose_name="Место",
        help_text="Место, в котором необходимо выполнять привычку",
    )
    # Время суток, когда необходимо выполнять привычку (например, 08:30:00)
    time = models.TimeField(
        verbose_name="Время",
        help_text="Время, когда необходимо выполнять привычку",
    )
    # Конкретное действие, которое представляет собой привычка (например, «выпить стакан воды»)
    action = models.CharField(
        max_length=255,
        verbose_name="Действие",
        help_text="Действие, которое представляет собой привычка",
    )
    # Флаг, указывающий, является ли привычка приятной (вознаграждением за выполнение полезной)
    is_pleasant = models.BooleanField(
        default=False,
        verbose_name="Признак приятной привычки",
        help_text="Привычка, которую можно привязать к выполнению полезной привычки",
    )
    # Ссылка на другую привычку (только приятную), которая служит наградой за выполнение текущей полезной
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="main_habits",
        verbose_name="Связанная привычка",
        help_text="Приятная привычка, которая связана с выполнением полезной привычки",
    )
    # Периодичность выполнения привычки в днях (по умолчанию — каждый день, то есть раз в 1 день)
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Периодичность (в днях)",
        help_text="Периодичность выполнения привычки для напоминания в днях (от 1 до 7)",
    )
    # Текстовое вознаграждение, чем пользователь себя порадует после выполнения привычки
    reward = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name="Вознаграждение",
        help_text="Чем пользователь должен себя вознаградить после выполнения",
    )
    # Оценочное время в секундах, которое пользователь потратит на выполнение привычки (не более 120 сек)
    time_to_complete = models.PositiveSmallIntegerField(
        verbose_name="Время на выполнение (в секундах)",
        help_text="Время, которое предположительно потратит пользователь на выполнение привычки",
    )
    # Флаг публичности: публичные привычки видны всем авторизованным пользователям для примера
    is_public = models.BooleanField(
        default=False,
        verbose_name="Признак публичности",
        help_text="Привычки можно публиковать в общий доступ",
    )

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        # Сортируем привычки по ID по возрастанию для стабильной работы пагинации
        ordering = ("id",)

    def __str__(self) -> str:
        return f"Я буду {self.action} в {self.time} в {self.place}"
