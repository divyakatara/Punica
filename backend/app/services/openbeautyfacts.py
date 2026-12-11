"""Product search through Open Beauty Facts, cached in our own database."""

import logging
from datetime import UTC, timedelta

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Product, ProductSearchCache
from app.models.common import utcnow
from app.services.catalog import set_ingredients

logger = logging.getLogger("punica")

SEARCH_URL = "https://world.openbeautyfacts.org/cgi/search.pl"
PRODUCT_URL = "https://world.openbeautyfacts.org/api/v2/product/{code}.json"
FIELDS = "code,product_name,brands,ingredients_text,ingredients_text_en,categories_tags"
USER_AGENT = "Punica/0.1 (skincare tracker)"
TIMEOUT_SECONDS = 6.0
CACHE_FOR = timedelta(days=7)
PAGE_SIZE = 15

# First match wins, so more specific words come first.
CATEGORY_KEYWORDS = [
    ("sunscreen", ("sunscreen", "sun-", "solaire", "spf")),
    ("cleanser", ("cleanser", "cleansing", "face-wash", "nettoyant", "micellar", "soap")),
    ("eye_cream", ("eye",)),
    ("serum", ("serum", "sérum")),
    ("toner", ("toner", "tonique")),
    ("essence", ("essence",)),
    ("mask", ("mask", "masque")),
    ("face_oil", ("face-oil", "facial-oil", "huile-visage")),
    ("moisturiser", ("moisturi", "cream", "crème", "hydratant", "lotion")),
]


class SearchUnavailable(Exception):
    pass


def guess_category(text: str) -> str:
    text = text.lower().replace(" ", "-")
    for category, words in CATEGORY_KEYWORDS:
        if any(word in text for word in words):
            return category
    return "other"


def fetch(query: str) -> list[dict]:
    params = {
        "search_terms": query, "search_simple": 1, "action": "process", "json": 1, "page_size": PAGE_SIZE,
        "fields": FIELDS,
    }
    try:
        response = httpx.get(SEARCH_URL, params=params, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        return response.json().get("products", [])
    except (httpx.HTTPError, ValueError) as error:
        logger.warning("Open Beauty Facts search failed: %s", type(error).__name__)
        raise SearchUnavailable from error


def _upsert(db: Session, item: dict) -> Product | None:
    code, name = str(item.get("code") or "").strip(), (item.get("product_name") or "").strip()
    if not code or not name:
        return None
    # By barcode alone: a user filling in missing ingredients changes the row's source.
    product = db.scalar(select(Product).where(Product.external_id == code[:80]).limit(1))
    if product is None:
        product = Product(source="openbeautyfacts", external_id=code[:80], shared=True)
        db.add(product)
    product.name = name[:200]
    product.brand = (item.get("brands") or "").split(",")[0].strip()[:120] or None
    product.category = guess_category(" ".join([*(item.get("categories_tags") or []), name]))
    text = item.get("ingredients_text_en") or item.get("ingredients_text") or ""
    if text and not product.ingredient_links:
        set_ingredients(db, product, text[:6000])
    db.flush()
    return product


def search(db: Session, query: str) -> list[Product]:
    """Return matching products, from the cache when fresh. Raises SearchUnavailable."""
    key = " ".join(query.lower().split())[:120]
    cached = db.get(ProductSearchCache, key)
    # SQLite returns naive datetimes; they were stored as UTC.
    if cached and utcnow() - cached.fetched_at.replace(tzinfo=UTC) < CACHE_FOR:
        found = {p.id: p for p in db.scalars(select(Product).where(Product.id.in_(cached.product_ids)))}
        return [found[i] for i in cached.product_ids if i in found]

    products = [p for item in fetch(key) if (p := _upsert(db, item))]
    products = list({p.id: p for p in products}.values())
    if cached is None:
        cached = ProductSearchCache(query=key)
        db.add(cached)
    cached.product_ids, cached.fetched_at = [p.id for p in products], utcnow()
    db.commit()
    return products


def fetch_barcode(code: str) -> dict | None:
    """One product by barcode, or None if Open Beauty Facts doesn't know it."""
    try:
        response = httpx.get(PRODUCT_URL.format(code=code), params={"fields": FIELDS},
                             headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT_SECONDS)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        payload = response.json()
    except (httpx.HTTPError, ValueError) as error:
        logger.warning("Open Beauty Facts barcode lookup failed: %s", type(error).__name__)
        raise SearchUnavailable from error
    if payload.get("status") != 1:
        return None
    return {**(payload.get("product") or {}), "code": code}


def lookup_barcode(db: Session, code: str) -> Product | None:
    item = fetch_barcode(code)
    product = _upsert(db, item) if item else None
    if product:
        product.barcode = code
        db.commit()
    return product
