"""Ingredient conflict checks driven by data/compatibility_rules.json."""

import json
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from functools import lru_cache
from itertools import combinations

from app.config import DATA_DIR
from app.models import Product

SEVERITY_ORDER = ["caution", "medium", "high"]
RINSE_OFF_CATEGORIES = {"cleanser"}


@dataclass(frozen=True)
class ShelfItem:
    product_id: int
    name: str
    category: str
    classes: frozenset[str]

    @classmethod
    def from_product(cls, product: Product) -> "ShelfItem":
        classes = frozenset(c for link in product.ingredient_links for c in link.ingredient.classes)
        return cls(product.id, product.name, product.category, classes)


@dataclass(frozen=True)
class Conflict:
    rule_id: str
    severity: str
    title: str
    explanation: str
    suggestion: str
    slot: str  # "am", "pm" or "shelf"
    product_ids: list[int]
    product_names: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


@lru_cache
def load_rules() -> dict:
    return json.loads((DATA_DIR / "compatibility_rules.json").read_text(encoding="utf-8"))


def _soften(severity: str) -> str:
    return SEVERITY_ORDER[max(0, SEVERITY_ORDER.index(severity) - 1)]


def _conflict(rule: dict, slot: str, items: Sequence[ShelfItem], severity: str) -> Conflict:
    return Conflict(rule["id"], severity, rule["title"], rule["explanation"], rule["suggestion"],
                    slot, [i.product_id for i in items], [i.name for i in items])


def check_slot(items: Iterable[ShelfItem], slot: str) -> list[Conflict]:
    """Conflicts between *different* products used together.

    A single product that combines actives was formulated that way, so it is not flagged.
    """
    rules = load_rules()
    unique = list({item.product_id: item for item in items}.values())
    found: list[Conflict] = []

    for first, second in combinations(unique, 2):
        for rule in rules["pair_rules"]:
            a, b = rule["a"], rule["b"]
            if (a in first.classes and b in second.classes) or (b in first.classes and a in second.classes):
                severity = rule["severity"]
                if {first.category, second.category} & RINSE_OFF_CATEGORIES:
                    severity = _soften(severity)  # it washes off
                found.append(_conflict(rule, slot, [first, second], severity))

    for rule in rules["slot_rules"]:
        for item in unique:
            if slot == rule["slot"] and rule["class"] in item.classes:
                found.append(_conflict(rule, slot, [item], rule["severity"]))

    return sorted(found, key=lambda c: -SEVERITY_ORDER.index(c.severity))


def check_day(am: Iterable[ShelfItem], pm: Iterable[ShelfItem]) -> list[Conflict]:
    return check_slot(am, "am") + check_slot(pm, "pm")


def check_shelf(items: Iterable[ShelfItem]) -> list[Conflict]:
    """Pairs that would clash *if* used in the same routine."""
    return check_slot(items, "shelf")
