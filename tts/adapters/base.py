from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from audio.validation import AudioValidationResult, validate_audio


class BaseTTSAdapter(ABC):
    name: str
    model: str
    license_approved: bool = False
    telugu_verified: bool = False
    reference_based: bool = True
    requires_reference_audio: bool = True

    def validate_reference(self, audio: str | Path) -> AudioValidationResult:
        return validate_audio(audio)

    def can_serve(self) -> bool:
        return self.license_approved and self.telugu_verified

    @abstractmethod
    async def synthesize(self, text: str, reference_audio: str | Path | None, settings: dict[str, Any]) -> bytes:
        raise NotImplementedError

    @abstractmethod
    def get_capabilities(self) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    async def health_check(self) -> bool:
        raise NotImplementedError
