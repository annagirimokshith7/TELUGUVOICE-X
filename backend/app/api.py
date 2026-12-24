from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, Form, Request, UploadFile
from fastapi.responses import StreamingResponse

from orchestrator.models import Task, TaskStatus
from orchestrator.retry_manager import RetryPolicy
from tts.adapters.registry import UnavailableTTSError
from tts.preprocessing import normalize_telugu_text
from tts.service import TTSService

from .schemas import ApprovalDecision, SettingsUpdate, TaskCreate, TextValidationRequest


router = APIRouter(prefix="/api")


def services(request: Request) -> Any:
    return request.app.state.services


@router.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "zero_billing": True}


@router.get("/overview")
def overview(request: Request) -> dict[str, Any]:
    app = services(request)
    tasks = app.engine.list_tasks()
    counts = {status.value: 0 for status in TaskStatus}
    for task in tasks:
        counts[task.status.value] += 1
    total = len(tasks)
    completed = counts[TaskStatus.COMPLETED.value]
    checkpoint = app.engine.load_checkpoint()
    return {
        "tasks": counts,
        "total_tasks": total,
        "completion_percentage": round(completed / total * 100, 1) if total else 0.0,
        "active_agents": len({task.agent_role for task in tasks if task.status == TaskStatus.RUNNING}),
        "pending_approvals": len(app.engine.approvals.pending()),
        "providers": app.providers.status(),
        "last_commit_sha": checkpoint.commit_sha if checkpoint else "",
    }


@router.get("/tasks")
def list_tasks(request: Request) -> list[Task]:
    return services(request).engine.list_tasks()


@router.post("/tasks", status_code=201)
def create_task(payload: TaskCreate, request: Request) -> Task:
    app = services(request)
    role = next((agent for agent in app.agents if agent["role"] == payload.agent_role), None)
    if role is None:
        raise ValueError(f"unknown agent role: {payload.agent_role}")
    values = payload.model_dump()
    values["allowed_paths"] = payload.allowed_paths or role["allowed_paths"]
    if not set(values["allowed_paths"]).issubset(set(role["allowed_paths"])):
        raise ValueError("allowed paths exceed the assigned agent role")
    return app.engine.add_task(Task(**values))


@router.get("/tasks/{task_id}")
def get_task(task_id: str, request: Request) -> Task:
    return services(request).engine.get_task(task_id)


@router.post("/tasks/{task_id}/retry")
def retry_task(task_id: str, request: Request) -> Task:
    return services(request).engine.retry_task(task_id)


@router.post("/tasks/{task_id}/cancel")
def cancel_task(task_id: str, request: Request) -> Task:
    return services(request).engine.cancel_task(task_id)


@router.get("/agents")
def list_agents(request: Request) -> list[dict[str, Any]]:
    app = services(request)
    tasks = app.engine.list_tasks()
    return [
        {
            **agent,
            "active_tasks": [task.task_id for task in tasks if task.agent_role == agent["role"] and task.status == TaskStatus.RUNNING],
            "completed_tasks": len([task for task in tasks if task.agent_role == agent["role"] and task.status == TaskStatus.COMPLETED]),
        }
        for agent in app.agents
    ]


@router.get("/providers")
def list_providers(request: Request) -> dict[str, Any]:
    return {"zero_billing": True, "providers": services(request).providers.status()}


@router.get("/approvals")
def list_approvals(request: Request) -> list[Any]:
    return services(request).engine.approvals.pending()


@router.get("/approvals/history")
def approval_history(request: Request) -> list[Any]:
    return services(request).engine.approvals.all()


@router.post("/approvals/{approval_id}/decision")
def decide_approval(approval_id: str, payload: ApprovalDecision, request: Request) -> Any:
    return services(request).engine.decide_approval(approval_id, payload.decision, payload.note)


@router.get("/architecture")
def architecture(request: Request) -> dict[str, Any]:
    app = services(request)
    return {"repository": app.repository, "agents": app.agents, "project_book": "docs/PROJECT_BOOK.md"}


