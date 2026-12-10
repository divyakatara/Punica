from datetime import date as dt_date
from typing import Dict, List

from pydantic import BaseModel, Field


class Food(BaseModel):
    breakfast: List[str] = Field(default_factory=list)
    lunch: List[str] = Field(default_factory=list)
    dinner: List[str] = Field(default_factory=list)
    snacks: List[str] = Field(default_factory=list)


class FoodNotes(BaseModel):
    breakfast: str = ""
    lunch: str = ""
    dinner: str = ""
    snacks: str = ""


class Habits(BaseModel):
    sleep: str = ""
    water: str = ""
    exercise: bool = False
    alcohol: bool = False


class DailyLog(BaseModel):
    date: dt_date = Field(default_factory=dt_date.today)
    mood: List[str] = Field(default_factory=list)
    symptoms: List[str] = Field(default_factory=list)
    digestion: List[str] = Field(default_factory=list)
    food: Food = Field(default_factory=Food)
    food_notes: FoodNotes = Field(default_factory=FoodNotes)
    habits: Habits = Field(default_factory=Habits)


def normalize_log_payload(payload: Dict) -> Dict:
    return {
        "date": payload.get("date", dt_date.today().isoformat()),
        "mood": payload.get("mood", payload.get("moods", [])),
        "symptoms": payload.get("symptoms", payload.get("skinSymptoms", [])),
        "digestion": payload.get("digestion", []),
        "food": payload.get("food", {}),
        "food_notes": payload.get("food_notes", payload.get("foodNotes", {})),
        "habits": payload.get("habits", {}),
    }
