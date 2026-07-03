"""Tests for ai-gateway using mock providers (offline)."""

from __future__ import annotations

from ai_gateway import AIGateway, CompletionRequest, MockProvider, ProviderRegistry


def test_gateway_routes_to_provider():
    registry = ProviderRegistry()
    mock = MockProvider(name="mock", fail_times=0)
    registry.register("mock", mock, fallback=True)

    gateway = AIGateway(registry, default_provider="mock")
    response = gateway.complete(CompletionRequest(messages=[{"role": "user", "content": "hello"}]))

    assert response.provider == "mock"
    assert "hello" in response.text
    assert gateway.stats.total_requests == 1
    assert len(mock.calls) == 1


def test_gateway_falls_back_on_failure():
    registry = ProviderRegistry()
    primary = MockProvider(name="primary", fail_times=2)
    secondary = MockProvider(name="secondary", fail_times=0)
    registry.register("primary", primary, fallback=True)
    registry.register("secondary", secondary, fallback=True)

    gateway = AIGateway(registry, default_provider="primary")
    response = gateway.complete(CompletionRequest(messages=[{"role": "user", "content": "hi"}]))

    assert response.provider == "secondary"
    assert gateway.stats.fallback_used == 1
    assert gateway.stats.total_requests == 1


def test_gateway_tracks_cost_and_tokens():
    registry = ProviderRegistry()
    mock = MockProvider(name="mock", fail_times=0)
    registry.register("mock", mock, fallback=True)
    gateway = AIGateway(registry, default_provider="mock")

    gateway.complete(CompletionRequest(messages=[{"role": "user", "content": "one two three"}]))
    assert gateway.stats.total_tokens == 3
    assert gateway.stats.total_cost_usd > 0
