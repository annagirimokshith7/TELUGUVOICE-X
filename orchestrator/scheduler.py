from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

from .models import Task, TaskResult


class Scheduler:
    def __init__(self, max_workers: int = 2) -> None:
        if max_workers < 1:
            raise ValueError("max_workers must be at least 1")
        self.max_workers = max_workers

    async def run(self, tasks: list[Task], handler: Callable[[Task], Awaitable[TaskResult]]) -> list[TaskResult]:
        semaphore = asyncio.Semaphore(self.max_workers)

        async def bounded(task: Task) -> TaskResult:
            async with semaphore:
                return await handler(task)

        return list(await asyncio.gather(*(bounded(task) for task in tasks)))
