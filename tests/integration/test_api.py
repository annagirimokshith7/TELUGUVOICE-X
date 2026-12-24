import math
import wave
from array import array
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.dependencies import create_services
from backend.app.main import create_app


def write_wav(path: Path) -> None:
    sample_rate = 16000
    samples = array("h", (round(6000 * math.sin(2 * math.pi * 220 * index / sample_rate)) for index in range(sample_rate * 4)))
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(samples.tobytes())


def client_for(tmp_path: Path) -> tuple[TestClient, object]:
    services = create_services(
        state_path=":memory:",
        checkpoint_path=tmp_path / "checkpoint.json",
        audit_path=tmp_path / "audit.jsonl",
    )
    return TestClient(create_app(services)), services


def test_task_and_overview_flow(tmp_path) -> None:
    client, _ = client_for(tmp_path)
    assert client.get("/api/health").json()["zero_billing"] is True
    response = client.post(
        "/api/tasks",
        json={"task_id": "task-1", "agent_role": "backend", "objective": "Implement API"},
    )
    assert response.status_code == 201
    assert client.get("/api/tasks").json()[0]["task_id"] == "task-1"
    assert client.get("/api/overview").json()["total_tasks"] == 1
    assert client.post("/api/tasks/task-1/cancel").json()["status"] == "cancelled"
    assert client.post("/api/tasks/task-1/retry").json()["status"] == "pending"


def test_settings_update_runtime_controls(tmp_path) -> None:
    client, services = client_for(tmp_path)
    response = client.put(
        "/api/settings",
        json={
            "max_concurrent_workers": 4,
            "max_retries": 5,
            "request_throttling_ms": 250,
            "require_approval": False,
        },
    )
    assert response.status_code == 200
    assert services.engine.scheduler.max_workers == 4
    assert services.engine.retry_policy.max_attempts == 5
    assert services.engine.require_approval is False
    assert services.providers.throttle_ms == 250
    assert client.get("/api/settings").json()["max_retries"] == 5


def test_approval_flow(tmp_path) -> None:
    client, services = client_for(tmp_path)
    client.post("/api/tasks", json={"task_id": "task-2", "agent_role": "security", "objective": "Review"})
    approval = services.engine.request_approval(
        task_id="task-2",
        question="Proceed?",
        reason="Security review",
        background="Public repository",
        choices=["approve", "reject"],
        recommendation="reject",
        default_safe_action="wait",
        resume_action="resume after review",
    )
    assert len(client.get("/api/approvals").json()) == 1
    response = client.post(f"/api/approvals/{approval.approval_id}/decision", json={"decision": "approved"})
    assert response.status_code == 200
    assert client.get("/api/tasks/task-2").json()["status"] == "pending"
    assert len(client.get("/api/approvals/history").json()) == 1


def test_unknown_agent_role_is_rejected(tmp_path) -> None:
    client, _ = client_for(tmp_path)
    response = client.post(
        "/api/tasks",
        json={"task_id": "task-3", "agent_role": "unknown", "objective": "Invalid"},
    )
    assert response.status_code == 422


def test_telugu_text_validation(tmp_path) -> None:
    client, _ = client_for(tmp_path)
    response = client.post("/api/tts/text/validate", json={"text": "నమస్కారం"})
    assert response.status_code == 200
    assert response.json()["normalized"] == "నమస్కారం"
    assert client.post("/api/tts/text/validate", json={"text": "hello"}).status_code == 422


def test_synthesis_requires_verified_adapter(tmp_path) -> None:
    client, _ = client_for(tmp_path)
    reference = tmp_path / "reference.wav"
    write_wav(reference)
    with reference.open("rb") as handle:
        response = client.post(
            "/api/tts/synthesize",
            files={"audio": ("reference.wav", handle, "audio/wav")},
            data={"adapter_name": "default", "text": "నమస్కారం", "consent": "true"},
        )
    assert response.status_code == 503


def test_fixed_voice_synthesis_does_not_require_audio(tmp_path) -> None:
    from tts.adapters.base import BaseTTSAdapter

    class FixedVoiceAdapter(BaseTTSAdapter):
        name = "fixed-voice-test"
        model = "fixed-voice-test"
        license_approved = True
        telugu_verified = True
        reference_based = False
        requires_reference_audio = False

        async def synthesize(self, text, reference_audio, settings):
            return b"fixed-voice-generated"

        def get_capabilities(self):
            return {"name": self.name, "output_format": "audio/wav"}

        async def health_check(self):
            return True

    client, services = client_for(tmp_path)
    services.tts.register(FixedVoiceAdapter())
    response = client.post(
        "/api/tts/synthesize",
        data={"adapter_name": "fixed-voice-test", "text": "నమస్కారం", "voice": "female", "speed": "1.0"},
    )
    assert response.status_code == 200
    assert response.content == b"fixed-voice-generated"


def test_github_outages_return_controlled_errors(tmp_path) -> None:
    client, services = client_for(tmp_path)

    class FailingGitHub:
        def recent_commits(self, repository):
            raise RuntimeError("GitHub unavailable")

        def workflow_runs(self, repository):
            raise RuntimeError("GitHub unavailable")

        def latest_release(self, repository):
            raise RuntimeError("GitHub unavailable")

    services.github = FailingGitHub()
    for path in ("/api/activity", "/api/versions", "/api/workflows", "/api/downloads"):
        response = client.get(path)
        assert response.status_code == 503
        assert response.json()["detail"] == "GitHub unavailable"


def test_downloads_returns_release_assets(tmp_path) -> None:
    class FakeGitHub:
        def latest_release(self, repository: str) -> dict[str, object]:
            return {
                "tag_name": "v0.1.0",
                "assets": [
                    {
                        "name": "teluguvoice-x.zip",
                        "browser_download_url": "https://example.invalid/teluguvoice-x.zip",
                        "size": 123,
                    }
                ],
            }

    client, services = client_for(tmp_path)
    services.github = FakeGitHub()
    response = client.get("/api/downloads")
    assert response.status_code == 200
    assert response.json()["tag_name"] == "v0.1.0"
    assert response.json()["assets"][0]["name"] == "teluguvoice-x.zip"
