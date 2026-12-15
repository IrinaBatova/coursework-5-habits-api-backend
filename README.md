# Atomic Habits Tracker API

Серверная часть (API) SPA-веб-приложения для трекинга полезных привычек по мотивам книги Джеймса Клира «Атомные привычки» с интеграцией рассылки напоминаний через Telegram-бота.

## 🛠 Стек технологий

* **Язык программирования:** Python 3.13
* **Фреймворк:** Django 6.x / Django REST Framework (DRF)
* **Аутентификация:** SimpleJWT (JWT-токены `access` и `refresh`)
* **База данных:** PostgreSQL
* **Асинхронные задачи и расписание:** Celery + Celery Beat
* **Брокер сообщений:** Redis
* **Документация API:** drf-spectacular (Swagger UI / ReDoc)
* **Управление зависимостями:** Poetry
* **Качество кода и тесты:** Ruff, Coverage (**96%**)

## ✨ Основной функционал

* Регистрация, JWT-авторизация и управление профилем пользователя (включая привязку `tg_chat_id`).
* Полный CRUD для личных привычек с пагинацией по 5 элементов на странице.
* Просмотр списка публичных привычек других пользователей (только для чтения).
* Бизнес-валидация привычек (исключение одновременного выбора вознаграждения и связанной привычки, время выполнения до 120 секунд, проверка приятных привычек, периодичность не реже 1 раза в 7 дней).
* Ежеминутная проверка расписания через Celery Beat и отправка напоминаний через Telegram Bot API.

## 🚀 Развёртывание и локальный запуск

### 1. Клонирование репозитория и установка зависимостей
```bash
git clone <https://github.com/IrinaBatova/coursework-5-habits-api-backend.git>
cd coursework-5-habits-api-backend
poetry install
```

### 2. Настройка переменных окружения (`.env`)
Создайте файл `.env` в корне проекта и заполните его по шаблону `.env.template`:
```env
SECRET_KEY=your_secret_key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=habits_apibackend_db
DB_USER=postgres
DB_PASSWORD=your_db_password
DB_HOST=127.0.0.1
DB_PORT=5432

CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/1

TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_URL=https://api.telegram.org
TELEGRAM_PROXY_URL=

CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

CSRF_TRUSTED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

> ⚠️ **Важно:** Для работы фоновых задач должен быть запущен сервер **Redis** (локально или в Docker-контейнере на порту `6379`).

### 3. Применение миграций и запуск сервера Django
```bash
poetry run python manage.py migrate
poetry run python manage.py runserver
```

### 4. Запуск Celery Worker и Celery Beat (в отдельных терминалах)
```bash
# Запуск обработчика задач (для Windows используется флаг --pool=solo)
poetry run celery -A config worker --loglevel=info --pool=solo

# Запуск планировщика периодических задач
poetry run celery -A config beat --loglevel=info
```

## 📚 Документация API

После запуска сервера интерактивная документация доступна по адресам:
* **Swagger UI:** `http://127.0.0.1:8000/api/docs/`
* **ReDoc:** `http://127.0.0.1:8000/api/redoc/

## 🧪 Тестирование и проверка качества кода

```bash
poetry run coverage run --source='.' manage.py test
poetry run coverage report -m
poetry run ruff check .
```
