from fastapi import APIRouter

from db import logs_collection
from models.daily_log import DailyLog, normalize_log_payload

router = APIRouter(prefix="/logs", tags=["logs"])


def serialize_log(log: dict) -> dict:
    log["id"] = str(log.pop("_id"))
    return log


@router.post("")
async def save_log(payload: dict):
    log = DailyLog(**normalize_log_payload(payload))
    try:
        await logs_collection.insert_one(log.model_dump(mode="json"))
        return {"message": "saved"}
    except Exception as e:
        return {"error": str(e)}


@router.get("")
async def get_logs():
    logs = await logs_collection.find().sort("date", -1).to_list(length=100)
    return [serialize_log(log) for log in logs]
