"""Claude through the official Anthropic SDK."""

import base64
import logging

import anthropic

from app.services.ai.base import EXTRACT_PROMPT, AIError, AIProvider, ChatTurn

logger = logging.getLogger("punica")

DEFAULT_MODEL = "claude-opus-5-5"
MAX_TOKENS = 16000
# If a safety classifier declines a request, the API retries it on another model.
FALLBACK_BETA = "server-side-fallback-2026-07-01"


class AnthropicProvider(AIProvider):
    name = "anthropic"

    def __init__(self, api_key: str, model: str = ""):
        if not api_key:
            raise AIError("The AI service isn't configured.")
        self.client = anthropic.Anthropic(api_key=api_key, timeout=60.0, max_retries=1)
        self.model = model or DEFAULT_MODEL

    def _create(self, *, effort: str, **request) -> str:
        try:
            response = self.client.beta.messages.create(
                model=self.model,
                max_tokens=MAX_TOKENS,
                output_config={"effort": effort},
                betas=[FALLBACK_BETA],
                fallbacks="default",
                **request,
            )
        except anthropic.AuthenticationError as error:
            logger.error("Anthropic rejected the API key (request %s)", error.request_id)
            raise AIError("The AI service isn't configured correctly.") from error
        except anthropic.RateLimitError as error:
            raise AIError("The AI service is busy. Try again in a minute.") from error
        except anthropic.APIStatusError as error:
            logger.error("Anthropic API error %s (request %s)", error.status_code, error.request_id)
            raise AIError("The AI service had a problem.") from error
        except anthropic.APIConnectionError as error:
            raise AIError("Couldn't reach the AI service.") from error

        if response.stop_reason == "refusal":
            raise AIError("The AI service declined to answer that one.")
        text = "".join(block.text for block in response.content if block.type == "text").strip()
        if not text:
            raise AIError("The AI service sent an empty reply.")
        return text

    def chat(self, system: str, turns: list[ChatTurn]) -> str:
        messages = [{"role": turn.role, "content": turn.content} for turn in turns]
        return self._create(effort="medium", system=system, messages=messages)

    def extract_ingredients(self, image: bytes, media_type: str) -> str:
        source = {"type": "base64", "media_type": media_type, "data": base64.standard_b64encode(image).decode()}
        content = [{"type": "image", "source": source}, {"type": "text", "text": EXTRACT_PROMPT}]
        return self.clean_extraction(self._create(effort="low", messages=[{"role": "user", "content": content}]))
