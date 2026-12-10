from typing import Any

from rest_framework.serializers import ValidationError

from habits.models import Habit


# Валидатор 1: запрет одновременного выбора связанной привычки и указания вознаграждения
class RewardAndRelatedHabitValidator:
    """Проверяет, что не заполнены одновременно поля reward и related_habit."""

    requires_context: bool = True

    def __call__(self, attrs: dict[str, Any], serializer: Any = None) -> None:
        # При PATCH-запросе недостающие поля берём из существующего объекта (serializer.instance)
        instance: Habit | None = getattr(serializer, "instance", None)
        reward: str | None = attrs.get("reward", getattr(instance, "reward", None))
        related_habit: Habit | None = attrs.get(
            "related_habit", getattr(instance, "related_habit", None)
        )

        # Если оба поля заполнены одновременно — выбрасываем ошибку валидации
        if reward and related_habit:
            raise ValidationError(
                "Нельзя одновременно выбрать связанную привычку и указать вознаграждение."
            )


# Валидатор 2: ограничение времени выполнения привычки (не более 120 секунд)
class TimeToCompleteValidator:
    """Проверяет, что время выполнения привычки не превышает 120 секунд."""

    requires_context: bool = True

    def __call__(self, attrs: dict[str, Any], serializer: Any = None) -> None:
        instance: Habit | None = getattr(serializer, "instance", None)
        time_to_complete: int | None = attrs.get(
            "time_to_complete", getattr(instance, "time_to_complete", None)
        )

        if time_to_complete is not None and (time_to_complete <= 0 or time_to_complete > 120):
            raise ValidationError(
                "Время выполнения привычки должно быть больше 0 и не превышать 120 секунд."
            )


# Валидатор 3: в связанные привычки могут попадать только приятные привычки
class RelatedHabitIsPleasantValidator:
    """Проверяет, что связанная привычка имеет признак приятной (is_pleasant=True)."""

    requires_context: bool = True

    def __call__(self, attrs: dict[str, Any], serializer: Any = None) -> None:
        instance: Habit | None = getattr(serializer, "instance", None)
        related_habit: Habit | None = attrs.get(
            "related_habit", getattr(instance, "related_habit", None)
        )

        # Если связанная привычка указана, но у неё не стоит флаг is_pleasant=True — ошибка
        if related_habit and not related_habit.is_pleasant:
            raise ValidationError(
                "В связанные привычки могут попадать только привычки с признаком приятной привычки."
            )


# Валидатор 4: у приятной привычки не может быть вознаграждения или связанной привычки
class PleasantHabitValidator:
    """Проверяет, что у приятной привычки отсутствуют вознаграждение и связанная привычка."""

    requires_context: bool = True

    def __call__(self, attrs: dict[str, Any], serializer: Any = None) -> None:
        instance: Habit | None = getattr(serializer, "instance", None)
        is_pleasant: bool = attrs.get("is_pleasant", getattr(instance, "is_pleasant", False))
        reward: str | None = attrs.get("reward", getattr(instance, "reward", None))
        related_habit: Habit | None = attrs.get(
            "related_habit", getattr(instance, "related_habit", None)
        )

        if is_pleasant and (reward or related_habit):
            raise ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки."
            )


# Валидатор 5: нельзя выполнять привычку реже, чем 1 раз в 7 дней
class PeriodicityValidator:
    """Проверяет, что периодичность выполнения привычки составляет от 1 до 7 дней."""

    requires_context: bool = True

    def __call__(self, attrs: dict[str, Any], serializer: Any = None) -> None:
        instance: Habit | None = getattr(serializer, "instance", None)
        periodicity: int | None = attrs.get(
            "periodicity", getattr(instance, "periodicity", 1)
        )

        if periodicity is not None and (periodicity < 1 or periodicity > 7):
            raise ValidationError(
                "Нельзя выполнять привычку реже, чем 1 раз в 7 дней (периодичность должна быть от 1 до 7)."
            )
