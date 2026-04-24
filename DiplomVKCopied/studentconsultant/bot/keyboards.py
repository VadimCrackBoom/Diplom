from vkbottle import Keyboard, KeyboardButtonColor, Text


def get_main_menu_keyboard() -> str:
    """Главное меню бота — максимум 4 кнопки."""
    keyboard = Keyboard(one_time=False, inline=False)

    keyboard.add(Text("Помощь"), color=KeyboardButtonColor.PRIMARY)
    keyboard.add(Text("Вопросы"), color=KeyboardButtonColor.SECONDARY)

    return keyboard.get_json()


def get_upload_keyboard() -> str:
    """Клавиатура для загрузки файлов."""
    keyboard = Keyboard(one_time=False, inline=False)

    keyboard.add(Text("Завершить загрузку"), color=KeyboardButtonColor.POSITIVE)
    keyboard.add(Text("Отменить"), color=KeyboardButtonColor.NEGATIVE)

    return keyboard.get_json()


def get_registration_keyboard() -> str:
    """Клавиатура для регистрации."""
    keyboard = Keyboard(one_time=True, inline=False)
    keyboard.add(Text("Отменить"), color=KeyboardButtonColor.NEGATIVE)
    return keyboard.get_json()