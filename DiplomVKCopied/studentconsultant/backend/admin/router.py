"""
Роутер административной панели и WebSocket уведомлений.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request, Depends
from fastapi.responses import HTMLResponse
from pathlib import Path

router = APIRouter()
ws_router = APIRouter()

TEMPLATES_DIR = Path(__file__).parent / "templates"

# Менеджер WebSocket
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

# ===== ОБЩИЙ CSS =====
STYLES = """
:root {
    --bg-primary: #0a0e1a;
    --bg-secondary: #111827;
    --bg-card: rgba(17, 25, 40, 0.75);
    --bg-glass: rgba(255, 255, 255, 0.03);
    --blue-400: #60a5fa;
    --blue-500: #3b82f6;
    --blue-600: #2563eb;
    --blue-700: #1d4ed8;
    --blue-900: #1e3a5f;
    --gradient-1: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 50%, #60a5fa 100%);
    --gradient-2: linear-gradient(135deg, #1e293b 0%, #1e3a8a 100%);
    --gradient-3: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #1e3a8a 100%);
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --text-muted: #64748b;
    --border-color: rgba(59, 130, 246, 0.15);
    --border-glow: rgba(59, 130, 246, 0.4);
    --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.2);
    --shadow-md: 0 4px 20px rgba(0, 0, 0, 0.3);
    --shadow-lg: 0 8px 40px rgba(0, 0, 0, 0.4);
    --shadow-glow: 0 0 30px rgba(59, 130, 246, 0.15);
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
    --radius-xl: 24px;
    --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: var(--bg-primary);
    background-image: 
        radial-gradient(ellipse at 20% 50%, rgba(30, 58, 138, 0.15) 0%, transparent 50%),
        radial-gradient(ellipse at 80% 20%, rgba(59, 130, 246, 0.1) 0%, transparent 50%),
        radial-gradient(ellipse at 50% 80%, rgba(96, 165, 250, 0.05) 0%, transparent 50%);
    color: var(--text-primary);
    min-height: 100vh;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
}

/* ===== СКРОЛЛБАР ===== */
::-webkit-scrollbar {
    width: 6px;
}
::-webkit-scrollbar-track {
    background: var(--bg-secondary);
}
::-webkit-scrollbar-thumb {
    background: var(--blue-600);
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
    background: var(--blue-500);
}

/* ===== НАВБАР ===== */
.navbar {
    background: var(--bg-glass);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border-bottom: 1px solid var(--border-color);
    padding: 16px 32px;
    position: sticky;
    top: 0;
    z-index: 100;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: var(--shadow-sm);
}

.navbar-brand {
    font-size: 1.4rem;
    font-weight: 700;
    background: var(--gradient-1);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
}

.navbar-actions {
    display: flex;
    gap: 12px;
    align-items: center;
}

.navbar-user {
    color: var(--text-secondary);
    font-size: 0.9rem;
    padding: 8px 16px;
    background: var(--bg-glass);
    border-radius: var(--radius-xl);
    border: 1px solid var(--border-color);
}

/* ===== КНОПКИ ===== */
.btn {
    padding: 10px 20px;
    border: none;
    border-radius: var(--radius-md);
    cursor: pointer;
    font-size: 0.9rem;
    font-weight: 500;
    transition: var(--transition);
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    letter-spacing: 0.2px;
}

.btn-primary {
    background: var(--gradient-1);
    color: white;
    box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
}
.btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 25px rgba(59, 130, 246, 0.4);
}

.btn-outline {
    background: transparent;
    color: var(--blue-400);
    border: 1px solid var(--blue-600);
}
.btn-outline:hover {
    background: rgba(59, 130, 246, 0.1);
    border-color: var(--blue-400);
    color: white;
}

.btn-sm {
    padding: 6px 14px;
    font-size: 0.8rem;
}

.btn-danger {
    background: rgba(239, 68, 68, 0.15);
    color: #ef4444;
    border: 1px solid rgba(239, 68, 68, 0.3);
}
.btn-danger:hover {
    background: rgba(239, 68, 68, 0.25);
}

/* ===== КОНТЕЙНЕР ===== */
.container {
    max-width: 1400px;
    margin: 0 auto;
    padding: 32px;
}

