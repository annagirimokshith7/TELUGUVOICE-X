from __future__ import annotations

import math
import wave
from pathlib import Path


def rms(frames: bytes, sample_width: int) -> float:
    if not frames or sample_width < 1:
        return 0.0
    if sample_width == 1:
        values = [value - 128 for value in frames]
        maximum = 128
    else:
        values = [
            int.from_bytes(frames[index:index + sample_width], "little", signed=True)
            for index in range(0, len(frames) - sample_width + 1, sample_width)
        ]
        maximum = 1 << (sample_width * 8 - 1)
    if not values:
        return 0.0
    return math.sqrt(sum(value * value for value in values) / len(values)) / maximum


def peak(frames: bytes, sample_width: int) -> float:
    if not frames or sample_width < 1:
        return 0.0
    if sample_width == 1:
        values = [abs(value - 128) for value in frames]
        maximum = 128
    else:
        values = [
            abs(int.from_bytes(frames[index:index + sample_width], "little", signed=True))
            for index in range(0, len(frames) - sample_width + 1, sample_width)
        ]
        maximum = 1 << (sample_width * 8 - 1)
    if not values:
        return 0.0
    return max(values) / maximum


def wav_metrics(path: str | Path) -> dict[str, float | int]:
    with wave.open(str(path), "rb") as handle:
        sample_width = handle.getsampwidth()
        sample_rate = handle.getframerate()
        frames_count = handle.getnframes()
        frames = handle.readframes(frames_count)
    duration = frames_count / sample_rate if sample_rate else 0.0
    return {
        "duration_seconds": duration,
        "sample_rate": sample_rate,
        "sample_width": sample_width,
        "rms": rms(frames, sample_width),
        "peak": peak(frames, sample_width),
    }
