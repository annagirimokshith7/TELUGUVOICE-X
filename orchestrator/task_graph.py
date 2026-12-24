from __future__ import annotations

from .models import Task, TaskStatus


class TaskGraph:
    def __init__(self) -> None:
        self._tasks: dict[str, Task] = {}

    def add(self, task: Task) -> None:
        if task.task_id in self._tasks:
            raise ValueError(f"duplicate task: {task.task_id}")
        self._tasks[task.task_id] = task

    def get(self, task_id: str) -> Task:
        return self._tasks[task_id]

    def all(self) -> list[Task]:
        return sorted(self._tasks.values(), key=lambda task: (task.created_at, task.task_id))

    def validate(self) -> None:
        task_ids = set(self._tasks)
        for task in self._tasks.values():
            missing = set(task.dependencies) - task_ids
            if missing:
                raise ValueError(f"task {task.task_id} has missing dependencies: {sorted(missing)}")
            if task.task_id in task.dependencies:
                raise ValueError(f"task {task.task_id} depends on itself")
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(task_id: str) -> None:
            if task_id in visiting:
                raise ValueError("dependency cycle detected")
            if task_id in visited:
                return
            visiting.add(task_id)
            for dependency in self._tasks[task_id].dependencies:
                visit(dependency)
            visiting.remove(task_id)
            visited.add(task_id)

        for task_id in self._tasks:
            visit(task_id)

    def ready(self) -> list[Task]:
        self.validate()
        return [
            task
            for task in self.all()
            if task.status == TaskStatus.PENDING
            and all(self._tasks[dependency].status == TaskStatus.COMPLETED for dependency in task.dependencies)
        ]

    def blocked(self) -> list[Task]:
        return [
            task
            for task in self.all()
            if task.status == TaskStatus.PENDING
            and any(
                self._tasks[dependency].status in {TaskStatus.FAILED, TaskStatus.BLOCKED}
                for dependency in task.dependencies
            )
        ]
