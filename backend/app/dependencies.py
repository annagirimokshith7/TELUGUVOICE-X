from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from orchestrator.approval_manager import ApprovalManager
from orchestrator.audit_logger import AuditLogger
from orchestrator.checkpoint_manager import CheckpointManager
from orchestrator.engine import OrchestratorEngine
from orchestrator.github_manager import GitHubManager
from orchestrator.provider_router import ProviderRouter
from orchestrator.quota_manager import QuotaManager
from orchestrator.retry_manager import RetryPolicy
from orchestrator.scheduler import Scheduler
from orchestrator.state_manager import StateManager
from providers.eligibility import ZeroBillingPolicy
from providers.provider_registry import ProviderRegistry
from tts.adapters.indic_tiny import IndicTinyTTSAdapter
from tts.adapters.registry import TTSRegistry


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class AppServices:
    engine: OrchestratorEngine
    providers: ProviderRouter
    tts: TTSRegistry
    github: GitHubManager
    repository: str
    agents: list[dict[str, Any]]


def create_services(
    state_path: str | Path = ":memory:",
    checkpoint_path: str | Path | None = None,
    audit_path: str | Path | None = None,
    repository: str | None = None,
) -> AppServices:
    project = yaml.safe_load((PROJECT_ROOT / "config" / "project.yaml").read_text(encoding="utf-8"))
    limits = yaml.safe_load((PROJECT_ROOT / "config" / "task_limits.yaml").read_text(encoding="utf-8"))
    checkpoint = Path(checkpoint_path) if checkpoint_path else PROJECT_ROOT / "var" / "checkpoint.json"
    audit = Path(audit_path) if audit_path else PROJECT_ROOT / "var" / "audit.jsonl"
    state = StateManager(state_path)
    provider_registry = ProviderRegistry.from_file(PROJECT_ROOT / "config" / "providers.yaml")
    policy = ZeroBillingPolicy.from_file(PROJECT_ROOT / "config" / "free_only.yaml")
    quota = QuotaManager()
    for provider in provider_registry.all():
        quota.register(provider.name)
    providers = ProviderRouter(provider_registry, quota, policy)
    engine = OrchestratorEngine(
        project_id=project["project_id"],
        state_manager=state,
        checkpoint_manager=CheckpointManager(checkpoint),
        audit_logger=AuditLogger(audit),
        approval_manager=ApprovalManager(),
        scheduler=Scheduler(max_workers=limits["MAX_CONCURRENT_WORKERS"]),
        quota_manager=quota,
        workflow_id=project["workflow_id"],
        phase=project["phase"],
    )
    engine.retry_policy = RetryPolicy(
        max_attempts=limits["MAX_RETRIES"],
        base_delay_seconds=limits["RETRY_BASE_SECONDS"],
        max_delay_seconds=limits["RETRY_MAX_SECONDS"],
    )
    engine.task_timeout_seconds = limits["TASK_TIMEOUT_SECONDS"]
    engine.max_queued_tasks = limits["MAX_QUEUED_TASKS"]
    saved_settings = state.get_setting("settings")
    if saved_settings:
        engine.scheduler.max_workers = saved_settings["max_concurrent_workers"]
        engine.retry_policy = RetryPolicy(max_attempts=saved_settings["max_retries"])
        engine.require_approval = saved_settings["require_approval"]
        providers.throttle_ms = saved_settings["request_throttling_ms"]
    agents = yaml.safe_load((PROJECT_ROOT / "config" / "agents.yaml").read_text(encoding="utf-8"))["agents"]
    tts = TTSRegistry()
    tts.register(IndicTinyTTSAdapter())
    return AppServices(
        engine=engine,
        providers=providers,
        tts=tts,
        github=GitHubManager(),
        repository=repository or project["repository"],
        agents=agents,
    )
