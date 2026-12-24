from __future__ import annotations

import json
import subprocess
from typing import Any


class GitHubManager:
    def __init__(self, executable: str = "gh") -> None:
        self.executable = executable

    def _run(self, arguments: list[str]) -> str:
        result = subprocess.run(
            [self.executable, *arguments],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "GitHub CLI failed")
        return result.stdout

    def dispatch_workflow(self, repository: str, workflow: str, ref: str, inputs: dict[str, str]) -> None:
        arguments = ["workflow", "run", workflow, "--repo", repository, "--ref", ref]
        for key, value in inputs.items():
            arguments.extend(["-f", f"{key}={value}"])
        self._run(arguments)

    def recent_commits(self, repository: str, limit: int = 10) -> list[dict[str, Any]]:
        output = self._run(["api", f"repos/{repository}/commits?per_page={limit}"])
        return json.loads(output)

    def workflow_runs(self, repository: str, limit: int = 10) -> list[dict[str, Any]]:
        output = self._run(["api", f"repos/{repository}/actions/runs?per_page={limit}"])
        return json.loads(output).get("workflow_runs", [])

    def latest_release(self, repository: str) -> dict[str, Any] | None:
        try:
            output = self._run(["api", f"repos/{repository}/releases/latest"])
        except RuntimeError as error:
            if "404" in str(error):
                return None
            raise
        return json.loads(output)
