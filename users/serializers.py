from typing import Any


from django.contrib.auth import get_user_model
from rest_framework import serializers

# Получаем активную модель пользователя, указанную в AUTH_USER_MODEL (users.User),
# чтобы не привязываться к прямому импорту класса User
User = get_user_model()


# Сериализатор преобразует данные пользователя из JSON (при запросе с фронтенда)
# в Python-объекты и обратно в JSON (при отправке ответа)
class UserSerializer(serializers.ModelSerializer[User]):
    """Сериализатор для регистрации и просмотра профиля пользователя."""

    # Внутренний класс настроек, связывающий сериализатор с моделью и её полями
    class Meta:
        model = User  # Указываем модель, на основе которой строится сериализатор
        # Список полей модели, которые будут участвовать в сериализации и десериализации
        fields: tuple[str, ...] = ("id", "email", "password", "first_name", "last_name", "tg_chat_id")
        # Дополнительные параметры безопасности для отдельных полей:
        # write_only=True означает, что пароль принимается при регистрации/обновлении,
        # но никогда не возвращается в JSON-ответах сервера
        extra_kwargs: dict[str, Any] = {"password": {"write_only": True}}

    # Переопределяем стандартный метод create() сериализатора:
    # стандартный метод сохранил бы пароль в базу открытым текстом,
    # а применяя менеджер User.objects.create_user() корректно захешируем его перед сохранением
    def create(self, validated_data: dict[str, Any]) -> User:
        return User.objects.create_user(**validated_data)
