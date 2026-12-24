from __future__ import annotations

import asyncio
import json
import tempfile
from pathlib import Path

from orchestrator.approval_manager import ApprovalManager
from orchestrator.audit_logger import AuditLogger
from orchestrator.checkpoint_manager import CheckpointManager
from orchestrator.engine import OrchestratorEngine
from orchestrator.models import Task, TaskResult, TaskStatus
from orchestrator.quota_manager import QuotaManager
from orchestrator.scheduler import Scheduler
from orchestrator.state_manager import StateManager


async def main() -> None:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        engine = OrchestratorEngine(
            project_id="teluguvoice-x-smoke",
            state_manager=StateManager(),
            checkpoint_manager=CheckpointManager(root / "checkpoint.json"),
            audit_logger=AuditLogger(root / "audit.jsonl"),
            approval_manager=ApprovalManager(),
            scheduler=Scheduler(max_workers=2),
            quota_manager=QuotaManager(),
        )
        task = Task(task_id="smoke", agent_role="qa", objective="Verify orchestrator execution")
        engine.add_task(task)

        async def handler(item: Task) -> TaskResult:
            return TaskResult(
                task_id=item.task_id,
                status=TaskStatus.COMPLETED,
                tests_executed=["orchestrator smoke"],
                tests_passed=["orchestrator smoke"],
            )

        await engine.run_ready(handler, last_successful_test_run={"status": "passed"})
        checkpoint = engine.load_checkpoint()
        output = Path("reports/orchestrator-checkpoint.json")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(checkpoint.model_dump_json(indent=2), encoding="utf-8")
        print(json.dumps({"status": task.status.value, "checkpoint": str(output)}))


if __name__ == "__main__":
    asyncio.run(main())
