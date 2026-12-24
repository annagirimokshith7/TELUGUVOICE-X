import io
import wave

import pytest

from tts.adapters.indic_tiny import IndicTinyTTSAdapter


class FakeEngine:
    sample_rate = 24000

    def __init__(self) -> None:
        self.calls = []

    def synthesize(self, text, voice, speed, seed):
        self.calls.append((text, voice, speed, seed))
        return [0.0, 0.5, -0.5, 1.0, -1.0]


async def test_indic_tiny_adapter_generates_wav_with_settings() -> None:
    engine = FakeEngine()
    adapter = IndicTinyTTSAdapter(engine=engine)
    payload = await adapter.synthesize(
        "నమస్కారం",
        None,
        {"voice": "male", "speed": 1.2, "seed": 7},
    )
    with wave.open(io.BytesIO(payload), "rb") as handle:
        assert handle.getframerate() == 24000
        assert handle.getnchannels() == 1
        assert handle.getsampwidth() == 2
        assert handle.getnframes() == 5
    assert engine.calls == [("నమస్కారం", "male", 1.2, 7)]


async def test_indic_tiny_adapter_rejects_invalid_settings() -> None:
    adapter = IndicTinyTTSAdapter(engine=FakeEngine())
    with pytest.raises(ValueError, match="voice"):
        await adapter.synthesize("నమస్కారం", None, {"voice": "other"})
    with pytest.raises(ValueError, match="speed"):
        await adapter.synthesize("నమస్కారం", None, {"speed": 5})


async def test_indic_tiny_adapter_capabilities_and_health() -> None:
    adapter = IndicTinyTTSAdapter(engine=FakeEngine())
    capabilities = adapter.get_capabilities()
    assert capabilities["reference_based"] is False
    assert capabilities["requires_reference_audio"] is False
    assert capabilities["voices"] == ["female", "male"]
    assert await adapter.health_check() is True
