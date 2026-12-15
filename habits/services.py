import logging

import requests
from django.conf import settings

# Инициализируем логгер для записи статуса отправки уведомлений и возможных сетевых ошибок
logger = logging.getLogger(__name__)


# Сервисная функция для отправки текстового сообщения пользователю через Telegram Bot API
def send_telegram_message(chat_id: str, text: str) -> bool:
    """Отправляет уведомление пользователю в Telegram по его chat_id.

    Возвращает True при успешной доставке и False при ошибке сети или отсутствии токена.
    """
    # Проверяем, что токен бота и chat_id пользователя заданы, иначе отправка невозможна
    if not settings.TELEGRAM_BOT_TOKEN or not chat_id:
        logger.warning("Пропуск отправки в Telegram: не задан TELEGRAM_BOT_TOKEN или tg_chat_id.")
        return False

    # Формируем полный URL метода sendMessage официального Telegram Bot API
    base_url: str = settings.TELEGRAM_URL.rstrip("/")
    url: str = f"{base_url}/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"

    # Параметры запроса: идентификатор чата получателя и текст напоминания
    payload: dict[str, str] = {
        "chat_id": chat_id,
        "text": text,
    }

    # Если в .env указан прокси-сервер (актуально при сетевых ограничениях), подключаем его
    proxies: dict[str, str] | None = None
    if getattr(settings, "TELEGRAM_PROXY_URL", ""):
        proxies = {
            "http": settings.TELEGRAM_PROXY_URL,
            "https": settings.TELEGRAM_PROXY_URL,
        }

    try:
        # Выполняем POST-запрос к Telegram API с таймаутом 10 секунд, чтобы не блокировать воркер Celery
        response: requests.Response = requests.post(
            url=url,
            json=payload,
            proxies=proxies,
            timeout=10,
        )
        # Вызываем исключение HTTPError, если Telegram вернул статус 4xx или 5xx
        response.raise_for_status()
        logger.info("Напоминание успешно отправлено в Telegram (chat_id=%s).", chat_id)
        return True
    except requests.RequestException as exc:
        # Перехватываем любые сетевые ошибки (таймаут, блокировка, неверный токен),
        # чтобы фоновая задача Celery не падала с аварийным исключением
        logger.error("Ошибка при отправке сообщения в Telegram (chat_id=%s): %s", chat_id, exc)
        return False
