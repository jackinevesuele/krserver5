def test_create_task_success(client, user_headers, valid_task):
    response = client.post("/tasks", json=valid_task, headers=user_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == valid_task["title"]
    assert data["owner_id"] == 10


def test_create_task_short_title_returns_422(client, user_headers, valid_task):
    payload = {**valid_task, "title": "ab"}

    response = client.post("/tasks", json=payload, headers=user_headers)

    assert response.status_code == 422


def test_missing_x_user_id_returns_401(client, valid_task):
    response = client.post("/tasks", json=valid_task)

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client, user_headers, second_user_headers, valid_task):
    client.post("/tasks", json={**valid_task, "title": "Задача первого"}, headers=user_headers)
    client.post("/tasks", json={**valid_task, "title": "Задача второго"}, headers=second_user_headers)

    response = client.get("/tasks", headers=user_headers)

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Задача первого"
    assert tasks[0]["owner_id"] == 10


def test_filter_tasks_by_status_and_min_priority(client, user_headers, valid_task):
    client.post("/tasks", json={**valid_task, "title": "Todo task", "status": "todo", "priority": 2}, headers=user_headers)
    client.post("/tasks", json={**valid_task, "title": "Done task", "status": "done", "priority": 5}, headers=user_headers)
    client.post("/tasks", json={**valid_task, "title": "Progress task", "status": "in_progress", "priority": 4}, headers=user_headers)

    response = client.get("/tasks?status=done&min_priority=4", headers=user_headers)

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Done task"


def test_update_task_status_success(client, user_headers, valid_task):
    created = client.post("/tasks", json=valid_task, headers=user_headers).json()

    response = client.patch(f"/tasks/{created['id']}/status", json={"status": "done"}, headers=user_headers)

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_or_missing_task_returns_404(client, user_headers, second_user_headers, valid_task):
    created = client.post("/tasks", json=valid_task, headers=second_user_headers).json()

    foreign_response = client.get(f"/tasks/{created['id']}", headers=user_headers)
    missing_response = client.get("/tasks/999", headers=user_headers)

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_success(client, user_headers, valid_task):
    created = client.post("/tasks", json=valid_task, headers=user_headers).json()

    response = client.delete(f"/tasks/{created['id']}", headers=user_headers)
    get_response = client.get(f"/tasks/{created['id']}", headers=user_headers)

    assert response.status_code == 204
    assert response.text == ""
    assert get_response.status_code == 404


def test_health_route(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
