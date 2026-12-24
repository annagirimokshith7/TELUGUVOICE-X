from __future__ import annotations

from uuid import uuid4

from .models import ApprovalRequest, utc_now


class ApprovalManager:
    def __init__(self) -> None:
        self._requests: dict[str, ApprovalRequest] = {}

    def request(
        self,
        task_id: str,
        question: str,
        reason: str,
        background: str,
        choices: list[str],
        recommendation: str,
        default_safe_action: str,
        resume_action: str,
        advantages: list[str] | None = None,
        disadvantages: list[str] | None = None,
        consequences: list[str] | None = None,
    ) -> ApprovalRequest:
        approval = ApprovalRequest(
            approval_id=uuid4().hex,
            task_id=task_id,
            question=question,
            reason=reason,
            background=background,
            choices=choices,
            recommendation=recommendation,
            advantages=advantages or [],
            disadvantages=disadvantages or [],
            consequences=consequences or [],
            default_safe_action=default_safe_action,
            resume_action=resume_action,
        )
        self._requests[approval.approval_id] = approval
        return approval

    def get(self, approval_id: str) -> ApprovalRequest:
        return self._requests[approval_id]

    def pending(self) -> list[ApprovalRequest]:
        return [request for request in self._requests.values() if request.status == "pending"]

    def all(self) -> list[ApprovalRequest]:
        return list(self._requests.values())

    def decide(self, approval_id: str, decision: str, note: str = "") -> ApprovalRequest:
        if decision not in {"approved", "rejected"}:
            raise ValueError("decision must be approved or rejected")
        approval = self.get(approval_id)
        if approval.status != "pending":
            raise ValueError("approval request is already decided")
        approval.status = decision
        approval.decision_note = note or None
        approval.decided_at = utc_now()
        return approval
