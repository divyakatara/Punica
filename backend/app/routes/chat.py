from fastapi import APIRouter

from app.deps import CurrentUser, DbSession, local_today
from app.errors import ApiError
from app.schemas.chat import ChatIn, ChatOut
from app.services import chat_safety
from app.services.ai import AIError, ChatTurn, get_provider
from app.services.chat_context import SYSTEM_PROMPT, build_context

router = APIRouter(prefix="/chat", tags=["chat"])
HISTORY_TURNS = 10


@router.post("", response_model=ChatOut)
def chat(body: ChatIn, user: CurrentUser, db: DbSession):
    notice = chat_safety.check(body.message)
    try:
        provider = get_provider()
        if notice and notice.level == "urgent":
            # Nothing a model could add should sit between them and urgent care.
            return ChatOut(reply=None, safety=notice, is_demo=provider.is_mock)

        turns = [ChatTurn(t.role, t.content) for t in body.history[-HISTORY_TURNS:]]
        while turns and turns[0].role != "user":
            turns.pop(0)
        turns.append(ChatTurn("user", body.message))
        system = f"{SYSTEM_PROMPT}\n\n{build_context(db, user, local_today(user))}"
        reply = provider.chat(system, turns)
    except AIError as error:
        if notice:
            return ChatOut(reply=None, safety=notice, is_demo=False)
        raise ApiError(502, "ai_unavailable", str(error)) from error
    return ChatOut(reply=reply, safety=notice, is_demo=provider.is_mock)
