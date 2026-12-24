from __future__ import annotations

import json
import os
import subprocess
from typing import Any

import httpx


class GitHubManager:
    def __init__(self, executable: str = "gh", timeout: float = 15.0) -> None:
        self.executable = executable
        self.timeout = timeout

    def _run(self, arguments: list[str]) -> str:
        try:
            result = subprocess.run(
                [self.executable, *arguments],
                check=False,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError as error:
            raise RuntimeError(f"GitHub CLI not found: {self.executable}") from error
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "GitHub CLI failed")
        return result.stdout

    def _get_http(self, path: str, allow_not_found: bool = False) -> Any:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "teluguvoice-x",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            response = httpx.get(
                f"https://api.github.com/{path}",
                headers=headers,
                timeout=self.timeout,
                follow_redirects=True,
            )
        except httpx.HTTPError as error:
            raise RuntimeError(f"GitHub API request failed: {error}") from error
        if response.status_code == 404 and allow_not_found:
            return None
        if response.status_code >= 400:
            raise RuntimeError(f"GitHub API returned HTTP {response.status_code}")
        try:
            return response.json()
        except ValueError as error:
            raise RuntimeError("GitHub API returned invalid JSON") from error

    def _get(self, path: str, allow_not_found: bool = False) -> Any:
        try:
            output = self._run(["api", path])
            return json.loads(output)
        except (RuntimeError, ValueError) as cli_error:
            try:
                return self._get_http(path, allow_not_found)
            except RuntimeError as http_error:
                if allow_not_found and "404" in str(cli_error):
                    return None
                raise RuntimeError(f"GitHub API unavailable: {http_error}") from http_error

    def dispatch_workflow(self, repository: str, workflow: str, ref: str, inputs: dict[str, str]) -> None:
        arguments = ["workflow", "run", workflow, "--repo", repository, "--ref", ref]
        for key, value in inputs.items():
            arguments.extend(["-f", f"{key}={value}"])
        self._run(arguments)

    def recent_commits(self, repository: str, limit: int = 10) -> list[dict[str, Any]]:
        return self._get(f"repos/{repository}/commits?per_page={limit}")

    def workflow_runs(self, repository: str, limit: int = 10) -> list[dict[str, Any]]:
        payload = self._get(f"repos/{repository}/actions/runs?per_page={limit}")
        return payload.get("workflow_runs", []) if isinstance(payload, dict) else []

    def latest_release(self, repository: str) -> dict[str, Any] | None:
        return self._get(f"repos/{repository}/releases/latest", allow_not_found=True)
