from typing import List

from pydantic import BaseModel, Field


class Product(BaseModel):
    id: int | str
    name: str
    product: str = ""
    completed: bool = False


class RoutineCompletion(BaseModel):
    morning: bool = False
    night: bool = False


class Routine(BaseModel):
    morning: List[Product] = Field(default_factory=list)
    night: List[Product] = Field(default_factory=list)
    completion_status: RoutineCompletion = Field(default_factory=RoutineCompletion)
