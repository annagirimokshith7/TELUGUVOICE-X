import math
import wave
from array import array
from pathlib import Path
from typing import Any

import pytest

from audio.preprocessing import normalize_wav
from audio.validation import validate_audio
from tts.adapters.base import BaseTTSAdapter
from tts.adapters.registry import TTSRegistry, UnavailableTTSError
from tts.preprocessing import normalize_telugu_text
from tts.service import TTSService


def write_wav(path: Path, duration: float = 4.0, amplitude: float = 0.2) -> None:
    sample_rate = 16000
    frames = int(sample_rate * duration)
    samples = array("h", (round(32767 * amplitude * math.sin(2 * math.pi * 220 * index / sample_rate)) for index in range(frames)))
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(samples.tobytes())


class DummyAdapter(BaseTTSAdapter):
    name = "dummy"
    model = "dummy-model"
    license_approved = True
    telugu_verified = True

    async def synthesize(self, text: str, reference_audio: str | Path | None, settings: dict[str, Any]) -> bytes:
        return b"generated"

    def get_capabilities(self) -> dict[str, Any]:
        return {"name": self.name, "output_format": "audio/wav", "telugu_verified": True}

    async def health_check(self) -> bool:
        return True


class FixedVoiceDummyAdapter(DummyAdapter):
    name = "fixed-voice-dummy"
    reference_based = False
    requires_reference_audio = False

    async def synthesize(self, text: str, reference_audio: str | Path | None, settings: dict[str, Any]) -> bytes:
        return b"fixed-voice-generated"


def test_wav_validation_and_normalization(tmp_path) -> None:
    source = tmp_path / "reference.wav"
    write_wav(source)
    result = validate_audio(source)
    assert result.valid
    destination = tmp_path / "normalized.wav"
    normalize_wav(source, destination)
    assert validate_audio(destination).valid


def test_invalid_audio_is_rejected(tmp_path) -> None:
    source = tmp_path / "short.wav"
    write_wav(source, duration=1.0)
    assert not validate_audio(source).valid


def test_telugu_text_validation() -> None:
    assert normalize_telugu_text("  నమస్కారం\n") == "నమస్కారం"
    with pytest.raises(ValueError, match="Telugu"):
        normalize_telugu_text("hello")


async def test_tts_service_requires_consent_and_verified_adapter(tmp_path) -> None:
    reference = tmp_path / "reference.wav"
    write_wav(reference)
    registry = TTSRegistry()
    registry.register(DummyAdapter())
    service = TTSService(registry)
    with pytest.raises(PermissionError):
        await service.synthesize("dummy", "నమస్కారం", reference, False)
    assert await service.synthesize("dummy", "నమస్కారం", reference, True) == b"generated"
    with pytest.raises(UnavailableTTSError):
        await service.synthesize("missing", "నమస్కారం", reference, True)


async def test_fixed_voice_adapter_does_not_require_reference_or_consent() -> None:
    registry = TTSRegistry()
    registry.register(FixedVoiceDummyAdapter())
    service = TTSService(registry)
    assert await service.synthesize("fixed-voice-dummy", "నమస్కారం", None, False) == b"fixed-voice-generated"


async def test_reference_adapter_requires_audio() -> None:
    registry = TTSRegistry()
    registry.register(DummyAdapter())
    service = TTSService(registry)
    with pytest.raises(ValueError, match="reference audio"):
        await service.synthesize("dummy", "నమస్కారం", None, True)
