"""
Обработчик сценария регистрации и загрузки документов.
"""
import logging
import re
from vkbottle import BuiltinStateDispenser
from vkbottle.bot import Bot, Message
from ..states import DialogState
from ..keyboards import get_upload_keyboard, get_main_menu_keyboard, get_registration_keyboard
from ..api_client import ApiClient
from ..utils import download_vk_file, validate_phone, cleanup_temp_files

logger = logging.getLogger(__name__)

_state_dispenser = None

async def start_registration(message: Message, question: dict):
    """Начинает процесс регистрации."""
    await message.answer(
        "📝 Для этого вопроса нужна анкета.\n\n"
        "Введите ваше ФИО полностью (Фамилия Имя Отчество):\n"
        "Например: Иванов Иван Иванович",
        keyboard=get_registration_keyboard()
    )

    await _state_dispenser.set(
        message.peer_id,
        DialogState.REGISTRATION_FIO,
        question=question,
        fio="",
        phone="",
        faculty="",
        course=0,
        uploaded_files=[]
    )

def register_handlers(bot: Bot, state_dispenser: BuiltinStateDispenser):
    global _state_dispenser
    _state_dispenser = state_dispenser

    @bot.on.private_message(state=DialogState.REGISTRATION_FIO)
    async def handle_fio(message: Message):
        if message.text.lower() in ['отменить', 'отмена', 'стоп']:
            await cancel_registration(message)
            return

        fio = message.text.strip()
        if len(fio) < 5 or len(fio.split()) < 2:
            await message.answer("❌ Введите ФИО полностью:")
            return

        state = await _state_dispenser.get(message.peer_id)
        payload = state.payload

        await _state_dispenser.set(
            message.peer_id,
            DialogState.REGISTRATION_PHONE,
            question=payload["question"],
            fio=fio,
            phone="",
            faculty="",
            course=0
        )
        await message.answer("✅ ФИО принято.\n\n📱 Введите телефон (+7XXXXXXXXXX):", keyboard=get_registration_keyboard())

    @bot.on.private_message(state=DialogState.REGISTRATION_PHONE)
    async def handle_phone(message: Message):
        if message.text.lower() in ['отменить', 'отмена', 'стоп']:
            await cancel_registration(message)
            return

        phone = re.sub(r'[\s\(\)\-]', '', message.text.strip())
        if not validate_phone(phone):
            await message.answer("❌ Формат: +7XXXXXXXXXX:")
            return

        if phone.startswith('8'):
            phone = '+7' + phone[1:]
        elif phone.startswith('7'):
            phone = '+' + phone
        elif not phone.startswith('+'):
            phone = '+7' + phone

        state = await _state_dispenser.get(message.peer_id)
        payload = state.payload

        await _state_dispenser.set(
            message.peer_id,
            DialogState.REGISTRATION_FACULTY,
            question=payload["question"],
            fio=payload["fio"],
            phone=phone,
            faculty="",
            course=0
        )
        await message.answer("✅ Телефон принят.\n\n🏛 Факультет/институт:", keyboard=get_registration_keyboard())

    @bot.on.private_message(state=DialogState.REGISTRATION_FACULTY)
    async def handle_faculty(message: Message):
        if message.text.lower() in ['отменить', 'отмена', 'стоп']:
            await cancel_registration(message)
            return

        faculty = message.text.strip()
        if len(faculty) < 3:
            await message.answer("❌ Введите полное название:")
            return

        state = await _state_dispenser.get(message.peer_id)
        payload = state.payload

        await _state_dispenser.set(
            message.peer_id,
            DialogState.REGISTRATION_COURSE,
            question=payload["question"],
            fio=payload["fio"],
            phone=payload["phone"],
            faculty=faculty,
            course=0
        )
        await message.answer("✅ Факультет принят.\n\n📚 Курс (1-6):", keyboard=get_registration_keyboard())

    @bot.on.private_message(state=DialogState.REGISTRATION_COURSE)
    async def handle_course(message: Message):
        if message.text.lower() in ['отменить', 'отмена', 'стоп']:
            await cancel_registration(message)
            return

        if not message.text.isdigit() or not 1 <= int(message.text) <= 6:
            await message.answer("❌ Цифра 1-6:")
            return

        course = int(message.text)
        state = await _state_dispenser.get(message.peer_id)
        payload = state.payload

        student_data = {
            'fio': payload["fio"],
            'phone': payload["phone"],
            'faculty': payload["faculty"],
            'course': course,
            'question_id': payload["question"]['id'],
            'question_text': payload["question"]['title']
        }

        # Сохраняем ВСЕ данные в payload
        await _state_dispenser.set(
            message.peer_id,
            DialogState.UPLOADING_FILES,
            question=payload["question"],
            fio=payload["fio"],
            phone=payload["phone"],
            faculty=payload["faculty"],
            course=course,
            student_data=student_data,
            uploaded_files=[]
        )

        await message.answer(
            "✅ Данные приняты!\n\n📎 Загрузите документы (фото/PDF).\n"
            "Нажмите «Завершить загрузку» когда закончите.",
            keyboard=get_upload_keyboard()
        )

    @bot.on.private_message(state=DialogState.UPLOADING_FILES)
    async def handle_file_upload(message: Message):
        state = await _state_dispenser.get(message.peer_id)
        payload = state.payload

        uploaded = list(payload.get("uploaded_files", []))
        student_data = payload.get("student_data", {})

        text = message.text.lower() if message.text else ""

        if text in ['отменить', 'отмена', 'стоп']:
            cleanup_temp_files(uploaded)
            await _state_dispenser.delete(message.peer_id)
            await message.answer("❌ Отменено.", keyboard=get_main_menu_keyboard())
            return

        if text in ['завершить загрузку', 'готово', 'всё']:
            if not uploaded:
                await message.answer("⚠️ Вы не загрузили файлы. Прикрепите документ как вложение.")
                return

            await message.answer("⏳ Отправляю...")
            result = await ApiClient.submit_request(student_data, uploaded)
            cleanup_temp_files(uploaded)
            await _state_dispenser.delete(message.peer_id)

            if result:
                await message.answer(
                    f"✅ Запрос #{result.get('id', '—')} отправлен!\nОжидайте 1-2 дня.",
                    keyboard=get_main_menu_keyboard()
                )
            else:
                await message.answer("❌ Ошибка.", keyboard=get_main_menu_keyboard())
            return

        # Загрузка файлов
        if message.attachments:
            for att in message.attachments:
                path = await download_vk_file(att, message.peer_id)
                if path:
                    uploaded.append(path)

            # Обновляем ТОЛЬКО uploaded_files, сохраняя ВСЕ остальные данные
            await _state_dispenser.set(
                message.peer_id,
                DialogState.UPLOADING_FILES,
                question=payload.get("question"),
                fio=payload.get("fio"),
                phone=payload.get("phone"),
                faculty=payload.get("faculty"),
                course=payload.get("course"),
                student_data=student_data,
                uploaded_files=uploaded
            )

            await message.answer(
                f"✅ Получено файлов: {len(uploaded)}. Загрузите ещё или «Завершить загрузку».",
                keyboard=get_upload_keyboard()
            )
        else:
            await message.answer("📎 Прикрепите файл как вложение.", keyboard=get_upload_keyboard())

async def cancel_registration(message: Message):
    try:
        state = await _state_dispenser.get(message.peer_id)
        uploaded = state.payload.get("uploaded_files", [])
        cleanup_temp_files(uploaded)
    except:
        pass
    await _state_dispenser.delete(message.peer_id)
    await message.answer("❌ Отменено.", keyboard=get_main_menu_keyboard())