from django.urls import URLPattern, URLResolver, include, path
from rest_framework.routers import DefaultRouter

from habits.apps import HabitsConfig
from habits.views import HabitViewSet, PublicHabitListAPIView

# Пространство имён приложения habits для удобного построения ссылок (reverse)
app_name: str = HabitsConfig.name

# Роутер автоматически создаёт маршруты для личных привычек:
# GET / POST -> /api/habits/
# GET / PUT / PATCH / DELETE -> /api/habits/<id>/
router = DefaultRouter()
router.register(r"", HabitViewSet, basename="habits")

# Таблица маршрутов приложения habits
urlpatterns: list[URLPattern | URLResolver] = [
    # Эндпоинт списка публичных привычек (размещаем строго ВЫШЕ router.urls,
    # чтобы слово "public" не воспринималось как <id> привычки в роутере!)
    path("public/", PublicHabitListAPIView.as_view(), name="public_habits"),
    # Все CRUD-маршруты для личных привычек текущего пользователя
    path("", include(router.urls)),
]
