"""The real providers, exercised against fakes (no key and no network)."""

from types import SimpleNamespace

import httpx
import pytest

from app.services.ai import AIError, ChatTurn
from app.services.ai import gemini as gemini_module
from app.services.ai.anthropic_provider import AnthropicProvider


def anthropic_with(reply):
    provider = AnthropicProvider("test-key")
    calls = []

    def create(**kwargs):
        calls.append(kwargs)
        return reply

    provider.client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(create=create)))
    return provider, calls


def message(stop_reason, *texts):
    blocks = [SimpleNamespace(type="thinking")] + [SimpleNamespace(type="text", text=t) for t in texts]
    return SimpleNamespace(stop_reason=stop_reason, content=blocks)


def test_anthropic_chat_request_and_reply():
    provider, calls = anthropic_with(message("end_turn", "Hello ", "there"))
    assert provider.chat("be kind", [ChatTurn("user", "hi")]) == "Hello there"
    assert calls[0]["model"] == "claude-opus-5-5"
    assert calls[0]["system"] == "be kind"
    assert calls[0]["fallbacks"] == "default"


def test_anthropic_refusal_is_not_read_as_an_answer():
    provider, _ = anthropic_with(message("refusal", "partial"))
    with pytest.raises(AIError):
        provider.chat("s", [ChatTurn("user", "hi")])


def test_anthropic_unreadable_label_gives_empty_text():
    provider, calls = anthropic_with(message("end_turn", "NONE"))
    assert provider.extract_ingredients(b"img", "image/png") == ""
    assert calls[0]["messages"][0]["content"][0]["source"]["media_type"] == "image/png"


def test_gemini_request_shape_and_errors(monkeypatch):
    seen = {}

    def ok(url, **kwargs):
        seen.update(url=url, **kwargs)
        body = {"candidates": [{"content": {"parts": [{"text": "Aqua, Glycerin"}]}}]}
        return httpx.Response(200, json=body, request=httpx.Request("POST", url))

    monkeypatch.setattr(gemini_module.httpx, "post", ok)
    provider = gemini_module.GeminiProvider("secret-key")
    assert provider.extract_ingredients(b"img", "image/jpeg") == "Aqua, Glycerin"
    assert "secret-key" not in seen["url"] and seen["headers"]["x-goog-api-key"] == "secret-key"

    monkeypatch.setattr(gemini_module.httpx, "post",
                        lambda url, **kw: httpx.Response(500, request=httpx.Request("POST", url)))
    with pytest.raises(AIError):
        provider.chat("s", [ChatTurn("user", "hi")])
