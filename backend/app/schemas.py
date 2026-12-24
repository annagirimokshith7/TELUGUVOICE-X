from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    task_id: str
    agent_role: str
    objective: str
    dependencies: list[str] = Field(default_factory=list)
    allowed_paths: list[str] = Field(default_factory=list)
    deliverables: list[str] = Field(default_factory=list)
    acceptance_criteria: list[str] = Field(default_factory=list)
    test_requirements: list[str] = Field(default_factory=list)


class ApprovalDecision(BaseModel):
    decision: Literal["approved", "rejected"]
    note: str = ""


class SettingsUpdate(BaseModel):
    max_concurrent_workers: int = Field(ge=1, le=8)
    max_retries: int = Field(ge=1, le=10)
    request_throttling_ms: int = Field(ge=0, le=60000)
    require_approval: bool


class TextValidationRequest(BaseModel):
    text: str
