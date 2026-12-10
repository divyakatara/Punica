"""Shaping products and shelf entries for the API."""

import calendar
from datetime import date

from app.models import Product, User, UserProduct
from app.schemas.products import IngredientOut, ProductOut, ShelfEntryOut


def add_months(start: date, months: int) -> date:
    year, month = divmod(start.month - 1 + months, 12)
    year, month = start.year + year, month + 1
    return date(year, month, min(start.day, calendar.monthrange(year, month)[1]))


def matches_allergy(ingredient, allergies: list[str]) -> bool:
    """An allergy matches an ingredient's name, alias or class ("fragrance", "paraben", ...)."""
    names = [ingredient.inci_name, ingredient.display_name.lower(), *ingredient.aliases]
    for allergy in (a.strip().lower() for a in allergies):
        if allergy and (allergy in ingredient.classes or any(allergy in n.lower() for n in names)):
            return True
    return False


def product_out(product: Product, user: User) -> ProductOut:
    ingredients = []
    for link in product.ingredient_links:
        out = IngredientOut.model_validate(link.ingredient)
        out.allergy_match = matches_allergy(link.ingredient, user.allergies)
        ingredients.append(out)
    return ProductOut(id=product.id, name=product.name, brand=product.brand, category=product.category,
                      source=product.source, ingredients=ingredients, has_ingredients=bool(ingredients))


def shelf_entry_out(entry: UserProduct, user: User) -> ShelfEntryOut:
    expires = None
    if entry.opened_on and entry.expiry_months:
        expires = add_months(entry.opened_on, entry.expiry_months)
    return ShelfEntryOut(
        id=entry.id, status=entry.status, opened_on=entry.opened_on, expiry_months=entry.expiry_months,
        expires_on=expires, started_on=entry.started_on, stopped_on=entry.stopped_on,
        is_patch_test=entry.is_patch_test, product=product_out(entry.product, user),
    )
