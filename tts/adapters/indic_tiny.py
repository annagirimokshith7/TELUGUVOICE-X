from __future__ import annotations

import asyncio
import importlib
import io
import sys
import wave
from array import array
from pathlib import Path
from typing import Any

from .base import BaseTTSAdapter


def _wav_bytes(wav: Any, sample_rate: int) -> bytes:
    samples = array(
        "h",
        (int(max(-1.0, min(1.0, float(sample))) * 32767) for sample in wav),
    )
    if not samples:
        raise ValueError("model returned empty audio")
    if sys.byteorder == "big":
        samples.byteswap()
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(samples.tobytes())
    return buffer.getvalue()


class IndicTinyTTSAdapter(BaseTTSAdapter):
    name = "indic-tiny-telugu"
    model = "sulabhkatiyar/indic-tiny-tts-telugu"
    license_approved = True
    telugu_verified = True
    reference_based = False
    requires_reference_audio = False
    voices = ("female", "male")

    def __init__(self, engine: Any | None = None) -> None:
        self._engine = engine

    def _load_engine(self, threads: int) -> Any:
        if self._engine is not None:
            return self._engine
        from huggingface_hub import snapshot_download

        folder = Path(snapshot_download(self.model, ignore_patterns=["*.safetensors"]))
        sys.path.insert(0, str(folder))
        try:
            module = importlib.import_module("indic_tiny_tts")
        finally:
            sys.path.remove(str(folder))
        self._engine = module.TinyTTSOnnx.from_pretrained(str(folder), threads=threads)
        return self._engine

    async def synthesize(
        self,
        text: str,
        reference_audio: str | Path | None,
        settings: dict[str, Any],
    ) -> bytes:
        voice = str(settings.get("voice", "female"))
        if voice not in self.voices:
            raise ValueError(f"voice must be one of {', '.join(self.voices)}")
        speed = float(settings.get("speed", 1.0))
        if not 0.25 <= speed <= 4.0:
            raise ValueError("speed must be between 0.25 and 4.0")
        threads = int(settings.get("threads", 1))
        if not 1 <= threads <= 8:
            raise ValueError("threads must be between 1 and 8")
        seed = settings.get("seed")
        engine = await asyncio.to_thread(self._load_engine, threads)
        wav = await asyncio.to_thread(
            engine.synthesize,
            text,
            voice=voice,
            speed=speed,
            seed=int(seed) if seed is not None else None,
        )
        return _wav_bytes(wav, int(engine.sample_rate))

    def get_capabilities(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "model": self.model,
            "model_url": f"https://huggingface.co/{self.model}",
            "license": "CC-BY-4.0 weights; MIT code and vocoder",
            "license_url": "https://huggingface.co/sulabhkatiyar/indic-tiny-tts-telugu#licence",
            "attribution": "Indic Tiny TTS Telugu by Sulabh Katiyar; Telugu voices from AI4Bharat Rasa",
            "reference_based": self.reference_based,
            "requires_reference_audio": self.requires_reference_audio,
            "telugu_verified": self.telugu_verified,
            "voices": list(self.voices),
            "output_format": "audio/wav",
            "sample_rate": 24000,
        }

    async def health_check(self) -> bool:
        try:
            await asyncio.to_thread(self._load_engine, 1)
        except Exception:
            return False
        return True
