from threading import Lock
from typing import Any


class TaskStorage:
    def __init__(self) -> None:
        self._tasks: dict[int, dict[str, Any]] = {}
        self._next_id = 1
        self._lock = Lock()

    def reset(self) -> None:
        with self._lock:
            self._tasks.clear()
            self._next_id = 1

    def create_task(self, data: dict[str, Any], owner_id: int) -> dict[str, Any]:
        with self._lock:
            task_id = self._next_id
            self._next_id += 1
            task = {"id": task_id, **data, "owner_id": owner_id}
            self._tasks[task_id] = task
            return task.copy()

    def list_tasks(
        self,
        owner_id: int,
        status: str | None = None,
        min_priority: int | None = None,
    ) -> list[dict[str, Any]]:
        tasks = [task.copy() for task in self._tasks.values() if task["owner_id"] == owner_id]
        if status is not None:
            tasks = [task for task in tasks if task["status"] == status]
        if min_priority is not None:
            tasks = [task for task in tasks if task["priority"] >= min_priority]
        return sorted(tasks, key=lambda task: task["id"])

    def get_task(self, task_id: int) -> dict[str, Any] | None:
        task = self._tasks.get(task_id)
        return task.copy() if task else None

    def get_user_task(self, task_id: int, owner_id: int) -> dict[str, Any] | None:
        task = self._tasks.get(task_id)
        if task is None or task["owner_id"] != owner_id:
            return None
        return task.copy()

    def update_status(self, task_id: int, owner_id: int, new_status: str) -> dict[str, Any] | None:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None or task["owner_id"] != owner_id:
                return None
            task["status"] = new_status
            return task.copy()

    def delete_user_task(self, task_id: int, owner_id: int) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None or task["owner_id"] != owner_id:
                return False
            del self._tasks[task_id]
            return True

    def delete_any_task(self, task_id: int) -> bool:
        with self._lock:
            return self._tasks.pop(task_id, None) is not None

    def stats(self) -> dict[str, Any]:
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for task in self._tasks.values():
            by_status[task["status"]] = by_status.get(task["status"], 0) + 1
        return {"total_tasks": len(self._tasks), "by_status": by_status}


task_storage = TaskStorage()
