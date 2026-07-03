# ai-gateway

AI Gateway / LLM Router: unified proxy across providers with fallback, retries, and cost tracking.

> Pilot project — offline-first mock providers. No API keys required to run the tests.

## Features

- Route chat completions to OpenAI / Anthropic / Gemini / local-style providers
- Automatic fallback chain when a provider fails
- Per-request cost and token tracking
- Pluggable provider registry

## Install

```bash
pip install -e .
```

## Quick start

```python
from ai_gateway import AIGateway, CompletionRequest, MockProvider, ProviderRegistry

registry = ProviderRegistry()
registry.register("mock", MockProvider(name="mock"), fallback=True)
gateway = AIGateway(registry, default_provider="mock")

response = gateway.complete(
    CompletionRequest(messages=[{"role": "user", "content": "Hello"}])
)
print(response.text)
print("Cost:", gateway.stats.total_cost_usd)
```

## Run tests

```bash
pip install -e ".[test]"
pytest
```

Add `pytest` to dev dependencies for running tests.

## Roadmap

- FastAPI HTTP server with `/v1/chat/completions`
- Real provider adapters (httpx-based)
- Retry with exponential backoff
- Rate limiting and API key auth
- Prometheus metrics export
