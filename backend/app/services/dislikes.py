"""Does an ingredient match something the user's skin dislikes?

Built-in choices map to ingredient classes or name fragments. Anything typed by the user is run
through the ingredient normaliser: a known class or ingredient is matched like a built-in one,
and anything else is looked for, ignoring case, in the ingredient's names.
"""

from dataclasses import dataclass
from functools import lru_cache

from app.services.catalog import load_seed
from app.services.ingredient_normalizer import build_lookup, clean, match

MIN_TEXT_LENGTH = 3


@dataclass(frozen=True)
class Rule:
    classes: tuple[str, ...] = ()
    inci: str | None = None  # one specific ingredient
    fragments: tuple[str, ...] = ()  # substrings of any of its names

    def matches(self, ingredient) -> bool:
        if set(self.classes) & set(ingredient.classes) or ingredient.inci_name == self.inci:
            return True
        names = [ingredient.inci_name, ingredient.display_name, *ingredient.aliases]
        return any(fragment in name.lower() for fragment in self.fragments for name in names)


def _classes(*classes: str) -> Rule:
    return Rule(classes=classes)


BUILT_IN: dict[str, Rule] = {
    "fragrance": _classes("fragrance", "fragrance_allergen"),
    "essential_oil": _classes("essential_oil"),
    "paraben": _classes("paraben"),
    "sulfate": _classes("sulfate"),
    "drying_alcohol": _classes("drying_alcohol"),
    "silicone": _classes("silicone"),
    "retinoid": _classes("retinoid"),
    "aha": _classes("aha"),
    "bha": _classes("bha"),
    "benzoyl_peroxide": _classes("benzoyl_peroxide"),
    "vitamin_c": _classes("vitamin_c", "vitamin_c_derivative"),
    "niacinamide": _classes("niacinamide"),
    "chemical_filter": _classes("chemical_filter"),
    "lanolin": Rule(fragments=("lanolin",)),
    "mineral_oil": Rule(fragments=("mineral oil", "paraffinum liquidum")),
    "coconut_oil": Rule(fragments=("cocos nucifera oil", "coconut oil")),
    "nut_oil": Rule(fragments=(
        "prunus amygdalus", "prunus dulcis", "almond oil", "argania spinosa", "argan oil", "juglans",
        "corylus", "macadamia", "arachis hypogaea", "peanut oil", "anacardium", "pistacia", "bertholletia")),
    "none": Rule(),  # "Nothing I know of"
}

# Words people type for a whole family of ingredients.
_WORDS = {"perfume": "fragrance", "silicones": "silicone", "alcohol": "drying_alcohol",
          "sulphate": "sulfate", "sulphates": "sulfate", "retinoids": "retinoid"}


@lru_cache
def _lookup() -> dict[str, str]:
    return build_lookup((entry["inci_name"], entry["aliases"]) for entry in load_seed())


@lru_cache(maxsize=2048)
def rule_for(term: str) -> Rule:
    key = term.strip().lower()
    if key in BUILT_IN:
        return BUILT_IN[key]
    text = clean(key)
    for candidate in (_WORDS.get(text, text), text.rstrip("s")):
        name = candidate.replace(" ", "_")
        if name in BUILT_IN and name != "none":
            return BUILT_IN[name]
    if len(text) < MIN_TEXT_LENGTH:
        return Rule()
    parsed = match(text, _lookup())
    if parsed and parsed.matched:
        return Rule(inci=parsed.name, fragments=(text,))
    return Rule(fragments=(text,))


def matches_dislike(ingredient, dislikes: list[str]) -> bool:
    return any(rule_for(term).matches(ingredient) for term in dislikes)
