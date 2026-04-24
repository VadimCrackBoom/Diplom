import os
from dotenv import load_dotenv

load_dotenv()

# VK Bot Settings
VK_BOT_TOKEN = os.getenv("VK_BOT_TOKEN")
VK_GROUP_ID = int(os.getenv("VK_GROUP_ID", "0"))

# Backend API Settings
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
BACKEND_API_URL = f"{BACKEND_URL}/api"

# File Settings
TEMP_UPLOAD_DIR = "temp_uploads"
ALLOWED_FILE_TYPES = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg']

# Bot Settings
BOT_NAME = "StudentConsultBot"
DEFAULT_MESSAGE = "Чем могу помочь?"