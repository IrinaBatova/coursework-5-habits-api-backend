"""
Конфигурация WSGI для проекта config.

Она предоставляет вызываемый объект WSGI как переменную уровня модуля с именем `application`.

Подробнее об этом файле можно узнать в документации:
https://djangoproject.com
"""

import os

from django.core.handlers.wsgi import WSGIHandler
from django.core.wsgi import get_wsgi_application

# Устанавливаем модуль настроек Django по умолчанию для работы WSGI-приложения
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# Инициализируем и сохраняем объект WSGI-приложения для обработки синхронных запросов
application: WSGIHandler = get_wsgi_application()
