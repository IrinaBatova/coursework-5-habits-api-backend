from django.contrib import admin
from django.urls import URLPattern, URLResolver, include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

# Главная таблица маршрутизации URL всего проекта
urlpatterns: list[URLPattern | URLResolver] = [
    # Стандартная административная панель Django
    path("admin/", admin.site.urls),
    # Подключаем все маршруты приложения пользователей (регистрация, профиль, JWT-авторизация)
    path("api/users/", include("users.urls", namespace="users")),
    # Маршруты приложения привычек (личные привычки CRUD и публичные привычки)
    path("api/habits/", include("habits.urls", namespace="habits")),
    # Эндпоинт генерации сырой OpenAPI 3.0 схемы в формате YAML/JSON
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    # Интерактивный веб-интерфейс документации Swagger UI для тестирования эндпоинтов
    # path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema", ), name="swagger-ui"),
    path(
            route='api/docs/',
            view=SpectacularSwaggerView.as_view(
                url_name='schema',                 # Ссылка на маршрут генерации схемы выше
                template_name='swagger_ui_ru.html',  # Кастомный шаблон с JS-переводчиком
            ),
            name='swagger-ui',
        ),
    # Альтернативный читаемый формат документации ReDoc
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
