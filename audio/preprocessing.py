from __future__ import annotations

import sys
import wave
from array import array
from pathlib import Path

from .metrics import peak


def normalize_wav(source: str | Path, destination: str | Path, target_peak: float = 0.89) -> None:
    if not 0 < target_peak <= 1:
        raise ValueError("target_peak must be greater than 0 and at most 1")
    with wave.open(str(source), "rb") as handle:
        params = handle.getparams()
        frames = handle.readframes(handle.getnframes())
    if params.sampwidth != 2:
        raise ValueError("normalization currently supports 16-bit PCM WAV only")
    current_peak = peak(frames, params.sampwidth)
    if current_peak == 0:
        raise ValueError("cannot normalize silent audio")
    gain = target_peak / current_peak
    samples = array("h")
    samples.frombytes(frames)
    if sys.byteorder != "little":
        samples.byteswap()
    maximum = 32767
    normalized = array(
        "h",
        (max(-32768, min(maximum, round(sample * gain))) for sample in samples),
    )
    if sys.byteorder != "little":
        normalized.byteswap()
    with wave.open(str(destination), "wb") as handle:
        handle.setparams(params)
        handle.writeframes(normalized.tobytes())
