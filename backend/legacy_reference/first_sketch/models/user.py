from pydantic import BaseModel


class UserProfile(BaseModel):
    user_id: str
    age: int | None = None
    skin_type: str
    concerns: list[str] = []
