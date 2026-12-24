import pytest

from orchestrator.models import Task, TaskStatus
from orchestrator.task_graph import TaskGraph


def task(task_id: str, dependencies: list[str] | None = None) -> Task:
    return Task(task_id=task_id, agent_role="backend", objective=task_id, dependencies=dependencies or [])


def test_ready_tasks_respect_dependencies() -> None:
    graph = TaskGraph()
    first = task("first")
    second = task("second", ["first"])
    graph.add(first)
    graph.add(second)
    assert [item.task_id for item in graph.ready()] == ["first"]
    first.status = TaskStatus.COMPLETED
    assert [item.task_id for item in graph.ready()] == ["second"]


def test_cycle_is_rejected() -> None:
    graph = TaskGraph()
    graph.add(task("a", ["b"]))
    graph.add(task("b", ["a"]))
    with pytest.raises(ValueError, match="cycle"):
        graph.validate()


def test_missing_dependency_is_rejected() -> None:
    graph = TaskGraph()
    graph.add(task("a", ["missing"]))
    with pytest.raises(ValueError, match="missing dependencies"):
        graph.validate()
