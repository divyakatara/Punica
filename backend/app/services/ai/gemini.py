"""Google Gemini through its REST generateContent endpoint."""

import base64
import logging

import httpx

from app.services.ai.base import EXTRACT_PROMPT, AIError, AIProvider, ChatTurn

logger = logging.getLogger("punica")

DEFAULT_MODEL = "gemini-3.8-flash"
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiProvider(AIProvider):
    name = "gemini"

    def __init__(self, api_key: str, model: str = ""):
        if not api_key:
            raise AIError("The AI service isn't configured.")
        self.api_key = api_key
        self.model = model or DEFAULT_MODEL

    def _generate(self, body: dict) -> str:
        try:
            response = httpx.post(
                f"{BASE_URL}/{self.model}:generateContent",
                headers={"x-goog-api-key": self.api_key},  # a header keeps the key out of URL logs
                json=body,
                timeout=60.0,
            )
            response.raise_for_status()
            parts = response.json()["candidates"][0]["content"]["parts"]
        except httpx.HTTPStatusError as error:
            logger.error("Gemini API error %s", error.response.status_code)
            raise AIError("The AI service had a problem.") from error
        except httpx.HTTPError as error:
            raise AIError("Couldn't reach the AI service.") from error
        except (KeyError, IndexError, ValueError) as error:
            raise AIError("The AI service sent an unreadable reply.") from error
        text = "".join(part.get("text", "") for part in parts if not part.get("thought")).strip()
        if not text:
            raise AIError("The AI service sent an empty reply.")
        return text

    def chat(self, system: str, turns: list[ChatTurn]) -> str:
        contents = [
            {"role": "model" if turn.role == "assistant" else "user", "parts": [{"text": turn.content}]}
            for turn in turns
        ]
        return self._generate({"system_instruction": {"parts": [{"text": system}]}, "contents": contents})

    def extract_ingredients(self, image: bytes, media_type: str) -> str:
        data = base64.standard_b64encode(image).decode()
        parts = [{"inline_data": {"mime_type": media_type, "data": data}}, {"text": EXTRACT_PROMPT}]
        return self.clean_extraction(self._generate({"contents": [{"role": "user", "parts": parts}]}))
