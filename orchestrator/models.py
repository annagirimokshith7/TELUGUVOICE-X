from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TaskStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    FAILED = "failed"
    CANCELLED = "cancelled"
    AWAITING_APPROVAL = "awaiting_approval"


class Task(BaseModel):
    task_id: str
    agent_role: str
    objective: str
    dependencies: list[str] = Field(default_factory=list)
    allowed_paths: list[str] = Field(default_factory=list)
    deliverables: list[str] = Field(default_factory=list)
    acceptance_criteria: list[str] = Field(default_factory=list)
    test_requirements: list[str] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    lease_owner: str | None = None
    lease_expires_at: datetime | None = None
    attempts: int = 0
    result: dict[str, Any] | None = None

    @field_validator("task_id", "agent_role", "objective")
    @classmethod
    def not_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("value must not be empty")
        return value


class TaskResult(BaseModel):
    task_id: str
    status: TaskStatus
    files_created: list[str] = Field(default_factory=list)
    files_modified: list[str] = Field(default_factory=list)
    tests_executed: list[str] = Field(default_factory=list)
    tests_passed: list[str] = Field(default_factory=list)
    tests_failed: list[str] = Field(default_factory=list)
    known_limitations: list[str] = Field(default_factory=list)
    next_dependencies: list[str] = Field(default_factory=list)


class ApprovalRequest(BaseModel):
    approval_id: str
    task_id: str
    question: str
    reason: str
    background: str
    choices: list[str]
    recommendation: str
    advantages: list[str] = Field(default_factory=list)
    disadvantages: list[str] = Field(default_factory=list)
    consequences: list[str] = Field(default_factory=list)
    default_safe_action: str
    resume_action: str
    status: str = "pending"
    decision_note: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    decided_at: datetime | None = None


class Checkpoint(BaseModel):
    project_id: str
    workflow_id: str
    phase: str
    completed_task_ids: list[str] = Field(default_factory=list)
    pending_task_ids: list[str] = Field(default_factory=list)
    failed_task_ids: list[str] = Field(default_factory=list)
    agent_assignments: dict[str, str] = Field(default_factory=dict)
    commit_sha: str = ""
    last_successful_test_run: dict[str, Any] | None = None
    provider_status: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=utc_now)
    resume_instructions: str = "Inspect pending tasks and resume only incomplete work."
