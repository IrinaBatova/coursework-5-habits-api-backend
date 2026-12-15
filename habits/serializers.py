from rest_framework import serializers

from habits.models import Habit
from habits.validators import (
    PeriodicityValidator,
    PleasantHabitValidator,
    RelatedHabitIsPleasantValidator,
    RewardAndRelatedHabitValidator,
    TimeToCompleteValidator,
)


# Сериализатор для модели Habit, объединяющий преобразование данных и все 5 бизнес-валидаторов
class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор для создания, просмотра и редактирования привычек."""

    class Meta:
        model = Habit
        # Включаем в сериализацию все 10 полей модели Habit (включая id)
        fields: tuple[str, ...] = (
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "time_to_complete",
            "is_public",
        )
        # Поле user заполняется автоматически текущим авторизованным пользователем в представлении,
        # поэтому запрещаем клиенту подменять его вручную в JSON-запросе
        read_only_fields: tuple[str, ...] = ("user",)

        # Подключаем все 5 обязательных валидаторов бизнес-логики из технического задания
        validators: list[object] = [
            RewardAndRelatedHabitValidator(),
            TimeToCompleteValidator(),
            RelatedHabitIsPleasantValidator(),
            PleasantHabitValidator(),
            PeriodicityValidator(),
        ]
