import aiohttp
import os
import hashlib
import logging
from typing import Optional
from vkbottle import VKAPIError

logger = logging.getLogger(__name__)


async def download_vk_file(attachment, peer_id: int, temp_dir: str = "temp_uploads") -> Optional[str]:
    """
    Скачивает файл из ВКонтакте.

    Args:
        attachment: Объект вложения из сообщения
        peer_id: ID пользователя
        temp_dir: Временная директория для сохранения

    Returns:
        Optional[str]: Путь к сохраненному файлу или None
    """
    try:
        # Определяем тип вложения и получаем URL
        if hasattr(attachment, 'doc') and attachment.doc:
            doc = attachment.doc
            url = doc.url
            filename = f"doc{peer_id}_{doc.id}_{doc.title or 'document'}"
        elif hasattr(attachment, 'photo') and attachment.photo:
            photo = attachment.photo
            # Берем максимальное качество
            sizes = sorted(photo.sizes, key=lambda x: x.width * x.height, reverse=True)
            url = sizes[0].url if sizes else None
            filename = f"photo{peer_id}_{photo.id}.jpg"
        else:
            logger.warning(f"Unsupported attachment type: {type(attachment)}")
            return None

        if not url:
            logger.warning("No URL found in attachment")
            return None

        # Очищаем имя файла
        safe_filename = "".join(c for c in filename if c.isalnum() or c in ('_', '-', '.')).rstrip()
        if not safe_filename:
            safe_filename = f"file_{hashlib.md5(url.encode()).hexdigest()[:10]}"

        # Создаем временную директорию
        os.makedirs(temp_dir, exist_ok=True)
        filepath = os.path.join(temp_dir, safe_filename)

        # Скачиваем файл
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                response.raise_for_status()

                with open(filepath, 'wb') as f:
                    while True:
                        chunk = await response.content.read(8192)
                        if not chunk:
                            break
                        f.write(chunk)

        logger.info(f"Downloaded file: {filepath} ({os.path.getsize(filepath)} bytes)")
        return filepath

    except VKAPIError as e:
        logger.error(f"VK API error downloading file: {e}")
        return None
    except aiohttp.ClientError as e:
        logger.error(f"HTTP error downloading file: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error downloading file: {e}")
        return None


def validate_phone(phone: str) -> bool:
    """
    Валидация номера телефона.

    Args:
        phone: Номер телефона

    Returns:
        bool: Корректен ли номер
    """
    import re
    # Российские номера: +7XXXXXXXXXX, 8XXXXXXXXXX, 7XXXXXXXXXX
    pattern = r'^(\+7|8|7)\d{10}$'
    # Убираем пробелы, скобки, дефисы
    cleaned = re.sub(r'[\s\(\)\-]', '', phone)
    return bool(re.match(pattern, cleaned))


def validate_name(name: str) -> bool:
    """
    Валидация ФИО.

    Args:
        name: ФИО

    Returns:
        bool: Корректно ли ФИО
    """
    import re
    # Минимум 2 слова, только буквы, пробелы и дефисы
    pattern = r'^[А-ЯЁа-яёA-Za-z\-\s]{5,100}$'
    return bool(re.match(pattern, name.strip())) and len(name.split()) >= 2


def format_question_message(question: dict) -> str:
    """
    Форматирует сообщение с информацией о вопросе.

    Args:
        question: Данные вопроса

    Returns:
        str: Отформатированное сообщение
    """
    message = f"📌 {question['title']}\n\n"
    message += f"❓ {question['question']}\n\n"
    message += f"✅ Ответ: {question['answer']}\n\n"

    if question.get('requires_documents'):
        message += "⚠️ Для этого вопроса требуется загрузка документов.\n"

    if question.get('tags'):
        message += f"🏷 Теги: {', '.join(question['tags'])}"

    return message


def cleanup_temp_files(file_paths: list) -> None:
    """
    Удаляет временные файлы.

    Args:
        file_paths: Список путей к файлам
    """
    for path in file_paths:
        try:
            if os.path.exists(path):
                os.remove(path)
                logger.debug(f"Cleaned up temp file: {path}")
        except Exception as e:
            logger.warning(f"Failed to cleanup file {path}: {e}")