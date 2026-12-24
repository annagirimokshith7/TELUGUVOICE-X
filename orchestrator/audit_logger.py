from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import utc_now


class AuditLogger:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def log(self, event: str, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        record = {"timestamp": utc_now().isoformat(), "event": event, "data": self._sanitize(data)}
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    def events(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line]

    @classmethod
    def _sanitize(cls, value: Any) -> Any:
        if isinstance(value, dict):
            return {
                key: "[redacted]"
                if any(term in key.lower() for term in ("key", "token", "secret", "password", "cookie"))
                else cls._sanitize(item)
                for key, item in value.items()
            }
        if isinstance(value, list):
            return [cls._sanitize(item) for item in value]
        return value
