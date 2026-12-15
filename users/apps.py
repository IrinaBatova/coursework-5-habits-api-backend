"""
Конфигурация приложения users (управление пользователями и профилями).
"""

from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Класс конфигурации приложения users."""

    # Тип первичного ключа по умолчанию для всех моделей этого приложения
    default_auto_field: str = "django.db.models.BigAutoField"

    # Системное имя приложения в проекте Django
    name: str = "users"

    # Человекочитаемое название приложения в административной панели (/admin/)
    verbose_name: str = "Пользователи"
