document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const clientsList = document.getElementById('clientsList');
    const tasksSection = document.getElementById('tasksSection');
    const tasksList = document.getElementById('tasksList');
    const clientNameElement = document.getElementById('clientName');
    const loadingElement = document.getElementById('loading');
    const commentsModal = document.getElementById('commentsModal');
    const closeModal = document.getElementById('closeModal');
    const modalBody = document.getElementById('modalBody');
    const modalLoading = document.getElementById('modalLoading');

    let currentClientId = null;
    let currentClientName = null;

    // Поиск клиентов при вводе
    searchInput.addEventListener('input', debounce(searchClients, 500));
    searchBtn.addEventListener('click', searchClients);

    // Нажатие Enter для поиска
    searchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchClients();
        }
    });

    // Закрытие модального окна
    closeModal.addEventListener('click', () => {
        commentsModal.style.display = 'none';
    });

    // Закрытие модального окна при клике вне его
    window.addEventListener('click', (e) => {
        if (e.target === commentsModal) {
            commentsModal.style.display = 'none';
        }
    });

    // Поиск клиентов
    async function searchClients() {
        const query = searchInput.value.trim();
        
        if (!query) {
            showEmptyState(clientsList, 'Введите имя клиента для поиска');
            return;
        }

        showLoading(true);
        
        try {
            const response = await fetch(`/api/search-clients?q=${encodeURIComponent(query)}`);
            const data = await response.json();
            
            if (data.data && data.data.length > 0) {
                displayClients(data.data);
            } else {
                showEmptyState(clientsList, 'Клиенты не найдены');
                tasksSection.style.display = 'none';
            }
        } catch (error) {
            console.error('Ошибка поиска клиентов:', error);
            showError(clientsList, 'Ошибка при поиске клиентов');
        } finally {
            showLoading(false);
        }
    }

    // Отображение списка клиентов
    function displayClients(clients) {
        clientsList.innerHTML = '';
        
        clients.forEach(client => {
            const clientCard = document.createElement('div');
            clientCard.className = 'client-card';
            clientCard.dataset.id = client.id;
            clientCard.dataset.name = client.name;
            
            clientCard.innerHTML = `
                <div class="client-name">${client.name}</div>
                <div class="client-info">
                    <div><i class="fas fa-envelope"></i> ${client.email}</div>
                    <div><i class="fas fa-phone"></i> ${client.phone}</div>
                    <div><i class="fas fa-id-badge"></i> ID: ${client.id}</div>
                </div>
            `;
            
            clientCard.addEventListener('click', () => loadClientTasks(client.id, client.name));
            clientsList.appendChild(clientCard);
        });
    }

    // Загрузка задач клиента
    async function loadClientTasks(clientId, clientName) {
        // Убираем выделение с предыдущего клиента
        document.querySelectorAll('.client-card').forEach(card => {
            card.classList.remove('active');
        });
        
        // Выделяем текущего клиента
        const currentCard = document.querySelector(`.client-card[data-id="${clientId}"]`);
        if (currentCard) {
            currentCard.classList.add('active');
        }
        
        currentClientId = clientId;
        currentClientName = clientName;
        
        clientNameElement.textContent = clientName;
        tasksSection.style.display = 'block';
        tasksList.innerHTML = '<div class="loading"><div class="spinner"></div><p>Загрузка задач...</p></div>';
        
        try {
            const response = await fetch(`/api/client-tasks?client_id=${clientId}`);
            const data = await response.json();
            
            if (data.data && data.data.length > 0) {
                displayTasks(data.data);
            } else {
                tasksList.innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-tasks"></i>
                        <p>У клиента нет задач</p>
                    </div>
                `;
            }
        } catch (error) {
            console.error('Ошибка загрузки задач:', error);
            tasksList.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-exclamation-triangle"></i>
                    <p>Ошибка при загрузке задач</p>
                </div>
            `;
        }
    }

    // Отображение задач
    function displayTasks(tasks) {
        tasksList.innerHTML = '';
        
        tasks.forEach(task => {
            const taskCard = document.createElement('div');
            taskCard.className = `task-card ${task.has_problems ? 'problem' : ''}`;
            taskCard.dataset.id = task.id;
            
            // Определяем класс статуса
            let statusClass = 'status-in-progress';
            if (task.status.includes('завершена')) {
                statusClass = 'status-completed';
            } else if (task.status.includes('ожидании')) {
                statusClass = 'status-pending';
            } else if (task.status.includes('проблема')) {
                statusClass = 'status-problem';
            }
            
            taskCard.innerHTML = `
                <div class="task-header">
                    <div class="task-title">${task.title}</div>
                    <div class="task-status ${statusClass}">${task.status}</div>
                </div>
                <div class="task-details">
                    <div><i class="fas fa-flag"></i> Приоритет: ${task.priority}</div>
                    <div><i class="fas fa-calendar"></i> Создана: ${task.created_at}</div>
                </div>
                ${task.has_problems ? `
                    <div class="problem-badge">
                        <i class="fas fa-exclamation-triangle"></i>
                        ПРОБЛЕМА в комментариях
                    </div>
                ` : ''}
                <div class="task-actions">
                    <div class="comments-info">
                        <i class="fas fa-comment"></i>
                        ${task.comments_count || 0} комментариев
                    </div>
                    <button class="view-comments-btn" onclick="loadComments(${task.id})">
                        <i class="fas fa-eye"></i>
                        Просмотреть комментарии
                    </button>
                </div>
            `;
            
            tasksList.appendChild(taskCard);
        });
    }

    // Загрузка комментариев задачи
    window.loadComments = async function(taskId) {
        modalBody.innerHTML = '';
        modalLoading.style.display = 'block';
        commentsModal.style.display = 'flex';
        
        try {
            const response = await fetch(`/api/task-comments?task_id=${taskId}`);
            const data = await response.json();
            
            modalLoading.style.display = 'none';
            
            if (data.data && data.data.length > 0) {
                displayComments(data.data);
            } else {
                modalBody.innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-comments"></i>
                        <p>Нет комментариев к этой задаче</p>
                    </div>
                `;
            }
        } catch (error) {
            console.error('Ошибка загрузки комментариев:', error);
            modalLoading.style.display = 'none';
            modalBody.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-exclamation-triangle"></i