"""Turn a history into daily exposure vectors (1 exposed, 0 not, NaN unknown)."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta

import numpy as np

from app.services.triggers.types import DayRecord, FactorRef, History

LAGS = (1, 2, 3, 0)  # 0 = any of the previous three days

# Classes that describe formulation chemistry rather than anything a person could act on.
IGNORED_CLASSES = {"solvent", "ph_adjuster", "chelator", "texture", "emulsifier"}
IGNORED_INGREDIENTS = {"water"}
# Preferred names when several factors share one history.
NOTABLE_CLASSES = (
    "fragrance", "essential_oil", "drying_alcohol", "comedogenic", "retinoid", "aha", "bha",
    "vitamin_c", "benzoyl_peroxide", "sulfate", "fragrance_allergen", "paraben", "plant_oil",
    "sunscreen_filter",
)
CLASS_NAMES = {"aha": "AHAs", "bha": "BHA", "pha": "PHA", "sunscreen_filter": "UV filters",
               "plant_oil": "plant oils", "essential_oil": "essential oils", "retinoid": "retinoids",
               "comedogenic": "pore-clogging ingredients", "drying_alcohol": "drying alcohols"}
FOOD_TAGS = ("dairy", "sugar", "spicy", "fried", "caffeine")
ENVIRONMENT = {"pool": "pool time", "travel": "travel", "heavy_sun": "heavy sun", "dust": "dust",
               "new_pillowcase": "a new pillowcase", "makeup": "wearing makeup"}
HIGH_HUMIDITY, HIGH_UV, POOR_AQI = 70, 6, 100


def _flag(value, test: Callable) -> float:
    return np.nan if value is None else float(test(value))


def _weather(key: str, test: Callable) -> Callable[[DayRecord], float]:
    return lambda d: _flag((d.weather or {}).get(key), test)


def _phase(phase: str) -> Callable[[DayRecord], float]:
    return lambda d: np.nan if d.cycle_phase in (None, "unknown") else float(d.cycle_phase == phase)


LIFESTYLE: list[tuple[str, str, Callable[[DayRecord], float]]] = [
    ("stress_high", "high stress", lambda d: _flag(d.stress, lambda v: v >= 4)),
    ("short_sleep", "sleeping under 6 hours", lambda d: _flag(d.sleep_hours, lambda v: v < 6)),
    ("alcohol", "drinking alcohol", lambda d: _flag(d.alcohol, bool)),
    *[(f"food:{tag}", f"eating {tag}" if tag != "caffeine" else "having caffeine",
       lambda d, t=tag: _flag(d.food_tags, lambda v: t in v)) for tag in FOOD_TAGS],
    *[(f"env:{key}", label, lambda d, k=key: _flag(d.environment, lambda v: k in v))
      for key, label in ENVIRONMENT.items()],
    ("cycle:menstrual", "your period", _phase("menstrual")),
    ("cycle:ovulation", "ovulation", _phase("ovulation")),
    ("cycle:luteal", "your luteal phase", _phase("luteal")),
    ("weather:humid", "humid weather", _weather("humidity", lambda v: v >= HIGH_HUMIDITY)),
    ("weather:high_uv", "high UV", _weather("uv_index", lambda v: v >= HIGH_UV)),
    ("weather:poor_air", "poor air quality", _weather("us_aqi", lambda v: v > POOR_AQI)),
]


@dataclass
class FactorSeries:
    """One distinct exposure history and every factor that shares it."""

    factors: list[FactorRef]  # best name first
    values: np.ndarray  # same-day exposure, one value per calendar day


def calendar(history: History) -> list[DayRecord | None]:
    """The history as consecutive days, with None for days that have no data."""
    if not history.days:
        return []
    by_date = {d.date: d for d in history.days}
    first, last = min(by_date), max(by_date)
    return [by_date.get(first + timedelta(days=i)) for i in range((last - first).days + 1)]


def _name_rank(factor: FactorRef, classes_of: dict[str, tuple[str, ...]]) -> tuple[int, int, str]:
    """Lower is better: product, then a notable class, then an ingredient, then other classes."""
    notable = {c: i for i, c in enumerate(NOTABLE_CLASSES)}
    if factor.type == "product":
        return (0, 0, factor.label)
    if factor.type == "class" and factor.key in notable:
        return (1, notable[factor.key], factor.label)
    if factor.type == "ingredient":
        best = min((notable.get(c, 99) for c in classes_of.get(factor.key, ())), default=99)
        return (2, best, factor.label)
    return (3, 0, factor.label)


def product_series(history: History, days: list[DayRecord | None]) -> list[FactorSeries]:
    """Products, ingredients and classes, merged where their histories are identical."""
    members: dict[FactorRef, set[int]] = {}
    classes_of: dict[str, tuple[str, ...]] = {}
    for product in history.products.values():
        members.setdefault(FactorRef("product", str(product.id), product.name), set()).add(product.id)
        for ingredient in product.ingredients:
            if ingredient.inci_name in IGNORED_INGREDIENTS:
                continue
            classes_of[ingredient.inci_name] = ingredient.classes
            ref = FactorRef("ingredient", ingredient.inci_name, ingredient.display_name)
            members.setdefault(ref, set()).add(product.id)
            for cls in set(ingredient.classes) - IGNORED_CLASSES:
                label = CLASS_NAMES.get(cls, cls.replace("_", " "))
                members.setdefault(FactorRef("class", cls, label), set()).add(product.id)

    groups: dict[bytes, tuple[np.ndarray, list[FactorRef]]] = {}
    for ref, product_ids in members.items():
        values = np.array([
            np.nan if d is None or d.products is None else float(bool(d.products & product_ids))
            for d in days
        ])
        key = np.nan_to_num(values, nan=-1).astype(np.int8).tobytes()
        groups.setdefault(key, (values, []))[1].append(ref)

    return [FactorSeries(sorted(refs, key=lambda r: _name_rank(r, classes_of)), values)
            for values, refs in groups.values()]


def lifestyle_series(days: list[DayRecord | None]) -> list[FactorSeries]:
    return [
        FactorSeries([FactorRef("lifestyle", key, label)],
                     np.array([np.nan if d is None else extract(d) for d in days]))
        for key, label, extract in LIFESTYLE
    ]


def lagged(values: np.ndarray, lag: int) -> np.ndarray:
    """Exposure `lag` days before each day. Lag 0 means any of the previous three days."""
    shifted = []
    for k in (lag,) if lag else (1, 2, 3):
        column = np.full(len(values), np.nan)
        column[k:] = values[:-k]
        shifted.append(column)
    if lag:
        return shifted[0]
    window = np.vstack(shifted)
    exposed = np.any(window == 1, axis=0)
    # "Not exposed" needs at least two of the three days to be known.
    enough = np.sum(~np.isnan(window), axis=0) >= 2
    return np.where(exposed, 1.0, np.where(enough, 0.0, np.nan))
