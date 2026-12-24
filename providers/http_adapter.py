from __future__ import annotations

import os
from typing import Any

import httpx

from .base import ProviderAdapter, ProviderError


class HttpProviderAdapter(ProviderAdapter):
    def __init__(
        self,
        name: str,
        api_key_env: str,
        base_url: str,
        model: str = "",
        enabled: bool = False,
        free_eligible: bool = False,
        timeout_seconds: float = 30.0,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.name = name
        self.api_key_env = api_key_env
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.enabled = enabled
        self.free_eligible = free_eligible
        self.timeout_seconds = timeout_seconds
        self.client = client

    def _key(self) -> str:
        key = os.environ.get(self.api_key_env, "")
        if not key:
            raise ProviderError(f"credential {self.api_key_env} is not configured", provider=self.name)
        return key

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._key()}", "Content-Type": "application/json"}

    async def check_availability(self) -> bool:
        if not self.enabled or not self.check_free_eligibility():
            return False
        try:
            key = self._key()
        except ProviderError:
            return False
        client = self.client or httpx.AsyncClient(timeout=self.timeout_seconds)
        try:
            response = await client.get(f"{self.base_url}/models", headers={"Authorization": f"Bearer {key}"})
            return response.status_code == 200
        except httpx.HTTPError:
            return False
        finally:
            if self.client is None:
                await client.aclose()

    def check_free_eligibility(self) -> bool:
        return self.enabled and self.free_eligible and bool(self.model.strip())

    def get_rate_limits(self) -> dict[str, Any]:
        return {"limit": "UNKNOWN", "remaining": "UNKNOWN", "source": "provider API"}

    async def generate(self, prompt: str) -> dict[str, Any]:
        if not self.check_free_eligibility():
            raise ProviderError(f"provider {self.name} is not verified free", provider=self.name)
        if not prompt.strip():
            raise ValueError("prompt must not be empty")
        client = self.client or httpx.AsyncClient(timeout=self.timeout_seconds)
        try:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json={"model": self.model, "messages": [{"role": "user", "content": prompt}]},
            )
            if response.status_code >= 400:
                retry_after = None
                value = response.headers.get("Retry-After")
                if value and value.isdigit():
                    retry_after = int(value)
                raise ProviderError(
                    f"provider returned HTTP {response.status_code}",
                    status_code=response.status_code,
                    retry_after=retry_after,
                    provider=self.name,
                )
            return response.json()
        except httpx.TimeoutException as error:
            raise ProviderError("provider request timed out", provider=self.name) from error
        except httpx.HTTPError as error:
            raise ProviderError("provider request failed", provider=self.name) from error
        finally:
            if self.client is None:
                await client.aclose()

    def classify_error(self, error: Exception) -> str:
        if isinstance(error, ProviderError):
            if error.status_code in {401, 402, 403, 429} or error.status_code is not None and error.status_code >= 500:
                return str(error.status_code)
            if error.status_code is None and "timed out" in error.message:
                return "timeout"
            return "unknown"
        if isinstance(error, httpx.TimeoutException):
            return "timeout"
        return "unknown"

    def estimate_usage(self, response: dict[str, Any]) -> dict[str, Any]:
        usage = response.get("usage")
        if not isinstance(usage, dict):
            return {"prompt_tokens": "UNKNOWN", "completion_tokens": "UNKNOWN", "total_tokens": "UNKNOWN"}
        return {
            "prompt_tokens": usage.get("prompt_tokens", "UNKNOWN"),
            "completion_tokens": usage.get("completion_tokens", "UNKNOWN"),
            "total_tokens": usage.get("total_tokens", "UNKNOWN"),
        }

    def report_usage(self, response: dict[str, Any]) -> dict[str, Any]:
        return {"provider": self.name, "model": self.model, "usage": self.estimate_usage(response)}
