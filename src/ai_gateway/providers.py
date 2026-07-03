"""Provider abstractions and registry."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CompletionResponse:
    text: str
    provider: str
    model: str
    tokens: int = 0
    cost_usd: float = 0.0


class BaseProvider(ABC):
    """Interface: complete(messages) -> CompletionResponse."""

    @abstractmethod
    def complete(self, messages: list[dict], model: str) -> CompletionResponse:
        ...


class MockProvider(BaseProvider):
    """Deterministic mock provider for offline testing.

    Can be configured to fail N times then succeed (for fallback testing).
    """

    def __init__(self, name: str, fail_times: int = 0, latency_ms: int = 0):
        self.name = name
        self.fail_times = fail_times
        self.latency_ms = latency_ms
        self.calls: list[tuple[list[dict], str]] = []
        self._fail_count = 0

    def complete(self, messages: list[dict], model: str) -> CompletionResponse:
        self.calls.append((messages, model))
        if self._fail_count < self.fail_times:
            self._fail_count += 1
            raise RuntimeError(f"{self.name} simulated failure")
        joined = " ".join(m.get("content", "") for m in messages)
        return CompletionResponse(
            text=f"[{self.name}] echo: {joined[:80]}",
            provider=self.name,
            model=model,
            tokens=len(joined.split()),
            cost_usd=len(joined.split()) * 0.00001,
        )


class ProviderRegistry:
    """Holds providers by name and selects them with fallback order."""

    def __init__(self):
        self._providers: dict[str, BaseProvider] = {}
        self.fallback_order: list[str] = []

    def register(self, name: str, provider: BaseProvider, *, fallback: bool = False) -> None:
        self._providers[name] = provider
        if fallback:
            self.fallback_order.append(name)

    def get(self, name: str) -> BaseProvider:
        if name not in self._providers:
            raise KeyError(f"Unknown provider: {name}")
        return self._providers[name]

    def all_names(self) -> list[str]:
        return list(self._providers.keys())
