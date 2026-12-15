"""
Конфигурация приложения habits (трекер полезных и приятных привычек).
"""

from django.apps import AppConfig


class HabitsConfig(AppConfig):
    """Класс конфигурации приложения habits."""

    # Тип первичного ключа по умолчанию для всех моделей этого приложения
    default_auto_field: str = "django.db.models.BigAutoField"

    # Системное имя приложения в проекте Django
    name: str = "habits"

    # Человекочитаемое название приложения в административной панели (/admin/)
    verbose_name: str = "Привычки"
