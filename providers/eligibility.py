from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class ZeroBillingPolicy:
    free_only: bool = True
    allow_paid_models: bool = False
    allow_paid_fallback: bool = False
    allow_paid_gpu: bool = False
    allow_paid_hosting: bool = False
    allow_automatic_purchases: bool = False

    @classmethod
    def from_mapping(cls, values: dict[str, Any]) -> ZeroBillingPolicy:
        return cls(
            free_only=bool(values.get("FREE_ONLY", True)),
            allow_paid_models=bool(values.get("ALLOW_PAID_MODELS", False)),
            allow_paid_fallback=bool(values.get("ALLOW_PAID_FALLBACK", False)),
            allow_paid_gpu=bool(values.get("ALLOW_PAID_GPU", False)),
            allow_paid_hosting=bool(values.get("ALLOW_PAID_HOSTING", False)),
            allow_automatic_purchases=bool(values.get("ALLOW_AUTOMATIC_PURCHASES", False)),
        )

    @classmethod
    def from_file(cls, path: str | Path) -> ZeroBillingPolicy:
        values = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        return cls.from_mapping(values)


def enforce_zero_billing(policy: ZeroBillingPolicy) -> None:
    if not policy.free_only:
        raise PermissionError("FREE_ONLY must be true")
    prohibited = {
        "ALLOW_PAID_MODELS": policy.allow_paid_models,
        "ALLOW_PAID_FALLBACK": policy.allow_paid_fallback,
        "ALLOW_PAID_GPU": policy.allow_paid_gpu,
        "ALLOW_PAID_HOSTING": policy.allow_paid_hosting,
        "ALLOW_AUTOMATIC_PURCHASES": policy.allow_automatic_purchases,
    }
    enabled = [name for name, value in prohibited.items() if value]
    if enabled:
        raise PermissionError(f"paid capabilities are prohibited: {', '.join(enabled)}")
