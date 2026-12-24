from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ProviderError(Exception):
    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        retry_after: int | None = None,
        provider: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.retry_after = retry_after
        self.provider = provider


class ProviderAdapter(ABC):
    name: str
    enabled: bool
    free_eligible: bool
    model: str

    @abstractmethod
    async def check_availability(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def check_free_eligibility(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def get_rate_limits(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def generate(self, prompt: str) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def classify_error(self, error: Exception) -> str:
        raise NotImplementedError

    @abstractmethod
    def estimate_usage(self, response: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def report_usage(self, response: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError
