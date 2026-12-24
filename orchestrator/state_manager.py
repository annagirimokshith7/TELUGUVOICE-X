from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any

from .models import Task


class StateManager:
    def __init__(self, path: str | Path = ":memory:") -> None:
        self.connection = sqlite3.connect(str(path), check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        with self.lock:
            self.connection.execute(
                "CREATE TABLE IF NOT EXISTS tasks (task_id TEXT PRIMARY KEY, payload TEXT NOT NULL)"
            )
            self.connection.execute(
                "CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
            )
            self.connection.commit()

    def save_task(self, task: Task) -> None:
        with self.lock:
            self.connection.execute(
                "INSERT INTO tasks(task_id, payload) VALUES (?, ?) ON CONFLICT(task_id) DO UPDATE SET payload = excluded.payload",
                (task.task_id, task.model_dump_json()),
            )
            self.connection.commit()

    def get_task(self, task_id: str) -> Task:
        with self.lock:
            row = self.connection.execute("SELECT payload FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
        if row is None:
            raise KeyError(task_id)
        return Task.model_validate_json(row["payload"])

    def list_tasks(self) -> list[Task]:
        with self.lock:
            rows = self.connection.execute("SELECT payload FROM tasks").fetchall()
        tasks = [Task.model_validate_json(row["payload"]) for row in rows]
        return sorted(tasks, key=lambda task: (task.created_at, task.task_id))

    def get_setting(self, key: str, default: Any = None) -> Any:
        with self.lock:
            row = self.connection.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        if row is None:
            return default
        return json.loads(row["value"])

    def set_setting(self, key: str, value: Any) -> None:
        with self.lock:
            self.connection.execute(
                "INSERT INTO settings(key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, json.dumps(value)),
            )
            self.connection.commit()

    def close(self) -> None:
        with self.lock:
            self.connection.close()
