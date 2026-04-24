"""
Главный файл FastAPI приложения.
"""
import sys
import os
from pathlib import Path
from contextlib import asynccontextmanager

# Добавляем корень проекта в путь
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from .config import ALLOWED_ORIGINS, UPLOAD_DIR, ENVIRONMENT
from .database import init_db

# Импортируем роутеры напрямую
from .api.auth import router as auth_router
from .api.requests import router as requests_router
from .admin.router import router as admin_router, ws_router as admin_ws_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Жизненный цикл приложения.
    Выполняется при старте и завершении.
    """
    # Startup
    print("🚀 Starting FastAPI application...")

    # Создаем директорию для загрузок
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Инициализируем базу данных
    await init_db()
    print("✅ Database initialized")

    yield

    # Shutdown
    print("👋 Shutting down FastAPI application...")

# Создание приложения
app = FastAPI(
    title="Student Consultant API",
    description="API для чат-бота консультации студентов",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем статические файлы
app.mount("/static", StaticFiles(directory="backend/static"), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Подключаем роутеры
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(requests_router, prefix="/api/requests", tags=["Requests"])
app.include_router(admin_router, prefix="/admin", tags=["Admin Panel"])
app.include_router(admin_ws_router, tags=["WebSocket"])

# Health check endpoint
@app.get("/health")
async def health_check():
    """Проверка здоровья сервера."""
    return {
        "status": "ok",
        "environment": ENVIRONMENT,
        "version": "1.0.0"
    }

# Обработчик ошибок
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Глобальный обработчик исключений."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )

# Запуск приложения
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=ENVIRONMENT == "development"
    )