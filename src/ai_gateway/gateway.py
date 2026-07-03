"""Core gateway: route completions with fallback and cost tracking."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .providers import BaseProvider, CompletionResponse, ProviderRegistry


@dataclass
class CompletionRequest:
    messages: list[dict]
    model: str = "gpt-3.5-turbo"
    provider: Optional[str] = None  # None = use default/fallback chain
    temperature: float = 0.7


@dataclass
class GatewayStats:
    total_requests: int = 0
    fallback_used: int = 0
    total_cost_usd: float = 0.0
    total_tokens: int = 0


class AIGateway:
    def __init__(self, registry: ProviderRegistry, default_provider: str = "mock"):
        self.registry = registry
        self.default_provider = default_provider
        self.stats = GatewayStats()
        self.history: list[dict] = []

    def complete(self, request: CompletionRequest) -> CompletionResponse:
        self.stats.total_requests += 1
        order = [request.provider] if request.provider else []
        order += [p for p in self.registry.fallback_order if p != request.provider]
        if self.default_provider not in order:
            order.append(self.default_provider)

        last_error: Optional[str] = None
        for provider_name in order:
            try:
                provider = self.registry.get(provider_name)
                response = provider.complete(request.messages, request.model)
                self._record(request, provider_name, response, success=True)
                return response
            except Exception as exc:  # noqa: BLE001
                last_error = str(exc)
                self.stats.fallback_used += 1

        raise RuntimeError(f"All providers failed. Last error: {last_error}")

    def _record(self, request: CompletionRequest, provider_name: str, response: CompletionResponse, success: bool) -> None:
        self.stats.total_cost_usd += response.cost_usd
        self.stats.total_tokens += response.tokens
        self.history.append(
            {
                "provider": provider_name,
                "model": request.model,
                "tokens": response.tokens,
                "cost_usd": response.cost_usd,
                "success": success,
            }
        )
