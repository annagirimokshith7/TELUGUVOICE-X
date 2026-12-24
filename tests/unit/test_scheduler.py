import asyncio

from orchestrator.models import Task, TaskResult, TaskStatus
from orchestrator.scheduler import Scheduler


async def test_scheduler_bounds_concurrency() -> None:
    scheduler = Scheduler(max_workers=2)
    tasks = [Task(task_id=str(index), agent_role="qa", objective="test") for index in range(6)]
    active = 0
    maximum = 0

    async def handler(task: Task) -> TaskResult:
        nonlocal active, maximum
        active += 1
        maximum = max(maximum, active)
        await asyncio.sleep(0.01)
        active -= 1
        return TaskResult(task_id=task.task_id, status=TaskStatus.COMPLETED)

    results = await scheduler.run(tasks, handler)
    assert len(results) == 6
    assert maximum == 2
