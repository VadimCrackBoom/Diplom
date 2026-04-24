"""
Главный файл VK бота.
"""
import sys
import os
import logging
import ssl
from pathlib import Path

# Патч SSL
_ssl_context = ssl.create_default_context()
_ssl_context.check_hostname = False
_ssl_context.verify_mode = ssl.CERT_NONE

import aiohttp
_original_init = aiohttp.TCPConnector.__init__

def _patched_init(self, *args, **kwargs):
    kwargs['ssl'] = _ssl_context
    _original_init(self, *args, **kwargs)

aiohttp.TCPConnector.__init__ = _patched_init

sys.path.insert(0, str(Path(__file__).parent.parent))

from vkbottle import Bot, BuiltinStateDispenser
from vkbottle.bot import Message

from .config import VK_BOT_TOKEN, BOT_NAME
from .states import DialogState
from .handlers import common, questions, registration

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

state_dispenser = BuiltinStateDispenser()

bot = Bot(
    token=VK_BOT_TOKEN,
    state_dispenser=state_dispenser
)

HELLO_WORDS = [
    "Начать", "Привет", "Старт", "Start", "Hello", "Hi",
    "Здравствуйте", "добрый день", "добрый вечер", "доброе утро",
    "здарова", "хай", "приветствую", "салют", "ку"
]

HELP_WORDS = ["Помощь", "help", "помоги", "что ты умеешь", "команды"]
MENU_WORDS = ["меню", "menu", "главная", "назад", "вернуться"]
QUESTIONS_WORDS = ["Вопросы", "список", "все вопросы", "что есть", "список вопросов"]

def safe_delete_state(peer_id):
    """Безопасно удаляет состояние."""
    try:
        bot.state_dispenser.delete(peer_id)
    except KeyError:
        pass

def register_handlers():

    @bot.on.private_message(state=None, text=HELLO_WORDS)
    async def hello_handler(message: Message):
        safe_delete_state(message.peer_id)
        await common.handle_start(message)

    @bot.on.private_message(state=None, text=HELP_WORDS)
    async def help_handler(message: Message):
        safe_delete_state(message.peer_id)
        await common.handle_help(message)

    @bot.on.private_message(state=None, text=MENU_WORDS)
    async def menu_handler(message: Message):
        safe_delete_state(message.peer_id)
        await common.handle_menu(message)

    @bot.on.private_message(state=None, text=QUESTIONS_WORDS)
    async def list_handler(message: Message):
        safe_delete_state(message.peer_id)
        await questions.handle_popular_questions(message)

    @bot.on.private_message(state=None)
    async def default_handler(message: Message):
        text = message.text.strip() if message.text else ""
        if not text:
            return
        await questions.handle_question_search(message)

    registration.register_handlers(bot, state_dispenser)

if __name__ == "__main__":
    logger.info(f"Starting {BOT_NAME}...")
    register_handlers()
    os.makedirs("temp_uploads", exist_ok=True)
    logger.info("Bot handlers registered. Starting polling...")
    bot.run_forever()