"""
Конфигурация административной панели Django для приложения habits.
Позволяет просматривать, фильтровать и редактировать привычки пользователей в /admin/.
"""

from django.contrib import admin

from habits.models import Habit


# Регистрируем модель Habit в панели администратора с настройкой отображения списка
@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    """Настройки отображения модели Habit в административной панели."""

    # Поля, отображаемые в таблице списка привычек
    list_display: tuple[str, ...] = (
        "id",
        "user",
        "action",
        "place",
        "time",
        "is_pleasant",
        "periodicity",
        "time_to_complete",
        "is_public",
        "last_sent",
    )

    # Поля для боковой панели фильтрации в админке
    list_filter: tuple[str, ...] = ("is_pleasant", "is_public", "periodicity")

    # Поля, по которым работает строка поиска
    search_fields: tuple[str, ...] = ("action", "place", "user__email")

    # Сортировка записей по умолчанию (по id в порядке возрастания)
    ordering: tuple[str, ...] = ("id",)
