from __future__ import annotations

from .base import BaseTTSAdapter


class UnavailableTTSError(RuntimeError):
    pass


class TTSRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, BaseTTSAdapter] = {}

    def register(self, adapter: BaseTTSAdapter) -> None:
        if adapter.name in self._adapters:
            raise ValueError(f"duplicate TTS adapter: {adapter.name}")
        if not adapter.can_serve():
            raise ValueError("adapter requires approved license and verified Telugu capability")
        self._adapters[adapter.name] = adapter

    def get(self, name: str) -> BaseTTSAdapter:
        if name not in self._adapters:
            raise UnavailableTTSError(f"TTS adapter {name} is not registered")
        adapter = self._adapters[name]
        if not adapter.can_serve():
            raise UnavailableTTSError(f"TTS adapter {name} is not verified")
        return adapter

    def all(self) -> list[BaseTTSAdapter]:
        return list(self._adapters.values())
