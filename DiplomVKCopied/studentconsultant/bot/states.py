from vkbottle import BaseStateGroup


class DialogState(BaseStateGroup):
    """Состояния диалога с пользователем."""

    # Начальное состояние - выбор вопроса
    CHOOSING_QUESTION = "choosing_question"

    # Регистрация пользователя
    REGISTRATION_FIO = "registration_fio"
    REGISTRATION_PHONE = "registration_phone"
    REGISTRATION_FACULTY = "registration_faculty"
    REGISTRATION_COURSE = "registration_course"

    # Загрузка файлов
    UPLOADING_FILES = "uploading_files"

    # Завершение
    COMPLETED = "completed"