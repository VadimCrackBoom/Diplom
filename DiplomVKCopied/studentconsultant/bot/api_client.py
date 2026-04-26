import aiohttp
import json
import os
import logging
from typing import Dict, List, Optional
from .config import BACKEND_API_URL, BACKEND_URL

logger = logging.getLogger(__name__)


class ApiClient:
    """Клиент для взаимодействия с FastAPI бэкендом."""

    @staticmethod
    async def get_questions() -> Optional[List[Dict]]:
        """
        Получить список всех вопросов из базы знаний.

        Returns:
            List[Dict]: Список вопросов или None при ошибке
        """
        url = f"{BACKEND_API_URL}/questions/"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"Failed to get questions: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Error getting questions: {e}")
            return None

    @staticmethod
    async def search_questions(query: str) -> Optional[List[Dict]]:
        """
        Поиск вопросов по ключевому слову.

        Args:
            query: Поисковый запрос

        Returns:
            List[Dict]: Найденные вопросы или None
        """
        url = f"{BACKEND_API_URL}/questions/search/?q={query}"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.error(f"Failed to search questions: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Error searching questions: {e}")
            return None

    @staticmethod
    async def get_question_by_id(question_id: str) -> Optional[Dict]:
        """
        Получить вопрос по ID.

        Args:
            question_id: ID вопроса

        Returns:
            Dict: Данные вопроса или None
        """
        url = f"{BACKEND_API_URL}/questions/{question_id}"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        return None
        except Exception as e:
            logger.error(f"Error getting question: {e}")
            return None

    @staticmethod
    async def submit_request(
            student_data: Dict,
            file_paths: List[str]
    ) -> Optional[Dict]:
        """
        Отправить запрос студента с файлами на бэкенд.

        Args:
            student_data: Данные студента и вопроса
            file_paths: Пути к файлам для загрузки

        Returns:
            Dict: Ответ от сервера или None при ошибке
        """
        url = f"{BACKEND_API_URL}/requests/"

        try:
            form_data = aiohttp.FormData()

            # Добавляем JSON с данными
            form_data.add_field(
                'data',
                json.dumps(student_data),
                content_type='application/json'
            )

            # Добавляем файлы
            for file_path in file_paths:
                if not os.path.exists(file_path):
                    logger.warning(f"File not found: {file_path}")
                    continue

                original_name = os.path.basename(file_path)

                import re
                match = re.match(r'^\d+_(.+)$', original_name)
                if match:
                    original_name = match.group(1)

                form_data.add_field(
                    'files',
                    open(file_path, 'rb'),
                    filename=original_name,  # ← ОРИГИНАЛЬНОЕ имя файла
                    content_type='application/octet-stream'
                )

            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=form_data) as response:
                    if response.status == 201:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        logger.error(f"Failed to submit request: {response.status}, {error_text}")
                        return None

        except Exception as e:
            logger.error(f"Error submitting request: {e}")
            return None

    @staticmethod
    async def check_server_health() -> bool:
        """
        Проверка доступности сервера.

        Returns:
            bool: True если сервер доступен
        """
        url = f"{BACKEND_URL}/health"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=5) as response:
                    return response.status == 200
        except Exception:
            return False