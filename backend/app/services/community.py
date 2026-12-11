"""The shared Punica catalog: what users add becomes searchable for everyone.

Rules that protect other people's data:
- the demo label (used when no AI key is set) is never shared;
- a shared product that already has ingredients is never overwritten, only suggested against;
- who added a product is stored but never sent to the app.
"""

import re
import unicodedata

from rapidfuzz import fuzz
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Ingredient, Product, ProductSuggestion, User
from app.services.ai.mock import SAMPLE_LABEL
from app.services.catalog import set_ingredients
from app.services.ingredient_normalizer import build_lookup, normalize

LOCAL_SOURCES = ("manual", "label_scan", "starter")
MATCH_THRESHOLD = 82
SEARCH_LIMIT = 12
SAMPLE_SIMILARITY = 0.8
_INDIAN_TIMEZONES = {"Asia/Kolkata", "Asia/Calcutta"}


def words(text: str) -> list[str]:
    """Lower-case words without accents: "Sébium H2O" -> ["sebium", "h2o"]."""
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z0-9]+", plain.replace("'", ""))


def identity(brand: str | None, name: str) -> str:
    """The same product typed differently ("Aha Glow" / "ahaglow") gets the same key."""
    brand_key, name_key = "".join(words(brand or "")), "".join(words(name))
    return name_key if brand_key and name_key.startswith(brand_key) else brand_key + name_key


def visible_to(user_id: int):
    return or_(Product.shared.is_(True), Product.contributed_by == user_id)


def match_score(query: str, product: Product) -> float:
    """0-100. Handles missing spaces, word order, a missing word and small typos."""
    tokens = words(query)
    if not tokens:
        return 0.0
    target_words = words(f"{product.brand or ''} {product.name}")
    squashed = "".join(target_words)
    joined = "".join(tokens)
    if joined in squashed:
        return 100.0

    def best(token: str) -> float:
        if token in squashed:
            return 100.0
        if len(token) < 4:
            return 0.0  # short words only count when they really appear
        return max((fuzz.ratio(token, word) for word in target_words), default=0.0)

    by_word = sum(best(t) for t in tokens) / len(tokens)
    by_run = fuzz.partial_ratio(joined, squashed) if len(joined) >= 5 else 0.0
    return max(by_word, by_run)


def search(db: Session, user: User, query: str, sources: tuple[str, ...] = LOCAL_SOURCES) -> list[Product]:
    """Best matches first; among equally good ones, the ones more people use."""
    candidates = db.scalars(select(Product).where(visible_to(user.id), Product.source.in_(sources)))
    scored = [(match_score(query, p), p) for p in candidates]
    ranked = sorted(
        ((s, p) for s, p in scored if s >= MATCH_THRESHOLD),
        key=lambda pair: (-round(pair[0] / 5), -pair[1].times_added, pair[1].name),
    )
    return [p for _, p in ranked[:SEARCH_LIMIT]]


def parsed_names(db: Session, text: str) -> set[str]:
    known = db.scalars(select(Ingredient)).all()
    lookup = build_lookup((i.inci_name, i.aliases) for i in known)
    return {parsed.name for parsed in normalize(text, lookup)}


def is_sample_label(db: Session, text: str) -> bool:
    ours, sample = parsed_names(db, text), parsed_names(db, SAMPLE_LABEL)
    return bool(ours) and len(ours & sample) / len(ours | sample) >= SAMPLE_SIMILARITY


def _find_shared(db: Session, brand: str | None, name: str, barcode: str | None) -> Product | None:
    shared = select(Product).where(Product.shared.is_(True))
    if barcode:
        found = db.scalar(shared.where(or_(Product.barcode == barcode, Product.external_id == barcode)).limit(1))
        if found:
            return found
    key = identity(brand, name)
    return next((p for p in db.scalars(shared) if identity(p.brand, p.name) == key), None)


def suggest(db: Session, user: User, product: Product, text: str, note: str | None = None) -> None:
    db.add(ProductSuggestion(product_id=product.id, user_id=user.id, ingredients_text=text, note=note))


def add_ingredients(db: Session, user: User, product: Product, text: str, source: str) -> None:
    """Fill a product that has none yet."""
    set_ingredients(db, product, text)
    product.source, product.contributed_by = source, user.id


def contribute(db: Session, user: User, *, name: str, brand: str | None, category: str, source: str,
               ingredients_text: str, barcode: str | None) -> Product:
    """Save a typed or scanned product, reusing the shared one when it is the same thing."""
    text = ingredients_text.strip()
    sample = bool(text) and is_sample_label(db, text)
    existing = None if sample else _find_shared(db, brand, name, barcode)

    if existing is not None:
        if barcode and not existing.barcode:
            existing.barcode = barcode
        if not existing.ingredient_links:
            if text:
                add_ingredients(db, user, existing, text, source)
            return existing
        if not text or parsed_names(db, text) == {link.ingredient.inci_name for link in existing.ingredient_links}:
            return existing
        # Their label differs (a reformulation, or a mistake on one side): keep their own copy
        # so their patterns use their label, and record the difference.
        suggest(db, user, existing, text, "Differs from the label a user typed")

    product = Product(
        name=name, brand=brand, category=category, source=source, contributed_by=user.id, barcode=barcode,
        shared=existing is None and not sample, country="IN" if user.timezone in _INDIAN_TIMEZONES else None,
    )
    db.add(product)
    if text:
        set_ingredients(db, product, text)
    return product
