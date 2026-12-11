from pydantic import Field

from app.schemas.common import Out, Strict


class ReminderOut(Out):
    key: str
    kind: str
    milestone: str
    message: str
    entry_id: int
    read: bool = False


class RemindersOut(Out):
    items: list[ReminderOut]
    unread: int


class ReadIn(Strict):
    keys: list[str] = Field(max_length=200)


class PushKeyOut(Out):
    enabled: bool
    public_key: str | None


class PushKeys(Strict):
    p256dh: str = Field(min_length=10, max_length=200)
    auth: str = Field(min_length=8, max_length=100)


class SubscriptionIn(Strict):
    endpoint: str = Field(max_length=600)
    keys: PushKeys


class UnsubscribeIn(Strict):
    endpoint: str = Field(max_length=600)
