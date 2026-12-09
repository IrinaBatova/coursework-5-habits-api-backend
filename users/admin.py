from django.contrib import admin

from users.models import User


# Регистрируем кастомную модель пользователя в стандартной панели администратора Django
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    # Колонки, которые будут отображаться в общем списке пользователей в админке
    list_display: tuple[str, ...] = ("id", "email", "tg_chat_id", "is_active")
