"""Turn raw label text into canonical ingredient names.

Matching order for each item: exact name or alias (trying the parenthetical and
slash-separated variants too), then a cautious fuzzy match for typos and OCR slips.
"""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from rapidfuzz import process
from rapidfuzz.distance import Levenshtein

FUZZY_MIN_LENGTH = 8
FUZZY_MIN_SIMILARITY = 0.83
MAX_NAME_LENGTH = 100
MAX_ITEMS = 120

# Real labels often carry marketing text before the header, so cut everything up to it.
_HEADER = re.compile(r"^.*?\b(?:ingredients?|ingr[ée]dients?|inci|composition)\s*[:\-]\s*", re.I | re.S)
_BATCH_CODE = re.compile(r"\(?\s*code\s+f\.?i\.?l\.?[^)]*\)?", re.I)
_MAY_CONTAIN = re.compile(r"\[?\s*(?:may contain|\+/-)\s*:?", re.I)
_PERCENT = re.compile(r"\(?\s*[<>≤≥]?\s*\d+(?:[.,]\d+)?\s*%\s*\)?")
_PARENS = re.compile(r"[(\[]([^()\[\]]*)[)\]]")
_SEPARATORS = re.compile(r"[;•·●|]|\s[–—]\s")


@dataclass(frozen=True)
class ParsedIngredient:
    name: str  # canonical INCI name when matched, otherwise the cleaned label text
    raw: str
    matched: bool


def clean(text: str) -> str:
    text = _PERCENT.sub(" ", text.lower())
    text = re.sub(r"[*†‡_\"]", " ", text)
    return re.sub(r"\s+", " ", text).strip(" .:-")


def split_label(text: str) -> list[str]:
    """Split on separators, but not inside brackets or between digits (e.g. 1,2-hexanediol)."""
    text = _HEADER.sub("", text.strip(), count=1)
    text = _BATCH_CODE.sub(" ", text)
    text = _MAY_CONTAIN.sub(",", text)
    text = _SEPARATORS.sub(",", text)
    # Labels wrap mid-name; treat newlines as separators only when there are no commas.
    text = text.replace("\r", "")
    text = text.replace("\n", " " if "," in text else ",")

    items, current, depth = [], "", 0
    for index, char in enumerate(text):
        if char in "([":
            depth += 1
        elif char in ")]":
            depth = max(0, depth - 1)
        between_digits = (
            0 < index < len(text) - 1 and text[index - 1].isdigit() and text[index + 1].isdigit()
        )
        if char == "," and depth == 0 and not between_digits:
            items.append(current)
            current = ""
        else:
            current += char
    items.append(current)
    return [item.strip() for item in items if item.strip()]


def _variants(item: str) -> list[str]:
    """Spellings to try, most specific first."""
    whole = clean(item)
    bare = clean(_PARENS.sub(" ", item))
    inside = [clean(part) for part in _PARENS.findall(item)]
    slashed = [clean(part) for source in (bare, *inside) for part in source.split("/")]
    return [v for v in dict.fromkeys([whole, bare, *inside, *slashed]) if v]


def build_lookup(ingredients: Iterable[tuple[str, Iterable[str]]]) -> dict[str, str]:
    """Map every INCI name and alias to its INCI name."""
    lookup: dict[str, str] = {}
    pairs = list(ingredients)
    for inci, aliases in pairs:
        for alias in aliases:
            lookup[clean(alias)] = inci
    for inci, _ in pairs:  # canonical names win over another entry's alias
        lookup[clean(inci)] = inci
    return lookup


def _fuzzy(name: str, lookup: Mapping[str, str]) -> str | None:
    if len(name) < FUZZY_MIN_LENGTH:
        return None
    digits = re.findall(r"\d+", name)
    for candidate, score, _ in process.extract(
        name, lookup.keys(), scorer=Levenshtein.normalized_similarity,
        score_cutoff=FUZZY_MIN_SIMILARITY, limit=3,
    ):
        # Different numbers or first letters usually mean a different substance.
        if candidate[0] == name[0] and re.findall(r"\d+", candidate) == digits:
            return lookup[candidate]
    return None


def match(item: str, lookup: Mapping[str, str]) -> ParsedIngredient | None:
    variants = _variants(item)
    if not variants:
        return None
    for variant in variants:
        if variant in lookup:
            return ParsedIngredient(lookup[variant], item, True)
    bare = clean(_PARENS.sub(" ", item)) or variants[0]
    if found := _fuzzy(bare, lookup):
        return ParsedIngredient(found, item, True)
    # Unknown, but keep it if it plausibly is an ingredient.
    if len(bare) < 2 or len(bare) > MAX_NAME_LENGTH or not re.search(r"[a-z]", bare):
        return None
    return ParsedIngredient(bare, item, False)


def label_name(parsed: ParsedIngredient) -> str:
    """Display name for an unknown ingredient, keeping the label's "(common name)"."""
    return " ".join(_PERCENT.sub(" ", parsed.raw).split()).strip(" .*:-").title()[:200]


def normalize(text: str, lookup: Mapping[str, str]) -> list[ParsedIngredient]:
    """Parse label text, keeping label order and dropping repeats."""
    results: dict[str, ParsedIngredient] = {}
    for item in split_label(text):
        if parsed := match(item, lookup):
            results.setdefault(parsed.name, parsed)
    return list(results.values())[:MAX_ITEMS]