@router.get("/security")
def security(request: Request) -> dict[str, Any]:
    return {
        "zero_billing": True,
        "public_repository": True,
        "private_audio_storage": False,
        "secret_values_allowed": False,
    }


@router.get("/settings")
def get_settings(request: Request) -> dict[str, Any]:
    state = services(request).engine.state
    return state.get_setting(
        "settings",
        {
            "max_concurrent_workers": 2,
            "max_retries": 3,
            "request_throttling_ms": 1000,
            "require_approval": True,
        },
    )


@router.put("/settings")
def update_settings(payload: SettingsUpdate, request: Request) -> dict[str, Any]:
    app = services(request)
    values = payload.model_dump()
    app.engine.scheduler.max_workers = values["max_concurrent_workers"]
    app.engine.retry_policy = RetryPolicy(max_attempts=values["max_retries"])
    app.engine.require_approval = values["require_approval"]
    app.providers.throttle_ms = values["request_throttling_ms"]
    app.engine.state.set_setting("settings", values)
    return values


@router.get("/tests")
def test_center(request: Request) -> dict[str, Any]:
    return services(request).engine.state.get_setting("last_test_run", {"status": "not_recorded"})


@router.get("/deployment")
def deployment_center(request: Request) -> dict[str, Any]:
    return services(request).engine.state.get_setting("deployment", {"status": "not_deployed"})


@router.get("/reports")
def reports(request: Request) -> list[dict[str, Any]]:
    return services(request).engine.audit.events()


@router.get("/activity")
def code_activity(request: Request) -> list[dict[str, Any]]:
    app = services(request)
    return app.github.recent_commits(app.repository)


@router.get("/versions")
def version_history(request: Request) -> list[dict[str, Any]]:
    app = services(request)
    return app.github.recent_commits(app.repository)


@router.get("/workflows")
def workflow_history(request: Request) -> list[dict[str, Any]]:
    app = services(request)
    return app.github.workflow_runs(app.repository)


@router.get("/downloads")
def downloads(request: Request) -> dict[str, Any]:
    app = services(request)
    release = app.github.latest_release(app.repository) or {}
    return {
        "tag_name": release.get("tag_name"),
        "assets": [
            {
                "name": asset.get("name"),
                "url": asset.get("browser_download_url"),
                "size": asset.get("size"),
            }
            for asset in release.get("assets", [])
        ],
    }


@router.post("/tts/text/validate")
def validate_text(payload: TextValidationRequest) -> dict[str, Any]:
    return {"valid": True, "normalized": normalize_telugu_text(payload.text)}


@router.get("/tts/adapters")
def list_tts_adapters(request: Request) -> list[dict[str, Any]]:
    return [adapter.get_capabilities() for adapter in services(request).tts.all()]


@router.post("/tts/synthesize")
async def synthesize(
    request: Request,
    audio: UploadFile | None = File(None),
    adapter_name: str = Form(...),
    text: str = Form(...),
    consent: bool = Form(False),
    voice: str = Form("female"),
    speed: float = Form(1.0),
) -> StreamingResponse:
    app = services(request)
    with tempfile.TemporaryDirectory() as directory:
        reference = None
        if audio is not None:
            suffix = Path(audio.filename or "reference.wav").suffix or ".wav"
            reference = Path(directory) / f"reference{suffix}"
            reference.write_bytes(await audio.read())
        service = TTSService(app.tts)
        try:
            generated = await service.synthesize(
                adapter_name,
                text,
                reference,
                consent,
                {"voice": voice, "speed": speed},
            )
        except UnavailableTTSError:
            raise
        capabilities = app.tts.get(adapter_name).get_capabilities()
    media_type = capabilities.get("output_format", "audio/wav")
    return StreamingResponse(iter([generated]), media_type=media_type, headers={"Content-Disposition": "attachment; filename=generated.wav"})
