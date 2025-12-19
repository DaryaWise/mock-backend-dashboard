from flask import Flask, render_template, request, jsonify
import requests
from datetime import datetime

app = Flask(__name__)
MOCK_API_URL = "http://localhost:5001"  # URL мок-сервера

@app.route('/')
def index():
    """Главная страница с поиском клиентов"""
    return render_template('index.html')

@app.route('/api/search-clients', methods=['GET'])
def search_clients():
    """Поиск клиентов по имени"""
    search_query = request.args.get('q', '')
    
    try:
        response = requests.get(
            f"{MOCK_API_URL}/api/v1/clients",
            params={'search': search_query, 'limit': 10}
        )
        response.raise_for_status()
        return jsonify(response.json())
    except requests.RequestException as e:
        return jsonify({
            "error": f"Ошибка при запросе к API: {str(e)}",
            "data": [],
            "total": 0
        }), 500

@app.route('/api/client-tasks', methods=['GET'])
def get_client_tasks():
    """Получение задач клиента"""
    client_id = request.args.get('client_id')
    
    if not client_id:
        return jsonify({"error": "Не указан client_id"}), 400
    
    try:
        # Получаем задачи клиента
        tasks_response = requests.get(
            f"{MOCK_API_URL}/api/v1/tasks",
            params={'client_id': client_id, 'limit': 10}
        )
        tasks_response.raise_for_status()
        tasks_data = tasks_response.json()
        
        # Для каждой задачи получаем комментарии и проверяем наличие проблем
        tasks_with_problems = []
        for task in tasks_data.get('data', []):
            comments_response = requests.get(
                f"{MOCK_API_URL}/api/v1/tasks/{task['id']}/comments"
            )
            
            if comments_response.status_code == 200:
                comments_data = comments_response.json()
                task['has_problems'] = comments_data.get('has_problems', False)
                task['comments_count'] = comments_data.get('total', 0)
                task['problem_comments'] = [
                    comment for comment in comments_data.get('data', [])
                    if any(keyword in comment['text'].lower() 
                          for keyword in ['ошибка', 'проблема', 'баг', 'не работает', 
                                         'срочно', 'critical', 'error', 'fail', 'issue'])
                ]
            else:
                task['has_problems'] = False
                task['comments_count'] = 0
                task['problem_comments'] = []
            
            tasks_with_problems.append(task)
        
        return jsonify({
            "data": tasks_with_problems,
            "total": len(tasks_with_problems),
            "client_id": client_id
        })
        
    except requests.RequestException as e:
        return jsonify({
            "error": f"Ошибка при запросе к API: {str(e)}",
            "data": [],
            "total": 0
        }), 500

@app.route('/api/task-comments', methods=['GET'])
def get_task_comments():
    """Получение комментариев задачи"""
    task_id = request.args.get('task_id')
    
    if not task_id:
        return jsonify({"error": "Не указан task_id"}), 400
    
    try:
        response = requests.get(
            f"{MOCK_API_URL}/api/v1/tasks/{task_id}/comments"
        )
        response.raise_for_status()
        return jsonify(response.json())
    except requests.RequestException as e:
        return jsonify({
            "error": f"Ошибка при запросе к API: {str(e)}",
            "data": [],
            "total": 0
        }), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)