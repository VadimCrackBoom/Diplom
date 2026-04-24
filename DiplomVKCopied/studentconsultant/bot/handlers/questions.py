import json
from pathlib import Path
from vkbottle.bot import Message
from ..keyboards import get_main_menu_keyboard
from ..utils import format_question_message
from .registration import start_registration

_questions_cache = None

async def load_questions():
    global _questions_cache
    if _questions_cache:
        return _questions_cache

    kb_path = Path("knowledge_base.json")
    if kb_path.exists():
        with open(kb_path, 'r', encoding='utf-8') as f:
            _questions_cache = json.load(f)
    else:
        _questions_cache = []

    return _questions_cache

async def handle_question_search(message: Message):
    """Поиск вопроса."""
    query = message.text.strip().lower()
    questions = await load_questions()

    # Поиск по точному ID
    for q in questions:
        if query == q['id'].lower() or query == f"#{q['id']}":
            await show_question(message, q)
            return

    # Поиск по тексту
    matched = []
    for q in questions:
        search_text = f"{q['title']} {q['question']} {' '.join(q.get('tags', []))}".lower()
        if query in search_text:
            matched.append(q)

    if len(matched) == 0:
        await message.answer(
            f"❌ По запросу «{query}» ничего не найдено.\n\n"
            "Попробуйте:\n"
            "• академ\n"
            "• справка\n"
            "• отчисление\n"
            "• восстановление\n"
            "• перевод\n"
            "• стипендия\n\n"
            "Или напишите «Вопросы» для списка.",
            keyboard=get_main_menu_keyboard()
        )
    elif len(matched) == 1:
        await show_question(message, matched[0])
    else:
        response = f"🔍 Найдено вопросов: {len(matched)}\n\n"
        for i, q in enumerate(matched[:5], 1):
            doc_icon = " 📎" if q.get('requires_documents') else ""
            response += f"{i}. [{q['id']}] {q['title']}{doc_icon}\n"
        response += "\nНапишите ID вопроса (например: q01)"

        await message.answer(response, keyboard=get_main_menu_keyboard())


async def show_question(message: Message, question: dict):
    """Показывает вопрос."""
    answer_text = format_question_message(question)

    if question.get('requires_documents'):
        await message.answer(answer_text)
        await start_registration(message, question)
    else:
        await message.answer(answer_text, keyboard=get_main_menu_keyboard())

async def handle_popular_questions(message: Message):
    """Список вопросов."""
    questions = await load_questions()

    response = "📋 Список всех вопросов:\n\n"
    for q in questions:
        doc_icon = " 📎" if q.get('requires_documents') else ""
        response += f"• [{q['id']}] {q['title']}{doc_icon}\n"

    response += "\nНапишите ID вопроса (например: q01)\nИли ключевое слово для поиска."

    await message.answer(response, keyboard=get_main_menu_keyboard())