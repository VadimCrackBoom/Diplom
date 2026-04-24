from vkbottle.bot import Message
from ..keyboards import get_main_menu_keyboard

async def handle_start(message: Message):
    """Приветствие."""
    text = (
        "👋 Добро пожаловать в Студент-Консультант!\n\n"
        "Я помогу найти ответы на вопросы об обучении:\n\n"
        "📌 Академические отпуска\n"
        "📌 Отчисление и восстановление\n"
        "📌 Переводы и перезачёты\n"
        "📌 Справки и документы\n"
        "📌 Стипендии и льготы\n\n"
        "🔍 Напишите ключевое слово:\n"
        "• «академ»\n"
        "• «справка»\n"
        "• «отчисление»\n"
        "• «стипендия»\n\n"
        "📋 Или «Вопросы» — для полного списка."
    )
    await message.answer(text, keyboard=get_main_menu_keyboard())

async def handle_help(message: Message):
    """Справка."""
    text = (
        "ℹ️ Как работать с ботом:\n\n"
        "1️⃣ Напишите ключевое слово: «академ», «справка», «отчисление»\n"
        "2️⃣ Для точного вопроса — напишите его ID: q01, q02...\n"
        "3️⃣ Если вопрос с 📎 — заполните анкету и загрузите документы\n"
        "4️⃣ Напишите «Вопросы» для полного списка\n\n"
        "📞 Срочно — обратитесь в деканат."
    )
    await message.answer(text, keyboard=get_main_menu_keyboard())

async def handle_menu(message: Message):
    """Меню."""
    await message.answer("🏠 Главное меню. Напишите ключевое слово или «Вопросы».", keyboard=get_main_menu_keyboard())