/* ===== КАРТОЧКИ ===== */
.card {
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-lg);
    padding: 32px;
    box-shadow: var(--shadow-md);
    transition: var(--transition);
}
.card:hover {
    border-color: var(--border-glow);
    box-shadow: var(--shadow-lg), var(--shadow-glow);
}

/* ===== ФОРМЫ ===== */
.form-group {
    margin-bottom: 20px;
}

.form-label {
    display: block;
    color: var(--text-secondary);
    margin-bottom: 8px;
    font-size: 0.85rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.form-control {
    width: 100%;
    padding: 12px 16px;
    background: var(--bg-glass);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: 1rem;
    transition: var(--transition);
    outline: none;
}
.form-control:focus {
    border-color: var(--blue-500);
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    background: rgba(255, 255, 255, 0.05);
}
.form-control::placeholder {
    color: var(--text-muted);
}

/* ===== ТАБЛИЦА ===== */
.table-container {
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-color);
    border-radius: var(--radius-lg);
    overflow: hidden;
    box-shadow: var(--shadow-md);
}

.table {
    width: 100%;
    border-collapse: collapse;
}

.table thead {
    background: rgba(30, 58, 138, 0.3);
}

.table th {
    padding: 16px 20px;
    text-align: left;
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--blue-400);
    border-bottom: 2px solid var(--border-glow);
}

.table td {
    padding: 16px 20px;
    border-bottom: 1px solid var(--border-color);
    font-size: 0.9rem;
    color: var(--text-secondary);
}

.table tbody tr {
    transition: var(--transition);
}
.table tbody tr:hover {
    background: rgba(59, 130, 246, 0.05);
}
.table tbody tr:last-child td {
    border-bottom: none;
}

/* ===== БЕЙДЖИ СТАТУСОВ ===== */
.badge {
    display: inline-block;
    padding: 6px 14px;
    border-radius: var(--radius-xl);
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
.badge-new {
    background: rgba(59, 130, 246, 0.15);
    color: var(--blue-400);
    border: 1px solid rgba(59, 130, 246, 0.3);
}
.badge-processing {
    background: rgba(245, 158, 11, 0.15);
    color: #f59e0b;
    border: 1px solid rgba(245, 158, 11, 0.3);
}
.badge-processed {
    background: rgba(34, 197, 94, 0.15);
    color: #22c55e;
    border: 1px solid rgba(34, 197, 94, 0.3);
}

/* ===== УВЕДОМЛЕНИЯ ===== */
.toast {
    position: fixed;
    top: 24px;
    right: 24px;
    z-index: 1000;
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--blue-600);
    border-radius: var(--radius-lg);
    padding: 20px 24px;
    box-shadow: var(--shadow-lg), 0 0 40px rgba(59, 130, 246, 0.2);
    min-width: 350px;
    animation: slideIn 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    display: none;
}
.toast.show {
    display: block;
}
.toast-header {
    color: var(--blue-400);
    font-weight: 600;
    margin-bottom: 6px;
    font-size: 0.9rem;
    display: flex;
    align-items: center;
    gap: 8px;
}
.toast-body {
    color: var(--text-secondary);
    font-size: 0.85rem;
}

