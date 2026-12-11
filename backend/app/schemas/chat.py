from typing import Annotated, Literal

from pydantic import Field, StringConstraints

from app.schemas.common import Out, Strict

Message = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


class TurnIn(Strict):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatIn(Strict):
    message: Message
    # Earlier turns of this browser session. The server stores no transcript.
    history: list[TurnIn] = Field(default_factory=list, max_length=40)


class SafetyOut(Out):
    level: Literal["urgent", "see_dermatologist"]
    message: str


class ChatOut(Out):
    reply: str | None
    safety: SafetyOut | None
    is_demo: bool
