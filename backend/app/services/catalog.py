"""Ingredient and product records."""

import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import DATA_DIR
from app.models import Ingredient, Product, ProductIngredient
from app.services.ingredient_normalizer import build_lookup, label_name, normalize

SEED_FILE = DATA_DIR / "ingredients_seed.json"


def load_seed() -> list[dict]:
    return json.loads(SEED_FILE.read_text(encoding="utf-8"))


def seed_ingredients(db: Session) -> int:
    """Insert or refresh the curated ingredients. Safe to run repeatedly."""
    existing = {i.inci_name: i for i in db.scalars(select(Ingredient))}
    added = 0
    for entry in load_seed():
        row = existing.get(entry["inci_name"])
        if row is None:
            db.add(Ingredient(**entry))
            added += 1
        else:
            for field, value in entry.items():
                setattr(row, field, value)
    db.commit()
    return added


def set_ingredients(db: Session, product: Product, text: str) -> list[str]:
    """Normalise label text onto a product. Returns the names that were not recognised."""
    known = db.scalars(select(Ingredient)).all()
    by_name = {i.inci_name: i for i in known}
    lookup = build_lookup((i.inci_name, i.aliases) for i in known)

    links, unknown = [], []
    for position, parsed in enumerate(normalize(text, lookup)):
        ingredient = by_name.get(parsed.name)
        if ingredient is None:
            ingredient = Ingredient(inci_name=parsed.name, display_name=label_name(parsed),
                                    aliases=[], classes=[])
            db.add(ingredient)
            by_name[parsed.name] = ingredient
        if not ingredient.classes:
            unknown.append(ingredient.display_name)
        links.append(ProductIngredient(ingredient=ingredient, position=position))
    product.ingredient_links = links
    return unknown
