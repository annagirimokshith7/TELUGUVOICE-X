from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    base_delay_seconds: float = 1.0
    max_delay_seconds: float = 30.0

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        if self.base_delay_seconds < 0:
            raise ValueError("base_delay_seconds must not be negative")

    def delays(self) -> list[float]:
        return [
            min(self.max_delay_seconds, self.base_delay_seconds * (2**attempt))
            for attempt in range(self.max_attempts - 1)
        ]

    async def execute(
        self,
        operation: Callable[[], Awaitable[object]],
        sleep: Callable[[float], Awaitable[object]] = asyncio.sleep,
    ) -> object:
        delays = self.delays()
        for attempt in range(self.max_attempts):
            try:
                return await operation()
            except Exception:
                if attempt == self.max_attempts - 1:
                    raise
                await sleep(delays[attempt])
        raise RuntimeError("unreachable")
