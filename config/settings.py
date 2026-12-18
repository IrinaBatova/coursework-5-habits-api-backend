"""
Главный файл настроек Django для проекта config (Atomic Habits Tracker API).
Здесь задаются параметры безопасности, базы данных, установленных приложений,
CORS, REST Framework, JWT, Swagger и фоновых задач Celery.
"""

import os
from datetime import timedelta
from pathlib import Path
from typing import Any

from celery.schedules import crontab
from dotenv import load_dotenv

# Определяем корневую папку проекта (на два уровня выше текущего файла config/settings.py),
# чтобы удобно строить пути к файлу .env, статике и другим каталогам
BASE_DIR: Path = Path(__file__).resolve().parent.parent

# Загружаем секретные переменные окружения из файла .env в память системы
load_dotenv(BASE_DIR / ".env")

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/

# Секретный ключ криптографической подписи Django (токены, сессии, хеши).
# Никогда не храним его в открытом виде в коде — берём строго из файла .env
SECRET_KEY: str | None = os.getenv("SECRET_KEY")

# Режим отладки: True — показывать подробные страницы ошибок при разработке,
# False — скрывать технические детали на боевом сервере (по умолчанию выключен для безопасности)
DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "t")

# Список разрешённых доменных имён и IP-адресов, с которых проект принимает запросы
ALLOWED_HOSTS: list[str] = os.getenv("ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")

# Список всех подключённых приложений проекта
INSTALLED_APPS: list[str] = [
    # Встроенные системные приложения Django
    "django.contrib.admin",  # Панель администратора (/admin/)
    "django.contrib.auth",  # Система аутентификации и прав доступа
    "django.contrib.contenttypes",  # Система типов контента (связь моделей и прав)
    "django.contrib.sessions",  # Механизм пользовательских сессий
    "django.contrib.messages",  # Система одноразовых уведомлений
    "django.contrib.staticfiles",  # Управление статическими файлами (CSS, JS, картинки)
    # Сторонние библиотеки (DRF, фильтрация, документация, CORS)
    "rest_framework",  # Django REST Framework для создания API
    "django_filters",  # Фильтрация наборов данных в эндпоинтах
    "drf_spectacular",  # Автогенерация OpenAPI-схемы и Swagger/ReDoc документации
    "corsheaders",  # Обработка заголовков CORS для взаимодействия с фронтендом
    # Собственные приложения проекта
    "users",  # Приложение пользователей (регистрация, профиль, Telegram Chat ID)
    "habits",  # Приложение трекера привычек (модели, валидаторы, эндпоинты, задачи)
]

# Цепочка промежуточных обработчиков (Middleware), через которые проходит каждый запрос и ответ
MIDDLEWARE: list[str] = [
    "django.middleware.security.SecurityMiddleware",  # Базовые заголовки безопасности (HTTPS, XSS и др.)
    "corsheaders.middleware.CorsMiddleware",  # Обработка CORS-заголовков (должен стоять строго до CommonMiddleware!)
    "django.contrib.sessions.middleware.SessionMiddleware",  # Управление сессиями на сервере
    "django.middleware.common.CommonMiddleware",  # Стандартная обработка URL (добавление слешей и т.д.)
    "django.middleware.csrf.CsrfViewMiddleware",  # Защита от межсайтовой подделки запросов (CSRF)
    "django.contrib.auth.middleware.AuthenticationMiddleware",  # Привязка текущего пользователя к объекту request
    "django.contrib.messages.middleware.MessageMiddleware",  # Передача системных сообщений между запросами
    "django.middleware.clickjacking.XFrameOptionsMiddleware",  # Защита от встраивания сайта в чужой <iframe> (кликджекинга)
]

# Путь к главному файлу маршрутизации URL всего проекта
ROOT_URLCONF: str = "config.urls"

