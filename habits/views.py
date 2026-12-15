from django.db.models import QuerySet
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.serializers import BaseSerializer
from rest_framework.viewsets import ModelViewSet

from habits.models import Habit
from habits.paginators import HabitPagination
from habits.permissions import IsOwner
from habits.serializers import HabitSerializer


# ViewSet для полного управления личными привычками текущего пользователя (CRUD + пагинация по 5 штук)
class HabitViewSet(ModelViewSet):
    """Контроллер для просмотра, создания, редактирования и удаления личных привычек."""

    serializer_class = HabitSerializer
    # Подключаем пагинацию: на каждой странице выводится по 5 привычек пользователя
    pagination_class = HabitPagination
    # Доступ разрешён только авторизованным пользователям (IsAuthenticated)
    # и только к своим собственным объектам (IsOwner)
    permission_classes: list[type] = [IsAuthenticated, IsOwner]

    # Переопределяем выборку объектов: пользователь в общем списке и по ID видит только свои привычки
    def get_queryset(self) -> QuerySet[Habit]:
        return Habit.objects.filter(user=self.request.user)

    # При создании новой привычки автоматически привязываем её к текущему авторизованному пользователю
    def perform_create(self, serializer: BaseSerializer) -> None:
        serializer.save(user=self.request.user)


# Отдельный контроллер (только для чтения GET) для просмотра публичных привычек всех пользователей
class PublicHabitListAPIView(ListAPIView):
    """Контроллер для просмотра списка публичных привычек (только чтение)."""

    serializer_class = HabitSerializer
    pagination_class = HabitPagination
    # Публичные привычки доступны для просмотра любому авторизованному пользователю
    permission_classes: list[type] = [IsAuthenticated]

    # Возвращаем только те привычки, у которых установлен признак публичности is_public=True
    def get_queryset(self) -> QuerySet[Habit]:
        return Habit.objects.filter(is_public=True)
