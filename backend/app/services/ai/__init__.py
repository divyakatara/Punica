"""AI provider selection. AI_PROVIDER=mock (default) | gemini | anthropic."""

from app.config import Settings, get_settings
from app.services.ai.base import AIError, AIProvider, ChatTurn


def get_provider(settings: Settings | None = None) -> AIProvider:
    settings = settings or get_settings()
    if settings.ai_provider == "anthropic":
        from app.services.ai.anthropic_provider import AnthropicProvider

        return AnthropicProvider(settings.anthropic_api_key, settings.anthropic_model)
    if settings.ai_provider == "gemini":
        from app.services.ai.gemini import GeminiProvider

        return GeminiProvider(settings.gemini_api_key, settings.gemini_model)
    from app.services.ai.mock import MockProvider

    return MockProvider()


__all__ = ["AIError", "AIProvider", "ChatTurn", "get_provider"]
