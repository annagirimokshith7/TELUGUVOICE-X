from __future__ import annotations

import wave
from dataclasses import dataclass, field
from pathlib import Path

from .metrics import wav_metrics


@dataclass
class AudioValidationResult:
    valid: bool
    errors: list[str] = field(default_factory=list)
    duration_seconds: float | None = None
    sample_rate: int | None = None
    channels: int | None = None
    sample_width: int | None = None
    rms: float | None = None


def validate_audio(
    path: str | Path,
    min_duration_seconds: float = 3.0,
    max_duration_seconds: float = 20.0,
    max_file_bytes: int = 10 * 1024 * 1024,
    silence_threshold: float = 0.001,
) -> AudioValidationResult:
    audio_path = Path(path)
    errors: list[str] = []
    if not audio_path.exists():
        return AudioValidationResult(valid=False, errors=["audio file does not exist"])
    if audio_path.suffix.lower() != ".wav":
        return AudioValidationResult(valid=False, errors=["only WAV input is supported"])
    if audio_path.stat().st_size > max_file_bytes:
        errors.append("audio file exceeds the size limit")
    try:
        with wave.open(str(audio_path), "rb") as handle:
            channels = handle.getnchannels()
            sample_width = handle.getsampwidth()
            sample_rate = handle.getframerate()
            frames = handle.getnframes()
        metrics = wav_metrics(audio_path)
    except (wave.Error, EOFError, OSError) as error:
        return AudioValidationResult(valid=False, errors=[f"invalid WAV file: {error}"])
    duration = float(metrics["duration_seconds"])
    if not min_duration_seconds <= duration <= max_duration_seconds:
        errors.append(f"duration must be between {min_duration_seconds} and {max_duration_seconds} seconds")
    if sample_rate < 8000:
        errors.append("sample rate must be at least 8000 Hz")
    if channels not in {1, 2}:
        errors.append("channels must be mono or stereo")
    if sample_width not in {1, 2, 3, 4}:
        errors.append("unsupported sample width")
    if float(metrics["rms"]) <= silence_threshold:
        errors.append("audio is silent or too quiet")
    return AudioValidationResult(
        valid=not errors,
        errors=errors,
        duration_seconds=duration,
        sample_rate=sample_rate,
        channels=channels,
        sample_width=sample_width,
        rms=float(metrics["rms"]),
    )
