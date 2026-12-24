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
        reference_audio: str | Path | None,
        consent: bool,
        settings: dict[str, Any] | None = None,
    ) -> bytes:
        normalized = normalize_telugu_text(text)
        adapter = self.registry.get(adapter_name)
        if adapter.requires_reference_audio:
            if not consent:
                raise PermissionError("documented speaker consent is required")
            if reference_audio is None:
                raise ValueError("reference audio is required for this adapter")
            validation = validate_audio(reference_audio)
            if not validation.valid:
                raise ValueError("; ".join(validation.errors))
            reference_validation = adapter.validate_reference(reference_audio)
            if not reference_validation.valid:
                raise ValueError("; ".join(reference_validation.errors))
        return await adapter.synthesize(normalized, reference_audio, settings or {})
