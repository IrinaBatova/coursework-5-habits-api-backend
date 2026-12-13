from typing import Any

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


# Кастомный класс прав доступа: разрешает просмотр, изменение и удаление объекта
# исключительно тому пользователю, который является его создателем (владельцем)
class IsOwner(BasePermission):
    """Проверяет, является ли текущий пользователь владельцем объекта привычки."""

    # Сообщение об ошибке, которое вернёт API при попытке доступа к чужой привычке (HTTP 403 Forbidden)
    message: str = "Вы не являетесь владельцем этой привычки."

    # Метод проверки прав на уровне конкретного объекта (срабатывает при GET /<id>/, PUT, PATCH, DELETE)
    def has_object_permission(self, request: Request, view: APIView, obj: Any) -> bool:
        # Сравниваем поле user у привычки с текущим авторизованным пользователем из запроса
        return obj.user == request.user
