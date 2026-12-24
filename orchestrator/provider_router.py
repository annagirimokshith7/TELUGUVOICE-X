from __future__ import annotations

import asyncio
from typing import Any

from providers.base import ProviderError
from providers.eligibility import ZeroBillingPolicy, enforce_zero_billing
from providers.provider_registry import ProviderRegistry

from .quota_manager import QuotaManager


class ProviderRouter:
    def __init__(self, registry: ProviderRegistry, quota_manager: QuotaManager, policy: ZeroBillingPolicy) -> None:
        enforce_zero_billing(policy)
        self.registry = registry
        self.quota = quota_manager
        self.policy = policy
        self.throttle_ms = 1000

    def select(self) -> object | None:
        for provider in self.registry.enabled():
            if self.quota.can_acquire(provider.name):
                return provider
        return None

    def status(self) -> list[dict[str, Any]]:
        return [
            {
                "name": provider.name,
                "enabled": provider.enabled,
                "free_eligible": provider.free_eligible,
                "model": provider.model,
                "quota": self.quota.snapshot(provider.name),
            }
            for provider in self.registry.all()
        ]

    async def generate(self, provider_name: str, prompt: str) -> dict[str, Any]:
        provider = self.registry.get(provider_name)
        if not provider.enabled or not provider.free_eligible:
            raise ProviderError(f"provider {provider_name} is disabled or not verified free", provider=provider_name)
        if not self.quota.can_acquire(provider_name):
            raise ProviderError(f"provider {provider_name} has no available capacity", provider=provider_name)
        try:
            if self.throttle_ms:
                await asyncio.sleep(self.throttle_ms / 1000)
            response = await provider.generate(prompt)
            usage = provider.estimate_usage(response)
            total = usage.get("total_tokens")
            amount = total if isinstance(total, int) and total > 0 else 1
            self.quota.record_usage(provider_name, amount)
            return response
        except ProviderError as error:
            retry_after = error.retry_after
            self.quota.record_error(provider_name, error.message, retry_after)
            if error.status_code == 402:
                provider.enabled = False
            raise
