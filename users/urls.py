from django.urls import URLPattern, URLResolver, include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.apps import UsersConfig
from users.views import UserViewSet

# Задаём пространство имён приложения для удобного построения ссылок (reverse)
app_name: str = UsersConfig.name

# Создаём роутер DRF и регистрируем маршруты CRUD для пользователей (/users/ и /users/<id>/)
router = DefaultRouter()
router.register(r"users", UserViewSet, basename="users")

urlpatterns: list[URLPattern | URLResolver] = [
    # Подключаем все сгенерированные роутером пути пользователей (включая регистрацию)
    path("", include(router.urls)),
    # Эндпоинт авторизации: принимает email и password, возвращает пару JWT-токенов (access и refresh)
    path("login/", TokenObtainPairView.as_view(), name="login"),
    # Эндпоинт обновления токена: принимает refresh-токен и выдаёт новый access-токен
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