@keyframes slideIn {
    from {
        transform: translateX(100%);
        opacity: 0;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}
@keyframes slideOut {
    from {
        transform: translateX(0);
        opacity: 1;
    }
    to {
        transform: translateX(100%);
        opacity: 0;
    }
}

/* ===== АВТОРИЗАЦИЯ ===== */
.auth-container {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    padding: 20px;
}

.auth-card {
    width: 100%;
    max-width: 420px;
}

.auth-icon {
    width: 60px;
    height: 60px;
    background: var(--gradient-1);
    border-radius: var(--radius-lg);
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 20px;
    font-size: 28px;
    box-shadow: 0 8px 30px rgba(59, 130, 246, 0.3);
}

.auth-title {
    text-align: center;
    font-size: 1.5rem;
    font-weight: 700;
    margin-bottom: 8px;
    background: var(--gradient-1);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.auth-subtitle {
    text-align: center;
    color: var(--text-muted);
    font-size: 0.9rem;
    margin-bottom: 32px;
}

/* ===== ЗАГОЛОВКИ СТРАНИЦ ===== */
.page-header {
    margin-bottom: 32px;
}

.page-title {
    font-size: 2rem;
    font-weight: 700;
    background: var(--gradient-1);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1px;
}

.page-subtitle {
    color: var(--text-muted);
    font-size: 0.95rem;
    margin-top: 4px;
}

/* ===== ПУСТОЕ СОСТОЯНИЕ ===== */
.empty-state {
    text-align: center;
    padding: 60px 20px;
    color: var(--text-muted);
}
.empty-state-icon {
    font-size: 64px;
    margin-bottom: 20px;
    opacity: 0.3;
}
.empty-state-text {
    font-size: 1.1rem;
}

/* ===== АНИМАЦИЯ ЗАГРУЗКИ ===== */
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}
.loading {
    animation: pulse 1.5s ease-in-out infinite;
}

/* ===== АДАПТИВ ===== */
@media (max-width: 768px) {
    .container { padding: 16px; }
    .navbar { padding: 12px 16px; }
    .navbar-brand { font-size: 1.1rem; }
    .table th, .table td { padding: 10px 12px; font-size: 0.8rem; }
    .toast { min-width: auto; left: 16px; right: 16px; }
}
"""

# ===== СТРАНИЦА ВХОДА =====
LOGIN_HTML = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Вход | Student Consultant</title>
    <style>{STYLES}</style>
</head>
<body>
    <div class="auth-container">
        <div class="auth-card">
            <div class="card">
                <div class="auth-icon">🔐</div>
                <h1 class="auth-title">Student Consultant</h1>
                <p class="auth-subtitle">Войдите в панель управления</p>
                
                <div id="error-message" style="display: none; background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); color: #ef4444; padding: 12px 16px; border-radius: 8px; margin-bottom: 20px; font-size: 0.85rem;"></div>
                
                <form id="login-form" onsubmit="handleLogin(event)">
                    <div class="form-group">
                        <label class="form-label" for="username">Логин</label>
                        <input type="text" class="form-control" id="username" placeholder="admin" required autofocus>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label" for="password">Пароль</label>
                        <input type="password" class="form-control" id="password" placeholder="••••••••" required>
                    </div>
                    
                    <button type="submit" class="btn btn-primary" style="width: 100%;">
                        Войти в систему
                    </button>
                </form>
            </div>
        </div>
    </div>
    
    <script>
        async function handleLogin(event) {{
            event.preventDefault();
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const errorDiv = document.getElementById('error-message');
            const btn = event.target.querySelector('button');
            
            btn.textContent = 'Вход...';
            btn.disabled = true;
            
            try {{
                const formData = new FormData();
                formData.append('username', username);
                formData.append('password', password);
                
                const response = await fetch('/api/auth/login', {{ method: 'POST', body: formData }});
                
                if (response.ok) {{
                    const data = await response.json();
                    localStorage.setItem('access_token', data.access_token);
                    window.location.href = '/admin/dashboard';
                }} else {{
                    const error = await response.json();
                    errorDiv.textContent = error.detail || 'Неверный логин или пароль';
                    errorDiv.style.display = 'block';
                }}
            }} catch (error) {{
                errorDiv.textContent = 'Ошибка соединения с сервером';
                errorDiv.style.display = 'block';
            }} finally {{
                btn.textContent = 'Войти в систему';
                btn.disabled = false;
            }}
        }}
    </script>
</body>
</html>"""

# ===== СТРАНИЦА ДАШБОРДА =====
DASHBOARD_HTML = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Дашборд | Student Consultant</title>
    <style>{STYLES}</style>
</head>
<body>
    <nav class="navbar">
        <span class="navbar-brand">✦ Student Consultant</span>
        <div class="navbar-actions">
            <span class="navbar-user">👤 Администратор</span>
            <a href="/admin/notifications" class="btn btn-outline btn-sm">Уведомления</a>
            <button onclick="logout()" class="btn btn-danger btn-sm">Выйти</button>
        </div>
    </nav>
    
    <div class="toast" id="toast">
        <div class="toast-header">🔔 Новый запрос</div>
        <div class="toast-body" id="toast-body"></div>
    </div>
    
    <div class="container">
        <div class="page-header">
            <h1 class="page-title">Панель запросов</h1>
            <p class="page-subtitle">Управление обращениями студентов</p>
        </div>
        
        <div class="table-container">
            <table class="table">
                <thead>
                    <tr>
                        <th>Дата</th>
                        <th>Студент</th>
                        <th>Телефон</th>
                        <th>Факультет</th>
                        <th>Курс</th>
                        <th>Вопрос</th>
                        <th>Статус</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody id="requests-tbody">
                    <tr><td colspan="8" class="loading" style="text-align: center;">Загрузка данных...</td></tr>
                </tbody>
            </table>
        </div>
    </div>
    
    <script>
        function logout() {{ localStorage.removeItem('access_token'); window.location.href = '/admin/login'; }}
        
        function getStatusBadge(status) {{
            const badges = {{
                'new': '<span class="badge badge-new">Новый</span>',
                'processing': '<span class="badge badge-processing">В обработке</span>',
                'processed': '<span class="badge badge-processed">Обработан</span>'
            }};
            return badges[status] || status;
        }}
        
        async function loadRequests() {{
            const token = localStorage.getItem('access_token');
            if (!token) {{ window.location.href = '/admin/login'; return; }}
            
            try {{
                const response = await fetch('/api/requests/', {{ headers: {{ 'Authorization': `Bearer ${{token}}` }} }});
                
                if (response.status === 401) {{ logout(); return; }}
                
                if (response.ok) {{
                    const requests = await response.json();
                    renderRequests(requests);
                }}
            }} catch (error) {{ console.error('Error:', error); }}
        }}
        
        function renderRequests(requests) {{
            const tbody = document.getElementById('requests-tbody');
            
            if (!requests || requests.length === 0) {{
                tbody.innerHTML = '<tr><td colspan="8"><div class="empty-state"><div class="empty-state-icon">📭</div><div class="empty-state-text">Нет запросов</div></div></td></tr>';
                return;
            }}
            
            tbody.innerHTML = requests.map(r => `
                <tr>
                    <td>${{new Date(r.created_at).toLocaleString('ru-RU')}}</td>
                    <td style="color: #f1f5f9; font-weight: 500;">${{r.fio}}</td>
                    <td>${{r.phone}}</td>
                    <td>${{r.faculty}}</td>
                    <td>${{r.course}}</td>
                    <td style="max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${{r.question_text}}</td>
                    <td>${{getStatusBadge(r.status)}}</td>
                    <td>
                        <button class="btn btn-outline btn-sm" onclick="processRequest('${{r.id}}')" ${{r.status === 'processed' ? 'disabled' : ''}}>
                            ✓ Обработать
                        </button>
                    </td>
                </tr>
            `).join('');
        }}
        
        async function processRequest(id) {{
            const token = localStorage.getItem('access_token');
            try {{
                const response = await fetch(`/api/requests/${{id}}`, {{
                    method: 'PATCH',
                    headers: {{ 'Authorization': `Bearer ${{token}}`, 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ status: 'processed' }})
                }});
                if (response.ok) loadRequests();
            }} catch (error) {{ console.error('Error:', error); }}
        }}
        
        function showToast(message) {{
            const toast = document.getElementById('toast');
            document.getElementById('toast-body').textContent = message;
            toast.classList.add('show');
            setTimeout(() => toast.classList.remove('show'), 5000);
        }}
        
        function connectWebSocket() {{
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const ws = new WebSocket(`${{protocol}}//${{window.location.host}}/ws/notifications`);
            
            ws.onmessage = function(event) {{
                const data = JSON.parse(event.data);
                if (data.type === 'new_request') {{
                    showToast(`Новый запрос от ${{data.data.fio}}: ${{data.data.question_text}}`);
                    loadRequests();
                }}
            }};
            
            ws.onclose = () => setTimeout(connectWebSocket, 3000);
        }}
        
        loadRequests();
        connectWebSocket();
    </script>
