import pytest

from orchestrator.approval_manager import ApprovalManager
from orchestrator.retry_manager import RetryPolicy


def test_approval_decision_is_single_use() -> None:
    manager = ApprovalManager()
    approval = manager.request(
        task_id="task",
        question="Proceed?",
        reason="High risk",
        background="Context",
        choices=["approve", "reject"],
        recommendation="reject",
        default_safe_action="wait",
        resume_action="resume later",
    )
    assert len(manager.pending()) == 1
    manager.decide(approval.approval_id, "approved")
    assert manager.pending() == []
    with pytest.raises(ValueError, match="already decided"):
        manager.decide(approval.approval_id, "rejected")


async def test_retry_policy_retries_transient_failures() -> None:
    policy = RetryPolicy(max_attempts=3, base_delay_seconds=0)
    attempts = 0

    async def operation() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise RuntimeError("temporary")
        return "done"

    async def sleep(_: float) -> None:
        return None

    assert await policy.execute(operation, sleep) == "done"
    assert attempts == 3
