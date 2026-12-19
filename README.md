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
* **Контейнеризация и веб-сервер:** Docker, Docker Compose, Nginx
* **CI/CD и деплой:** GitHub Actions, Yandex Cloud (Ubuntu)


## ✨ Основной функционал

* Регистрация, JWT-авторизация и управление профилем пользователя (включая привязку `tg_chat_id`).
* Полный CRUD для личных привычек с пагинацией по 5 элементов на странице.
* Просмотр списка публичных привычек других пользователей (только для чтения).
* Бизнес-валидация привычек (исключение одновременного выбора вознаграждения и связанной привычки, время выполнения до 120 секунд, проверка приятных привычек, периодичность не реже 1 раза в 7 дней).
* Ежеминутная проверка расписания через Celery Beat и отправка напоминаний через Telegram Bot API.

## 🚀 Развёртывание и локальный запуск

### 1. Клонирование репозитория и установка зависимостей
```bash
git clone https://github.com/IrinaBatova/coursework-5-habits-api-backend.git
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
## 🐳 Запуск проекта в Docker Compose

Проект упакован в 6 изолированных Docker-контейнеров (`db`, `redis`, `web`, `celery`, `celery-beat`, `nginx`).

### 1. Подготовка `.env` для Docker
Скопируйте `.env.template` в `.env` и укажите настройки для контейнерной сети (`DB_HOST=db`):
```bash
cp .env.template .env
```

### 2. Сборка и запуск всех сервисов
```bash
docker compose up -d --build
```
*(Миграции базы данных и сборка статических файлов выполняются автоматически при старте контейнера `web`).*

### 3. Создание суперпользователя
```bash
docker compose exec web python manage.py createsuperuser
```

После запуска проект доступен через Nginx на порту `8080`:
* **Swagger UI:** `http://127.0.0.1:8080/api/docs/
* **ReDoc:** `http://127.0.0.1:8080/api/redoc/
* **Админ-панель:** `http://127.0.0.1:8080/admin/

## 🚀 CI/CD и развёрнутый сервер (Yandex Cloud)

В проекте настроен автоматический пайплайн в **GitHub Actions** (`.github/workflows/ci_cd.yml`):
1. **`lint`** — проверка стиля кода линтером Ruff;
2. **`test`** — запуск автотестов Django с контейнерами PostgreSQL и Redis;
3. **`build-docker`** — проверка сборки образов приложения и Nginx;
4. **`deploy`** — автоматическое развёртывание на сервер Yandex Cloud по SSH при слиянии изменений в ветку `main`.

### Рабочий стенд на сервере
* **Swagger UI:** http://81.26.180.54:8080/api/docs/
* **ReDoc:** http://81.26.180.54:8080/api/redoc/
* **Админ-панель Django:** http://81.26.180.54:8080/admin/
