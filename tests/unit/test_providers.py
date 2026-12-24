import httpx
import pytest

from orchestrator.provider_router import ProviderRouter
from orchestrator.quota_manager import QuotaManager
from providers.base import ProviderError
from providers.eligibility import ZeroBillingPolicy, enforce_zero_billing
from providers.openrouter import OpenRouterAdapter
from providers.provider_registry import ProviderRegistry


def test_zero_billing_policy_blocks_paid_fallback() -> None:
    policy = ZeroBillingPolicy(allow_paid_fallback=True)
    with pytest.raises(PermissionError, match="ALLOW_PAID_FALLBACK"):
        enforce_zero_billing(policy)


def test_repository_providers_start_disabled() -> None:
    registry = ProviderRegistry.from_file("config/providers.yaml")
    assert registry.enabled() == []


async def test_router_uses_verified_free_adapter(monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer test-key"
        return httpx.Response(200, json={"usage": {"prompt_tokens": 2, "completion_tokens": 1, "total_tokens": 3}})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    adapter = OpenRouterAdapter(enabled=True, free_eligible=True, model="free-model", client=client)
    registry = ProviderRegistry()
    registry.register(adapter)
    quota = QuotaManager()
    router = ProviderRouter(registry, quota, ZeroBillingPolicy())
    router.throttle_ms = 0
    response = await router.generate("openrouter", "hello")
    assert response["usage"]["total_tokens"] == 3
    assert quota.snapshot("openrouter")["used"] == 3
    await client.aclose()


async def test_router_disables_billing_restricted_provider(monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    client = httpx.AsyncClient(transport=httpx.MockTransport(lambda request: httpx.Response(402)))
    adapter = OpenRouterAdapter(enabled=True, free_eligible=True, model="free-model", client=client)
    registry = ProviderRegistry()
    registry.register(adapter)
    router = ProviderRouter(registry, QuotaManager(), ZeroBillingPolicy())
    router.throttle_ms = 0
    with pytest.raises(ProviderError):
        await router.generate("openrouter", "hello")
    assert adapter.enabled is False
    await client.aclose()
