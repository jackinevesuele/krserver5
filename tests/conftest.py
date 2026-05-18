import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.websocket import room_manager
from app.storage import task_storage


@pytest.fixture(autouse=True)
def clean_state():
    task_storage.reset()
    room_manager.reset()
    yield
    task_storage.reset()
    room_manager.reset()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def user_headers():
    return {"X-User-Id": "10", "X-User-Role": "user"}


@pytest.fixture
def second_user_headers():
    return {"X-User-Id": "20", "X-User-Role": "user"}


@pytest.fixture
def admin_headers():
    return {"X-User-Id": "1", "X-User-Role": "admin"}


@pytest.fixture
def valid_task():
    return {
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты",
        "status": "todo",
        "priority": 4,
    }
