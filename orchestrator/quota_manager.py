from __future__ import annotations

from datetime import datetime, timedelta, timezone


class QuotaManager:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, object]] = {}

    def _record(self, name: str) -> dict[str, object]:
        return self._records.setdefault(
            name,
            {"used": 0, "limit": None, "cooldown_until": None, "last_error": None},
        )

    def register(self, name: str, limit: int | None = None) -> None:
        record = self._record(name)
        if limit is not None:
            if limit < 0:
                raise ValueError("limit must not be negative")
            record["limit"] = limit

    def can_acquire(self, name: str, amount: int = 1) -> bool:
        if amount < 1:
            raise ValueError("amount must be at least 1")
        record = self._record(name)
        cooldown_until = record["cooldown_until"]
        if isinstance(cooldown_until, datetime) and cooldown_until > datetime.now(timezone.utc):
            return False
        limit = record["limit"]
        if isinstance(limit, int) and int(record["used"]) + amount > limit:
            return False
        return True

    def record_usage(self, name: str, amount: int = 1) -> None:
        if amount < 1:
            raise ValueError("amount must be at least 1")
        record = self._record(name)
        record["used"] = int(record["used"]) + amount

    def record_error(self, name: str, error: str, retry_after: int | None = None) -> None:
        record = self._record(name)
        record["last_error"] = error
        if retry_after is not None:
            if retry_after < 0:
                raise ValueError("retry_after must not be negative")
            record["cooldown_until"] = datetime.now(timezone.utc) + timedelta(seconds=retry_after)

    def cooldown(self, name: str, seconds: int) -> None:
        if seconds < 0:
            raise ValueError("seconds must not be negative")
        self._record(name)["cooldown_until"] = datetime.now(timezone.utc) + timedelta(seconds=seconds)

    def snapshot(self, name: str) -> dict[str, object]:
        record = self._record(name)
        cooldown_until = record["cooldown_until"]
        limit = record["limit"]
        return {
            "name": name,
            "used": record["used"],
            "limit": limit if isinstance(limit, int) else "UNKNOWN",
            "cooldown_until": cooldown_until.isoformat() if isinstance(cooldown_until, datetime) else None,
            "last_error": record["last_error"],
        }

    def snapshots(self) -> dict[str, dict[str, object]]:
        return {name: self.snapshot(name) for name in self._records}