# Настройки шаблонизаторов Django (необходимы для работы админки и интерфейса Swagger UI)
TEMPLATES: list[dict[str, Any]] = [
    {
        # Используем стандартный шаблонизатор Django
        "BACKEND": "django.template.backends.django.DjangoTemplates",  # Стандартный движок шаблонов Django.
        # Указываем путь к общей папке templates в корне проекта, для кастомного шаблона swagger_ui_ru.html
        "DIRS": [BASE_DIR / "templates"],  # Дополнительные папки с шаблонами (не требуются для API)
        # Разрешаем автоматический поиск шаблонов внутри папок templates каждого приложения
        "APP_DIRS": True,
        # Дополнительные параметры конфигурации для движка шаблонов Django
        "OPTIONS": {
            # Список функций (контекст-процессоров), которые автоматически добавляют
            # базовые переменные (запрос, текущего пользователя, сообщения и др.)
            # в контекст любого рендерящегося HTML-шаблона
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Точка входа для WSGI-серверов при развёртывании проекта в продакшене
WSGI_APPLICATION: str = "config.wsgi.application"

# Настройки подключения к основной реляционной базе данных PostgreSQL
# Все реквизиты доступа считываются из переменных окружения (.env)
DATABASES: dict[str, dict[str, str | None]] = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",  # Используем драйвер PostgreSQL
        "NAME": os.getenv("DB_NAME"),  # Имя базы данных
        "USER": os.getenv("DB_USER"),  # Имя пользователя БД
        "PASSWORD": os.getenv("DB_PASSWORD"),  # Пароль пользователя БД
        "HOST": os.getenv("DB_HOST"),  # Адрес сервера БД (например, localhost или 127.0.0.1)
        "PORT": os.getenv("DB_PORT"),  # Порт PostgreSQL (по умолчанию 5432)
    }
}


# Встроенные валидаторы проверки надёжности паролей при регистрации и смене пароля
AUTH_PASSWORD_VALIDATORS: list[dict[str, str]] = [
    {
        # Запрещает пароли, слишком похожие на email, имя или фамилию пользователя
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        # Требует минимальную длину пароля (по умолчанию от 8 символов)
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        # Запрещает популярные и простые пароли из словаря (например, 12345678, qwerty)
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        # Запрещает пароли, состоящие исключительно из цифр
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Настройки локализации, языка и часового пояса проекта
LANGUAGE_CODE: str = "ru-ru"  # Основной язык интерфейса админки и сообщений об ошибках (русский)
TIME_ZONE: str = "Europe/Moscow"  # Часовой пояс проекта (Москва)
USE_I18N: bool = True  # Включаем систему интернационализации и перевода Django
USE_TZ: bool = True  # Храним дату и время в базе данных с учётом часовых поясов


# Настройки статических файлов (CSS, JS, шрифты для админки и Swagger)
STATIC_URL: str = "static/"  # URL-префикс, по которому статика будет доступна в браузере
STATIC_ROOT: Path = BASE_DIR / "staticfiles"  # Папка, куда команда collectstatic соберёт всю статику

# Настройки медиафайлов (загружаемые пользователями файлы)
MEDIA_URL: str = "media/"  # URL-префикс для доступа к загруженным медиафайлам
MEDIA_ROOT: Path = BASE_DIR / "media"  # Папка на диске для хранения медиафайлов


# Настройки отправки электронной почты через внешний SMTP-сервер
# (в Django 6.1+ используется новый словарь MAILERS для настройки почтовых бэкендов)
MAILERS: dict[str, dict[str, Any]] = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",  # Бэкенд отправки писем по протоколу SMTP
        "OPTIONS": {
            "host": "smtp.mail.ru",  # Адрес исходящего SMTP-сервера (в данном случае Mail.ru)
            "port": 465,  # Защищённый порт для соединения по протоколу SSL
            "use_ssl": True,  # Включаем шифрование SSL для безопасной передачи логина и пароля
            "username": os.getenv("EMAIL_USER"),  # Адрес почтового ящика отправителя (считываем из .env)
            "password": os.getenv("EMAIL_PASSWORD"),  # Специальный пароль приложения без пробелов (считываем из .env)
        },
    }
}

# Адрес отправителя по умолчанию, который подставляется в поле «От кого» при системных рассылках
DEFAULT_FROM_EMAIL: str | None = os.getenv("EMAIL_USER")

# Старый формат для обратной совместимости библиотек
# EMAIL_HOST_USER = os.getenv('EMAIL_USER')

# Переключение с встроенного (базового) User из django.contrib.auth.models на кастомного User в приложении проекта Users
AUTH_USER_MODEL: str = "users.User"


# Основной словарь конфигурации Django REST Framework (DRF), чтобы он знал, кто за что отвечает
REST_FRAMEWORK: dict[str, Any] = {
    # Переключение с встроенной (базовой) системы аутентификации Django на JWT (JSON Web Tokens)
    # Это указывает DRF проверять каждый входящий запрос на наличие токена в заголовках Authorization: Bearer <token>
    "DEFAULT_AUTHENTICATION_CLASSES": ("rest_framework_simplejwt.authentication.JWTAuthentication",),
    # Устанавливаем правило доступа по умолчанию для всех эндпоинтов API:
    # доступ разрешён только авторизованным пользователям (эндпоинт регистрации откроем отдельно через AllowAny)
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    # Теперь за генерацию схемы для Документации отвечает drf-spectacular
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

# Дополнительные настройки времени жизни токенов (опционально, но полезно)
SIMPLE_JWT: dict[str, Any] = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),  # Короткий рабочий токен доступа (живёт 60 минут)
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),  # Долгосрочный токен для обновления сессии (живёт 1 день)
    # Включаем автоматическое обновление поля last_login в базе при получении нового токена
    "UPDATE_LAST_LOGIN": True,
}

