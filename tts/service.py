from __future__ import annotations

from pathlib import Path
from typing import Any

from audio.validation import validate_audio

from .adapters.registry import TTSRegistry
from .preprocessing import normalize_telugu_text


class TTSService:
    def __init__(self, registry: TTSRegistry) -> None:
        self.registry = registry

    async def synthesize(
        self,
        adapter_name: str,
        text: str,
        reference_audio: str | Path,
        consent: bool,
        settings: dict[str, Any] | None = None,
    ) -> bytes:
        if not consent:
            raise PermissionError("documented speaker consent is required")
        normalized = normalize_telugu_text(text)
        validation = validate_audio(reference_audio)
        if not validation.valid:
            raise ValueError("; ".join(validation.errors))
        adapter = self.registry.get(adapter_name)
        reference_validation = adapter.validate_reference(reference_audio)
        if not reference_validation.valid:
            raise ValueError("; ".join(reference_validation.errors))
        return await adapter.synthesize(normalized, reference_audio, settings or {})
