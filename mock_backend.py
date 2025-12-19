from flask import Flask, jsonify, request
import random
from datetime import datetime, timedelta

app = Flask(__name__)

# Mock данные для клиентов
mock_clients = [
    {"id": 2196574, "name": "Иванов Иван Иванович", "email": "ivanov@example.com", "phone": "+7 999 123-45-67"},
    {"id": 2196575, "name": "Иванов Петр Сергеевич", "email": "ivanov.p@example.com", "phone": "+7 999 123-45-68"},
    {"id": 2196576, "name": "Иванова Мария Петровна", "email": "ivanova@example.com", "phone": "+7 999 123-45-69"},
    {"id": 2196577, "name": "Петров Алексей Иванович", "email": "petrov@example.com", "phone": "+7 999 123-45-70"},
    {"id": 2196578, "name": "Сидоров Сергей Викторович", "email": "sidorov@example.com", "phone": "+7 999 123-45-71"},
    {"id": 2196579, "name": "Ивановский Артем Дмитриевич", "email": "ivanovsky@example.com", "phone": "+7 999 123-45-72"},
]

# Mock данные для задач
mock_tasks = {
    2196574: [
        {"id": 1001, "title": "Разработка API", "status": "в работе", "priority": "высокий", "created_at": "2024-01-15"},
        {"id": 1002, "title": "Исправление багов", "status": "завершена", "priority": "средний", "created_at": "2024-01-10"},
        {"id": 1003, "title": "Тестирование системы", "status": "в ожидании", "priority": "низкий", "created_at": "2024-01-20"},
        {"id": 1004, "title": "Документация", "status": "в работе", "priority": "средний", "created_at": "2024-01-18"},
        {"id": 1005, "title": "Оптимизация БД", "status": "проблема", "priority": "высокий", "created_at": "2024-01-22"},
    ],
    2196575: [
        {"id": 2001, "title": "Дизайн интерфейса", "status": "завершена", "priority": "средний", "created_at": "2024-01-12"},
        {"id": 2002, "title": "Верстка макетов", "status": "в работе", "priority": "высокий", "created_at": "2024-01-19"},
    ],
    2196576: [
        {"id": 3001, "title": "Настройка сервера", "status": "проблема", "priority": "высокий", "created_at": "2024-01-21"},
        {"id": 3002, "title": "Резервное копирование", "status": "в работе", "priority": "средний", "created_at": "2024-01-17"},
    ]
}

# Mock комментарии с проблемами
problem_keywords = ["ошибка", "проблема", "баг", "не работает", "срочно", "critical", "error", "fail", "issue", "bug"]

mock_comments = {
    1001: [
        {"id": 1, "author": "Разработчик", "text": "API работает стабильно", "created_at": "2024-01-16"},
        {"id": 2, "author": "Тестировщик", "text": "Протестировано успешно", "created_at": "2024-01-17"},
    ],
    1002: [
        {"id": 3, "author": "Менеджер", "text": "Все баги исправлены", "created_at": "2024-01-11"},
    ],
    1003: [
        {"id": 4, "author": "Тестировщик", "text": "Ожидаем данные для тестирования", "created_at": "2024-01-21"},
    ],
    1004: [
        {"id": 5, "author": "Документатор", "text": "Документация готова на 80%", "created_at": "2024-01-19"},
    ],
    1005: [
        {"id": 6, "author": "Админ БД", "text": "КРИТИЧЕСКАЯ ОШИБКА: потеря данных при миграции", "created_at": "2024-01-23"},
        {"id": 7, "author": "Разработчик", "text": "СРОЧНО: требуется откат миграции", "created_at": "2024-01-23"},
    ],
    3001: [
        {"id": 8, "author": "Системный администратор", "text": "ПРОБЛЕМА: сервер не запускается после обновления", "created_at": "2024-01-22"},
        {"id": 9, "author": "Техподдержка", "text": "Сервис недоступен для пользователей", "created_at": "2024-01-22"},
    ],
    2002: [
        {"id": 10, "author": "Дизайнер", "text": "БАГ: неправильно отображается на мобильных устройствах", "created_at": "2024-01-20"},
    ],
    3002: [
        {"id": 11, "author": "Администратор", "text": "Резервные копии создаются успешно", "created_at": "2024-01-18"},
    ]
}

@app.route('/api/v1/clients', methods=['GET'])
def get_clients():
    search = request.args.get('search', '').lower()
    limit = int(request.args.get('limit', 5))
    
    filtered_clients = []
    for client in mock_clients:
        if search in client['name'].lower():
            filtered_clients.append(client)
    
    return jsonify({
        "message": "Mock Server API для интервью",
        "version": "1.0.0",
        "data": filtered_clients[:limit],
        "total": len(filtered_clients)
    })

@app.route('/api/v1/tasks', methods=['GET'])
def get_tasks():
    client_id = int(request.args.get('client_id'))
    limit = int(request.args.get('limit', 3))
    
    tasks = mock_tasks.get(client_id, [])
    
    # Добавляем флаг has_problems для каждой задачи
    for task in tasks:
        task['has_problems'] = any(
            keyword in comment['text'].lower() 
            for comment in mock_comments.get(task['id'], []) 
            for keyword in problem_keywords
        )
    
    return jsonify({
        "message": "Mock Server API для интервью",
        "version": "1.0.0",
        "data": tasks[:limit],
        "total": len(tasks)
    })

@app.route('/api/v1/tasks/<int:task_id>/comments', methods=['GET'])
def get_task_comments(task_id):
    comments = mock_comments.get(task_id, [])
    
    # Проверяем наличие проблем в комментариях
    has_problems = any(
        any(keyword in comment['text'].lower() for keyword in problem_keywords)
        for comment in comments
    )
    
    return jsonify({
        "message": "Mock Server API для интервью",
        "version": "1.0.0",
        "data": comments,
        "has_problems": has_problems,
        "total": len(comments)
    })

@app.route('/')
def root():
    return jsonify({
        "message": "Mock Server API для интервью",
        "version": "1.0.0",
        "endpoints": [
            "GET /api/v1/clients?search=Иванов&limit=5",
            "GET /api/v1/tasks?client_id=2196574&limit=3",
            "GET /api/v1/tasks/:taskId/comments"
        ]
    })

if __name__ == '__main__':
    app.run(port=5001, debug=True)