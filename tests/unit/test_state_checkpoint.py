from orchestrator.audit_logger import AuditLogger
from orchestrator.checkpoint_manager import CheckpointManager
from orchestrator.models import Checkpoint, Task
from orchestrator.state_manager import StateManager


def test_state_manager_round_trip() -> None:
    state = StateManager()
    task = Task(task_id="one", agent_role="backend", objective="test")
    state.save_task(task)
    assert state.get_task("one").task_id == "one"
    assert len(state.list_tasks()) == 1
    state.set_setting("settings", {"require_approval": True})
    assert state.get_setting("settings")["require_approval"] is True
    state.set_setting("label", "plain-text")
    assert state.get_setting("label") == "plain-text"
    state.close()


def test_checkpoint_round_trip(tmp_path) -> None:
    manager = CheckpointManager(tmp_path / "checkpoint.json")
    checkpoint = Checkpoint(project_id="project", workflow_id="workflow", phase="test")
    manager.save(checkpoint)
    assert manager.load().project_id == "project"


def test_audit_logger_redacts_sensitive_values(tmp_path) -> None:
    logger = AuditLogger(tmp_path / "audit.jsonl")
    logger.log("test", {"api_key": "value", "nested": {"token": "value", "safe": "visible"}})
    event = logger.events()[0]
    assert event["data"]["api_key"] == "[redacted]"
    assert event["data"]["nested"]["token"] == "[redacted]"
    assert event["data"]["nested"]["safe"] == "visible"
