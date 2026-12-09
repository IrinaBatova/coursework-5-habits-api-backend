from django.db.models import QuerySet
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from users.models import User
from users.serializers import UserSerializer


# ModelViewSet — универсальный контроллер DRF, который автоматически создаёт
# полный набор эндпоинтов CRUD (список, создание, просмотр одного, полное и частичное обновление, удаление)
class UserViewSet(ModelViewSet[User]):
    """Контроллер регистрации и управления профилем пользователя, реализует CRUD для пользователей."""

    # Базовый набор данных (QuerySet), с которым работают все методы этого контроллера
    queryset: QuerySet[User] = User.objects.all()
    # Указываем сериализатор, который будет проверять входящие данные и формировать JSON-ответы
    serializer_class = UserSerializer

    # Переопределяем стандартный метод определения прав доступа для разных действий (actions)
    def get_permissions(self) -> list[BasePermission]:
        """
        Динамические права: Переопределение метода get_permissions(), настраиваем права доступа:
        - Создание пользователя (регистрация) доступно ВСЕМ (AllowAny).
        - Остальные действия (список, просмотр, изменения) только АВТОРИЗОВАННЫМ (IsAuthenticated).
        """
        # Действие "create" срабатывает при POST-запросе на создание нового пользователя (регистрацию).
        # Разрешаем этот запрос всем (AllowAny), так как у нового пользователя ещё нет JWT-токена
        if self.action == "create":
            return [AllowAny()]
        # Для всех остальных действий (список, просмотр профиля, редактирование, удаление)
        # требуем обязательную авторизацию по JWT-токену (IsAuthenticated)
        return [IsAuthenticated()]