</body>
</html>"""

# ===== СТРАНИЦА УВЕДОМЛЕНИЙ =====
NOTIFICATIONS_HTML = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Уведомления | Student Consultant</title>
    <style>{STYLES}</style>
</head>
<body>
    <nav class="navbar">
        <span class="navbar-brand">✦ Student Consultant</span>
        <div class="navbar-actions">
            <a href="/admin/dashboard" class="btn btn-outline btn-sm">← Дашборд</a>
            <button onclick="logout()" class="btn btn-danger btn-sm">Выйти</button>
        </div>
    </nav>
    
    <div class="container">
        <div class="page-header">
            <h1 class="page-title">Уведомления</h1>
            <p class="page-subtitle">История последних запросов</p>
        </div>
        
        <div id="notifications-list">
            <div class="loading" style="text-align: center; padding: 40px; color: var(--text-muted);">Загрузка...</div>
        </div>
    </div>
    
    <script>
        function logout() {{ localStorage.removeItem('access_token'); window.location.href = '/admin/login'; }}
        
        async function loadNotifications() {{
            const token = localStorage.getItem('access_token');
            if (!token) {{ window.location.href = '/admin/login'; return; }}
            
            try {{
                const response = await fetch('/api/requests/', {{ headers: {{ 'Authorization': `Bearer ${{token}}` }} }});
                if (response.ok) {{
                    const data = await response.json();
                    const list = document.getElementById('notifications-list');
                    
                    if (!data || data.length === 0) {{
                        list.innerHTML = '<div class="empty-state"><div class="empty-state-icon">🔔</div><div class="empty-state-text">Нет уведомлений</div></div>';
                        return;
                    }}
                    
                    list.innerHTML = data.map(r => `
                        <div class="card" style="margin-bottom: 12px; padding: 20px 24px;">
                            <div style="display: flex; justify-content: space-between; align-items: start;">
                                <div>
                                    <div style="font-weight: 600; color: #f1f5f9; margin-bottom: 4px;">${{r.fio}}</div>
                                    <div style="color: var(--text-secondary); font-size: 0.85rem;">${{r.question_text}}</div>
                                    <div style="color: var(--text-muted); font-size: 0.75rem; margin-top: 8px;">
                                        ${{r.faculty}} • ${{r.course}} курс • ${{r.phone}}
                                    </div>
                                </div>
                                <div>${{r.status === 'new' ? '<span class="badge badge-new">Новый</span>' : r.status === 'processed' ? '<span class="badge badge-processed">Обработан</span>' : '<span class="badge badge-processing">В обработке</span>'}}</div>
                            </div>
                        </div>
                    `).join('');
                }}
            }} catch (error) {{ console.error('Error:', error); }}
        }}
        
        loadNotifications();
    </script>
</body>
</html>"""


