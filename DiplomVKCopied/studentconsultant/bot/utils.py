import aiohttp
import os
import uuid
import hashlib
import logging
from typing import Optional
from vkbottle import VKAPIError

logger = logging.getLogger(__name__)


async def download_vk_file(attachment, peer_id: int, temp_dir: str = "temp_uploads") -> Optional[str]:
    """
    Скачивает файл из ВКонтакте с оригинальным названием.
    """
    try:
        # Определяем тип вложения
        if hasattr(attachment, 'doc') and attachment.doc:
            doc = attachment.doc
            url = doc.url
            # Используем оригинальное название файла
            original_name = doc.title if doc.title else f"document_{doc.id}"
        elif hasattr(attachment, 'photo') and attachment.photo:
            photo = attachment.photo
            sizes = sorted(photo.sizes, key=lambda x: x.width * x.height, reverse=True)
            url = sizes[0].url if sizes else None
            original_name = f"photo_{photo.id}.jpg"
        else:
            logger.warning(f"Unsupported attachment type: {type(attachment)}")
            return None

        if not url:
            logger.warning("No URL found in attachment")
            return None

        # Очищаем имя файла: убираем опасные символы, но сохраняем читаемость
        safe_name = "".join(c for c in original_name if c.isalnum() or c in ('_', '-', '.', ' ')).strip()
        # Заменяем пробелы на подчёркивания
        safe_name = safe_name.replace(' ', '_')

        if not safe_name:
            safe_name = f"file_{uuid.uuid4().hex[:8]}"

        os.makedirs(temp_dir, exist_ok=True)
        filepath = os.path.join(temp_dir, safe_name)

        # Если файл уже существует — добавляем номер
        counter = 1
        base, ext = os.path.splitext(filepath)
        while os.path.exists(filepath):
            filepath = f"{base}_{counter}{ext}"
            counter += 1

        # Скачиваем
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                response.raise_for_status()

                with open(filepath, 'wb') as f:
                    while True:
                        chunk = await response.content.read(8192)
                        if not chunk:
                            break
                        f.write(chunk)

        logger.info(f"Downloaded: {filepath} ({os.path.getsize(filepath)} bytes)")
        return filepath

    except Exception as e:
        logger.error(f"Error downloading file: {e}")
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