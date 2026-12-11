from pydantic import EmailStr, Field

from app.schemas.common import Out, Strict


class SignupIn(Strict):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginIn(Strict):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserOut(Out):
    id: int
    email: str
    name: str
    skin_types: list[str]
    concerns: list[str]
    allergies: list[str]
    routine_time: str | None
    timezone: str
    city: str | None
    lat: float | None
    lon: float | None
    onboarded: bool = False
    reminders_enabled: bool = False

    @classmethod
    def from_user(cls, user) -> "UserOut":
        out = cls.model_validate(user)
        out.onboarded = user.onboarded_at is not None
        return out


class TokenOut(Out):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
