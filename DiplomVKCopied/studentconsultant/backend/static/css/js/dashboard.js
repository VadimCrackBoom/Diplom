/**
 * Общие функции для админ-панели
 */

// Проверка авторизации при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    // Если мы на защищенной странице и нет токена - редирект на логин
    const protectedPages = ['/admin/dashboard', '/admin/notifications'];
    const currentPath = window.location.pathname;

    if (protectedPages.includes(currentPath)) {
        const token = localStorage.getItem('access_token');
        if (!token) {
            window.location.href = '/admin/login';
        }
    }
});

// Функция для AJAX запросов с авторизацией
async function authorizedFetch(url, options = {}) {
    const token = localStorage.getItem('access_token');

    if (!token) {
        window.location.href = '/admin/login';
        throw new Error('No auth token');
    }

    const headers = {
        'Authorization': `Bearer ${token}`,
        ...options.headers
    };

    const response = await fetch(url, { ...options, headers });

    if (response.status === 401) {
        localStorage.removeItem('access_token');
        window.location.href = '/admin/login';
        throw new Error('Unauthorized');
    }

    return response;
}

// Форматирование даты
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('ru-RU', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Форматирование размера файла
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Показать уведомление на странице
function showAlert(message, type = 'info') {
    const alertHtml = `
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;

    const container = document.querySelector('.container-fluid');
    const alertDiv = document.createElement('div');
    alertDiv.innerHTML = alertHtml;
    container.insertBefore(alertDiv, container.firstChild);

    // Автоматически скрываем через 5 секунд
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}