# ===== ЭНДПОИНТЫ =====

@router.get("/login")
async def login_page():
    """Страница входа."""
    return HTMLResponse(content=LOGIN_HTML)


@router.get("/dashboard")
async def dashboard_page():
    """Дашборд."""
    html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Дашборд | Student Consultant</title>
    <style>{STYLES}</style>
</head>
<body>
    <nav class="navbar">
        <span class="navbar-brand">✦ Student Consultant</span>
        <div class="navbar-actions">
            <span class="navbar-user">👤 Администратор</span>
            <a href="/admin/notifications" class="btn btn-outline btn-sm">Уведомления</a>
            <button onclick="logout()" class="btn btn-danger btn-sm">Выйти</button>
        </div>
    </nav>

    <div class="toast" id="toast">
        <div class="toast-header">🔔 Новый запрос</div>
        <div class="toast-body" id="toast-body"></div>
    </div>

    <div class="container">
        <div class="page-header">
            <h1 class="page-title">Панель запросов</h1>
            <p class="page-subtitle">Управление обращениями студентов</p>
        </div>

        <div class="table-container">
            <table class="table">
                <thead>
                    <tr>
                        <th>Дата</th>
                        <th>Студент</th>
                        <th>Телефон</th>
                        <th>Факультет</th>
                        <th>Курс</th>
                        <th>Вопрос</th>
                        <th>Документы</th>
                        <th>Статус</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody id="t"></tbody>
            </table>
        </div>
    </div>

    <script>
        async function load() {{
            const t = localStorage.getItem('access_token');
            if (!t) {{ location.href = '/admin/login'; return; }}

            const r = await fetch('/api/requests/', {{ headers: {{ 'Authorization': 'Bearer ' + t }} }});
            const d = await r.json();
            const tb = document.getElementById('t');

            if (!d.length) {{
                tb.innerHTML = '<tr><td colspan="9"><div class="empty-state"><div class="empty-state-icon">📭</div><div class="empty-state-text">Нет запросов</div></div></td></tr>';
                return;
            }}

            tb.innerHTML = d.map(r => {{
                let docs = '<span style="color: var(--text-muted); font-size: 0.75rem;">Нет файлов</span>';
                if (r.documents && r.documents.length) {{
                    docs = r.documents.map(f => 
                        `<a href="/uploads/${{f.filepath}}" download style="color:#60a5fa;font-size:0.75rem;display:block;">📄 ${{f.filename.length > 15 ? f.filename.slice(0,13)+'...' : f.filename}}</a>`
                    ).join('');
                }}

                const badges = {{
                    'new': '<span class="badge badge-new">Новый</span>',
                    'processing': '<span class="badge badge-processing">В обработке</span>',
                    'processed': '<span class="badge badge-processed">Обработан</span>'
                }};

                const processed = r.status === 'processed';

                return `<tr>
                    <td>${{new Date(r.created_at).toLocaleString('ru-RU')}}</td>
                    <td style="color:#f1f5f9;font-weight:500;">${{r.fio}}</td>
                    <td>${{r.phone}}</td>
                    <td>${{r.faculty}}</td>
                    <td>${{r.course}}</td>
                    <td style="max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${{r.question_text}}">${{r.question_text}}</td>
                    <td>${{docs}}</td>
                    <td>${{badges[r.status] || r.status}}</td>
                    <td style="display:flex;gap:6px;">
                        <button class="btn btn-outline btn-sm" onclick="proc('${{r.id}}')" ${{processed ? 'disabled' : ''}}>✓</button>
                        <button class="btn btn-danger btn-sm" onclick="del('${{r.id}}')">🗑</button>
                    </td>
                </tr>`;
            }}).join('');
        }}

        async function proc(id) {{
            const t = localStorage.getItem('access_token');
            await fetch(`/api/requests/${{id}}`, {{
                method: 'PATCH',
                headers: {{ 'Authorization': 'Bearer ' + t, 'Content-Type': 'application/json' }},
                body: JSON.stringify({{ status: 'processed' }})
            }});
            load();
        }}

        async function del(id) {{
            if (!confirm('Удалить запрос навсегда? Документы тоже удалятся.')) return;

            const t = localStorage.getItem('access_token');
            const r = await fetch(`/api/requests/${{id}}`, {{
                method: 'DELETE',
                headers: {{ 'Authorization': 'Bearer ' + t }}
            }});

            if (r.ok) {{
                load();
            }} else {{
                alert('Ошибка удаления');
            }}
        }}

        function logout() {{ localStorage.removeItem('access_token'); location.href = '/admin/login'; }}

        function showToast(msg) {{
            const toast = document.getElementById('toast');
            document.getElementById('toast-body').textContent = msg;
            toast.classList.add('show');
            setTimeout(() => toast.classList.remove('show'), 5000);
        }}

        // WebSocket
        (function ws() {{
            const p = location.protocol === 'https:' ? 'wss:' : 'ws:';
            const s = new WebSocket(`${{p}}//${{location.host}}/ws/notifications`);
            s.onmessage = e => {{
                const d = JSON.parse(e.data);
                if (d.type === 'new_request') {{
                    showToast(`Новый запрос: ${{d.data.fio}}`);
                    load();
                }}
            }};
            s.onclose = () => setTimeout(ws, 3000);
        }})();

        load();
    </script>
</body>
</html>"""
    return HTMLResponse(content=html_content)


@router.get("/notifications")
async def notifications_page():
    """Уведомления."""
    return HTMLResponse(content=NOTIFICATIONS_HTML)


# ===== WEBSOCKET =====

@ws_router.websocket("/ws/notifications")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)