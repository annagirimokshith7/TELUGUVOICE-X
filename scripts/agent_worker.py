from __future__ import annotations

import argparse
import asyncio
import json

from orchestrator.provider_router import ProviderRouter
from orchestrator.quota_manager import QuotaManager
from orchestrator.models import TaskResult, TaskStatus
from providers.eligibility import ZeroBillingPolicy
from providers.provider_registry import ProviderRegistry


async def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--agent-role", required=True)
    parser.add_argument("--objective", required=True)
    arguments = parser.parse_args()
    registry = ProviderRegistry.from_file("config/providers.yaml")
    policy = ZeroBillingPolicy.from_file("config/free_only.yaml")
    quota = QuotaManager()
    for provider in registry.all():
        quota.register(provider.name)
    router = ProviderRouter(registry, quota, policy)
    provider = router.select()
    if provider is None:
        result = TaskResult(
            task_id=arguments.task_id,
            status=TaskStatus.BLOCKED,
            known_limitations=["No verified free provider is enabled"],
        )
        print(json.dumps({"agent_role": arguments.agent_role, "result": result.model_dump(mode="json")}))
        return 2
    response = await router.generate(provider.name, arguments.objective)
    result = TaskResult(
        task_id=arguments.task_id,
        status=TaskStatus.AWAITING_APPROVAL,
        known_limitations=["Model output requires independent review and task-specific tests"],
        next_dependencies=["human-approval"],
    )
    print(json.dumps({"agent_role": arguments.agent_role, "provider": provider.name, "usage": provider.report_usage(response), "result": result.model_dump(mode="json")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
