"""
Конфигурация ASGI для проекта config.

Она предоставляет вызываемый объект ASGI как переменную уровня модуля с именем `application`.

Подробнее об этом файле можно узнать в документации:
https://djangoproject.com
"""

import os

from django.core.asgi import get_asgi_application
from django.core.handlers.asgi import ASGIHandler

# Устанавливаем модуль настроек Django по умолчанию для работы ASGI-приложения
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# Инициализируем и сохраняем объект ASGI-приложения для обработки асинхронных запросов
application: ASGIHandler = get_asgi_application()
