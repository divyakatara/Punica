from fastapi import APIRouter

from services.ingredient_checker import analyze_ingredients


router = APIRouter()


@router.post("/analyze")
def analyze(product: dict) -> list[dict[str, str]]:
    ingredients = product.get("ingredients", [])
    return analyze_ingredients(ingredients)