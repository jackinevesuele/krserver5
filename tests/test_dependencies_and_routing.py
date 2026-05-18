def test_users_me_returns_current_user(client, user_headers):
    response = client.get("/users/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_users_me_without_header_returns_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_on_admin_stats(client, user_headers):
    response = client.get("/admin/stats", headers=user_headers)

    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client, user_headers, second_user_headers, admin_headers, valid_task):
    client.post("/tasks", json={**valid_task, "title": "Task 1", "status": "todo"}, headers=user_headers)
    client.post("/tasks", json={**valid_task, "title": "Task 2", "status": "done"}, headers=second_user_headers)
    client.post("/tasks", json={**valid_task, "title": "Task 3", "status": "done"}, headers=second_user_headers)

    response = client.get("/admin/stats", headers=admin_headers)

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 0, "done": 2},
    }


def test_regular_user_cannot_delete_foreign_task_through_tasks_router(client, user_headers, second_user_headers, valid_task):
    created = client.post("/tasks", json=valid_task, headers=second_user_headers).json()

    response = client.delete(f"/tasks/{created['id']}", headers=user_headers)

    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client, user_headers, admin_headers, valid_task):
    created = client.post("/tasks", json=valid_task, headers=user_headers).json()

    response = client.delete(f"/admin/tasks/{created['id']}", headers=admin_headers)
    get_response = client.get(f"/tasks/{created['id']}", headers=user_headers)

    assert response.status_code == 204
    assert get_response.status_code == 404


def test_openapi_has_required_router_tags(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert "tasks" in schema["paths"]["/tasks"]["get"]["tags"]
    assert "users" in schema["paths"]["/users/me"]["get"]["tags"]
    assert "admin" in schema["paths"]["/admin/stats"]["get"]["tags"]
