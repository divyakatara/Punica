from fastapi import APIRouter

from services.compatibility import check_compatibility


router = APIRouter()


@router.post("/check")
def check(products: list[dict]) -> dict:
    return {"issues": check_compatibility(products)}