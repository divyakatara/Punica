from fastapi import APIRouter

from services.rule_engine import get_next_question


router = APIRouter()


@router.post("/next")
def next_question(user_response: dict) -> dict:
    return get_next_question(user_response)