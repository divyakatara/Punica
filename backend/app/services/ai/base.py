from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal

EXTRACT_PROMPT = (
    "This photo shows a cosmetic product label. Transcribe only the ingredient list, "
    "as one comma-separated line in label order. Do not add, guess or correct ingredients. "
    "If no ingredient list is readable, reply with exactly: NONE"
)


class AIError(Exception):
    """A provider could not answer. The message is safe to show to users."""


@dataclass(frozen=True)
class ChatTurn:
    role: Literal["user", "assistant"]
    content: str


class AIProvider(ABC):
    name: str
    is_mock: bool = False

    @abstractmethod
    def chat(self, system: str, turns: list[ChatTurn]) -> str:
        """Reply to the conversation, following the system instructions."""

    @abstractmethod
    def extract_ingredients(self, image: bytes, media_type: str) -> str:
        """Return the ingredient text from a label photo, or "" if none is readable."""

    @staticmethod
    def clean_extraction(text: str) -> str:
        text = text.strip()
        return "" if text.upper() == "NONE" else text
