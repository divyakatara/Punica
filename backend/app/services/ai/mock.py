"""Deterministic stand-in used when no AI key is configured. Always labelled as a sample."""

from app.services.ai.base import AIProvider, ChatTurn
from app.services.chat_context import PATTERNS_HEADING

SAMPLE_LABEL = "Aqua, Glycerin, Niacinamide, Butylene Glycol, Salicylic Acid, Panthenol, Phenoxyethanol, Parfum"
MOCK_PREFIX = "[Demo reply — no AI key is set up]"


def _section(system: str, heading: str) -> list[str]:
    """The "- " lines that follow a heading in the context block."""
    _, found, rest = system.partition(f"\n{heading}\n")
    if not found:
        return []
    block = rest.split("\n\n")[0].split("\n")
    return [line for line in block if line.startswith("- ") and line != "- None yet."]


class MockProvider(AIProvider):
    name = "mock"
    is_mock = True

    def chat(self, system: str, turns: list[ChatTurn]) -> str:
        """No model here: show what the real one would be given to work from."""
        question = turns[-1].content.strip() if turns else ""
        patterns = _section(system, PATTERNS_HEADING)
        shown = "\n".join(patterns) if patterns else "- None yet."
        return (
            f"{MOCK_PREFIX} You asked: “{question[:200]}”\n\n"
            f"Here is what your logs currently show:\n{shown}\n\n"
            "With an AI provider set up, Punica would talk this through with you."
        )

    def extract_ingredients(self, image: bytes, media_type: str) -> str:
        return SAMPLE_LABEL
