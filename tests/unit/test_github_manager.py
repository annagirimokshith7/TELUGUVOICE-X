import httpx
import pytest

from orchestrator.github_manager import GitHubManager


def response(status_code: int, payload) -> httpx.Response:
    return httpx.Response(
        status_code,
        json=payload,
        request=httpx.Request("GET", "https://api.github.com/test"),
    )


def test_recent_commits_falls_back_to_http_when_cli_is_missing(monkeypatch) -> None:
    manager = GitHubManager()
    monkeypatch.setattr(manager, "_run", lambda arguments: (_ for _ in ()).throw(RuntimeError("missing")))
    monkeypatch.setattr(httpx, "get", lambda *args, **kwargs: response(200, [{"sha": "abc"}]))
    assert manager.recent_commits("owner/repo") == [{"sha": "abc"}]


def test_latest_release_returns_none_for_http_404(monkeypatch) -> None:
    manager = GitHubManager()
    monkeypatch.setattr(manager, "_run", lambda arguments: (_ for _ in ()).throw(RuntimeError("missing")))
    monkeypatch.setattr(httpx, "get", lambda *args, **kwargs: response(404, {"message": "Not Found"}))
    assert manager.latest_release("owner/repo") is None


def test_dispatch_without_cli_raises_controlled_error(monkeypatch) -> None:
    def missing_executable(*args, **kwargs):
        raise FileNotFoundError("gh")

    monkeypatch.setattr("orchestrator.github_manager.subprocess.run", missing_executable)
    manager = GitHubManager()
    with pytest.raises(RuntimeError, match="GitHub CLI not found"):
        manager.dispatch_workflow("owner/repo", "quality-checks.yml", "main", {})
