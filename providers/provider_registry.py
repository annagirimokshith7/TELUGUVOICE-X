from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .base import ProviderAdapter
from .groq import GroqAdapter
from .openrouter import OpenRouterAdapter


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, ProviderAdapter] = {}

    def register(self, provider: ProviderAdapter) -> None:
        if provider.name in self._providers:
            raise ValueError(f"duplicate provider: {provider.name}")
        self._providers[provider.name] = provider

    def get(self, name: str) -> ProviderAdapter:
        return self._providers[name]

    def all(self) -> list[ProviderAdapter]:
        return list(self._providers.values())

    def enabled(self) -> list[ProviderAdapter]:
        return [provider for provider in self._providers.values() if provider.check_free_eligibility()]

    @classmethod
    def from_file(cls, path: str | Path) -> ProviderRegistry:
        values = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        registry = cls()
        adapters: dict[str, type[ProviderAdapter]] = {"openrouter": OpenRouterAdapter, "groq": GroqAdapter}
        for item in values.get("providers", []):
            provider_type = item.get("type")
            if provider_type not in adapters:
                raise ValueError(f"unsupported provider type: {provider_type}")
            options: dict[str, Any] = {
                key: value
                for key, value in item.items()
                if key not in {"type", "api_key_env"}
            }
            if "api_key_env" in item:
                options["api_key_env"] = item["api_key_env"]
            registry.register(adapters[provider_type](**options))
        return registry
