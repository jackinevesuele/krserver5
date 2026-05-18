# Контрольная работа 5

## Установка и запуск локально

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

## Проверка API

Health check:

```bash
curl http://localhost:8000/health
```

Создание задачи:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"title":"Подготовить тесты","description":"Написать интеграционные тесты","status":"todo","priority":4}'
```

Получение списка задач:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Фильтрация задач:

```bash
curl "http://localhost:8000/tasks?status=todo&min_priority=3" -H "X-User-Id: 10"
```

Изменение статуса:

```bash
curl -X PATCH http://localhost:8000/tasks/1/status \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{"status":"done"}'
```

Удаление задачи:

```bash
curl -X DELETE http://localhost:8000/tasks/1 -H "X-User-Id: 10"
```

Текущий пользователь:

```bash
curl http://localhost:8000/users/me -H "X-User-Id: 10" -H "X-User-Role: user"
```

Статистика администратора:

```bash
curl http://localhost:8000/admin/stats -H "X-User-Id: 1" -H "X-User-Role: admin"
```

Пользователи WebSocket-комнаты:

```bash
curl http://localhost:8000/rooms/python/users
```
