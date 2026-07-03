"""AI Gateway / LLM Router.

Unified proxy that routes chat completion requests across providers
(OpenAI, Anthropic, Gemini, local) with fallback, retries, and cost tracking.
Offline-testable with mock providers.
"""

from .gateway import AIGateway, CompletionRequest
from .providers import BaseProvider, MockProvider, ProviderRegistry

__all__ = ["AIGateway", "CompletionRequest", "BaseProvider", "MockProvider", "ProviderRegistry"]
__version__ = "0.1.0"
