from typing import List

from pydantic import BaseModel, Field


class User(BaseModel):
    id: str | None = None
    skin_type: str = ""
    concerns: List[str] = Field(default_factory=list)
    allergies: List[str] = Field(default_factory=list)