# Базовые настройки автогенерируемой документации API (Swagger / ReDoc)
SPECTACULAR_SETTINGS: dict[str, Any] = {
    "TITLE": "Atomic Habits Tracker API",  # Название API в шапке документации
    "DESCRIPTION": "Бэкенд-часть SPA-приложения для трекера полезных привычек",  # Краткое описание сервиса
    "VERSION": "1.0.0",  # Версия API
    "SERVE_INCLUDE_SCHEMA": False,  # Не дублировать сырую схему внутри интерфейса Swagger
}

# Настройки CORS (Cross-Origin Resource Sharing) для безопасного подключения фронтенда к API
# Список разрешённых доменов фронтенда, которым браузер разрешит отправлять запросы к нашему серверу (берём из .env)
CORS_ALLOWED_ORIGINS: list[str] = os.getenv(
    "CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")

# Список доверенных доменов для защиты от CSRF-атак при работе с формами и админкой
CSRF_TRUSTED_ORIGINS: list[str] = os.getenv(
    "CSRF_TRUSTED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")

# Настройки для Celery и Redis (очередь фоновых и периодических задач)
# URL-адрес брокера сообщений Redis, куда Django складывает задачи для воркеров Celery
CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0")
# URL-адрес хранилища результатов выполнения задач (отдельная база №1 в том же Redis)
CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", "redis://127.0.0.1:6379/1")
# Часовой пояс для работы Celery (должен совпадать с TIME_ZONE в Django, чтобы напоминания приходили вовремя)
CELERY_TIMEZONE: str = TIME_ZONE
# Запрещаем Celery внутренне переводить время в UTC, чтобы работать строго в часовом поясе Москвы
CELERY_ENABLE_UTC: bool = False
# Включаем отслеживание момента старта задачи (статус STARTED)
CELERY_TASK_TRACK_STARTED: bool = True
# Максимальное время на выполнение одной задачи в секундах (30 минут), после чего зависшая задача прерывается
CELERY_TASK_TIME_LIMIT: int = 30 * 60

# Расписание периодических задач для планировщика Celery Beat
CELERY_BEAT_SCHEDULE: dict[str, dict[str, object]] = {
    "send_habit_reminders": {
        "task": "habits.tasks.send_habit_reminders",  # Путь к задаче проверки и отправки напоминаний о привычках
        "schedule": crontab(minute="*"),  # Запускаем проверку каждую минуту, чтобы не пропустить время привычки
    },
}

# Настройки интеграции с Telegram Bot API для отправки напоминаний пользователям
TELEGRAM_BOT_TOKEN: str | None = os.getenv(
    "TELEGRAM_BOT_TOKEN"
)  # Секретный токен нашего бота от @BotFather (берём из .env)
TELEGRAM_URL: str = os.getenv("TELEGRAM_URL", "https://telegram.org")  # Базовый адрес официального Bot API Telegram
TELEGRAM_PROXY_URL: str = os.getenv(
    "TELEGRAM_PROXY_URL", ""
)  # Опциональный прокси-сервер (HTTP/SOCKS5) при сетевых ограничениях
