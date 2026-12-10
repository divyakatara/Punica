"""Deterministic stand-in used when no AI key is configured. Always labelled as a sample."""

from app.services.ai.base import AIProvider, ChatTurn

SAMPLE_LABEL = "Aqua, Glycerin, Niacinamide, Butylene Glycol, Salicylic Acid, Panthenol, Phenoxyethanol, Parfum"
MOCK_PREFIX = "[Demo reply — no AI key is set up]"


class MockProvider(AIProvider):
    name = "mock"
    is_mock = True

    def chat(self, system: str, turns: list[ChatTurn]) -> str:
        question = turns[-1].content.strip() if turns else ""
        return (
            f"{MOCK_PREFIX} You asked: “{question[:200]}”. "
            "With a real AI provider, Punica would answer from your own logs, products and patterns."
        )

    def extract_ingredients(self, image: bytes, media_type: str) -> str:
        return SAMPLE_LABEL
