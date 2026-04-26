"""
Роутер административной панели и WebSocket уведомлений.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse
from pathlib import Path

# Роутер страниц
router = APIRouter()

# Роутер WebSocket
ws_router = APIRouter()

# Путь к шаблонам
TEMPLATES_DIR = Path(__file__).parent / "templates"

# Менеджер WebSocket соединений
class ConnectionManager:
    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections[:]:
            try:
                await connection.send_json(message)
            except:
                self.disconnect(connection)

manager = ConnectionManager()

async def notify_admins(request_data):
    """Уведомление администраторов о новом запросе."""
    message = {
        "type": "new_request",
        "data": {
            "id": str(request_data.id),
            "fio": str(request_data.fio),
            "question_text": str(request_data.question_text),
            "status": str(request_data.status)
        }
    }
    await manager.broadcast(message)


# ===== СТРАНИЦЫ =====

@router.get("/login")
async def login_page():
    """Страница входа."""
    template_path = TEMPLATES_DIR / "login.html"
    with open(template_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@router.get("/dashboard")
async def dashboard_page():
    """Дашборд с таблицей запросов."""
    template_path = TEMPLATES_DIR / "dashboard.html"
    with open(template_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@router.get("/notifications")
async def notifications_page():
    """Страница уведомлений."""
    template_path = TEMPLATES_DIR / "notifications.html"
    with open(template_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


# ===== WEBSOCKET =====

@ws_router.websocket("/ws/notifications")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket для уведомлений в реальном времени."""
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)