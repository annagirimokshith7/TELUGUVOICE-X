from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

from .approval_manager import ApprovalManager
from .audit_logger import AuditLogger
from .checkpoint_manager import CheckpointManager
from .models import ApprovalRequest, Checkpoint, Task, TaskResult, TaskStatus, utc_now
from .quota_manager import QuotaManager
from .retry_manager import RetryPolicy
from .scheduler import Scheduler
from .state_manager import StateManager
from .task_graph import TaskGraph


class OrchestratorEngine:
    def __init__(
        self,
        project_id: str,
        state_manager: StateManager,
        checkpoint_manager: CheckpointManager,
        audit_logger: AuditLogger,
        approval_manager: ApprovalManager,
        scheduler: Scheduler,
        quota_manager: QuotaManager,
        workflow_id: str = "default",
        phase: str = "foundation",
    ) -> None:
        self.project_id = project_id
        self.workflow_id = workflow_id
        self.phase = phase
        self.state = state_manager
        self.checkpoints = checkpoint_manager
        self.audit = audit_logger
        self.approvals = approval_manager
        self.scheduler = scheduler
        self.quota = quota_manager
        self.retry_policy = RetryPolicy(max_attempts=3)
        self.require_approval = True
        self.task_timeout_seconds = 300.0
        self.max_queued_tasks = 100
        self.graph = TaskGraph()
        for task in self.state.list_tasks():
            self.graph.add(task)

    def add_task(self, task: Task) -> Task:
        active = sum(
            item.status in {TaskStatus.PENDING, TaskStatus.QUEUED, TaskStatus.RUNNING, TaskStatus.AWAITING_APPROVAL}
            for item in self.state.list_tasks()
        )
        if active >= self.max_queued_tasks:
            raise ValueError("task queue is full")
        self.graph.add(task)
        self.state.save_task(task)
        self.audit.log("task.created", {"task_id": task.task_id, "agent_role": task.agent_role})
        return task

    def get_task(self, task_id: str) -> Task:
        try:
            return self.graph.get(task_id)
        except KeyError:
            return self.state.get_task(task_id)

    def list_tasks(self) -> list[Task]:
        return self.state.list_tasks()

    async def run_ready(
        self,
        handler: Callable[[Task], Awaitable[TaskResult]],
        commit_sha: str = "",
        last_successful_test_run: dict[str, Any] | None = None,
    ) -> list[TaskResult]:
        ready = self.graph.ready()

        async def execute(task: Task) -> TaskResult:
            async def operation() -> TaskResult:
                return await asyncio.wait_for(handler(task), timeout=self.task_timeout_seconds)

            result = await self.retry_policy.execute(operation)
            if not isinstance(result, TaskResult):
                raise TypeError("task handler must return TaskResult")
            return result

        results = await self.scheduler.run(ready, execute)
        for task, result in zip(ready, results, strict=True):
            task.attempts += 1
            task.status = result.status
            task.result = result.model_dump(mode="json")
            task.updated_at = utc_now()
            self.state.save_task(task)
            self.audit.log(
                "task.finished",
                {"task_id": task.task_id, "status": result.status.value, "attempts": task.attempts},
            )
        self.create_checkpoint(commit_sha, last_successful_test_run)
        return results

    def create_checkpoint(
        self,
        commit_sha: str = "",
        last_successful_test_run: dict[str, Any] | None = None,
        provider_status: dict[str, Any] | None = None,
    ) -> Checkpoint:
        tasks = self.state.list_tasks()
        checkpoint = Checkpoint(
            project_id=self.project_id,
            workflow_id=self.workflow_id,
            phase=self.phase,
            completed_task_ids=[task.task_id for task in tasks if task.status == TaskStatus.COMPLETED],
            pending_task_ids=[task.task_id for task in tasks if task.status == TaskStatus.PENDING],
            failed_task_ids=[task.task_id for task in tasks if task.status in {TaskStatus.FAILED, TaskStatus.BLOCKED}],
            agent_assignments={task.task_id: task.agent_role for task in tasks},
            commit_sha=commit_sha,
            last_successful_test_run=last_successful_test_run,
            provider_status=provider_status or self.quota.snapshots(),
        )
        self.checkpoints.save(checkpoint)
        return checkpoint

    def load_checkpoint(self, path: str | Path | None = None) -> Checkpoint | None:
        if path is not None:
            return CheckpointManager(path).load()
        return self.checkpoints.load()

    def request_approval(self, task_id: str, **details: Any) -> ApprovalRequest:
        task = self.get_task(task_id)
        approval = self.approvals.request(task_id=task_id, **details)
        task.status = TaskStatus.AWAITING_APPROVAL
        task.updated_at = utc_now()
        self.state.save_task(task)
        self.audit.log("approval.requested", {"approval_id": approval.approval_id, "task_id": task_id})
        return approval

    def decide_approval(self, approval_id: str, decision: str, note: str = "") -> ApprovalRequest:
        approval = self.approvals.decide(approval_id, decision, note)
        task = self.get_task(approval.task_id)
        task.status = TaskStatus.PENDING if decision == "approved" else TaskStatus.BLOCKED
        task.updated_at = utc_now()
        self.state.save_task(task)
        self.audit.log("approval.decided", {"approval_id": approval_id, "decision": decision})
        return approval

    def retry_task(self, task_id: str) -> Task:
        task = self.get_task(task_id)
        task.status = TaskStatus.PENDING
        task.result = None
        task.updated_at = utc_now()
        self.state.save_task(task)
        return task

    def cancel_task(self, task_id: str) -> Task:
        task = self.get_task(task_id)
        task.status = TaskStatus.CANCELLED
        task.updated_at = utc_now()
        self.state.save_task(task)
        return task
