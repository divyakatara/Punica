from fastapi import APIRouter

from db import routines_collection
from models.routine import Routine

router = APIRouter(prefix="/routine", tags=["routine"])

ROUTINE_ID = "default"


def serialize_routine(routine: dict) -> dict:
    routine["id"] = str(routine.pop("_id"))
    return routine


@router.post("")
async def save_routine(routine: Routine):
    data = routine.model_dump(mode="json")
    await routines_collection.update_one(
        {"_id": ROUTINE_ID},
        {"$set": data},
        upsert=True,
    )
    saved = await routines_collection.find_one({"_id": ROUTINE_ID})
    return serialize_routine(saved)


@router.get("")
async def get_routine():
    routine = await routines_collection.find_one({"_id": ROUTINE_ID})
    if routine is None:
        return Routine().model_dump(mode="json")
    return serialize_routine(routine)
