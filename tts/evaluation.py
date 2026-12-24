from __future__ import annotations

from pathlib import Path
from typing import Any

from audio.metrics import wav_metrics


HUMAN_RATING_KEYS = {"pronunciation", "naturalness", "speaker_similarity", "intelligibility", "artifacts"}


def compare_outputs(reference: str | Path, generated: str | Path) -> dict[str, Any]:
    return {
        "reference": wav_metrics(reference),
        "generated": wav_metrics(generated),
        "human_listening_evaluation_required": True,
    }


def summarize_human_ratings(ratings: dict[str, int]) -> dict[str, Any]:
    missing = HUMAN_RATING_KEYS - set(ratings)
    if missing:
        raise ValueError(f"missing human ratings: {sorted(missing)}")
    if any(not 1 <= ratings[key] <= 5 for key in HUMAN_RATING_KEYS):
        raise ValueError("human ratings must be between 1 and 5")
    return {"ratings": ratings, "average": sum(ratings.values()) / len(ratings)}
