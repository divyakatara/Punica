from typing import Annotated

from fastapi import APIRouter, File, Path, Query, UploadFile
from sqlalchemy import or_, select

from app.deps import CurrentUser, DbSession
from app.errors import ApiError
from app.models import Ingredient, Product
from app.schemas.products import (
    BarcodeOut, IngredientOut, IngredientsIn, LabelScanOut, ManualProductIn, ProductOut, SearchOut, SuggestionIn)
from app.services import community, openbeautyfacts
from app.services.ai import AIError, get_provider
from app.services.ingredient_normalizer import build_lookup, label_name, normalize
from app.services.community import visible_to
from app.services.dislikes import matches_dislike
from app.services.products import product_out

router = APIRouter(prefix="/products", tags=["products"])

MAX_IMAGE_BYTES = 5 * 1024 * 1024


def sniff_image(data: bytes) -> str | None:
    """Trust the file's own bytes, not the declared content type."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def _visible_product(db: DbSession, user_id: int, product_id: int) -> Product:
    product = db.scalar(select(Product).where(Product.id == product_id, visible_to(user_id)))
    if product is None:
        raise ApiError(404, "not_found", "We couldn't find that product.")
    return product


@router.get("/search", response_model=SearchOut)
def search_products(user: CurrentUser, db: DbSession, q: Annotated[str, Query(min_length=2, max_length=120)],
                    local_only: bool = False):
    """The Punica catalog first, then Open Beauty Facts.

    `local_only` is for search-as-you-type: the public database is only asked on a real search.
    """
    local = community.search(db, user, q)
    status, message, wider = "ok", None, []
    if not local_only:
        try:
            wider = openbeautyfacts.search(db, q)
        except openbeautyfacts.SearchUnavailable:
            db.rollback()
            status = "unavailable"
            message = "The wider product database isn't responding, so these are from Punica's own catalog."
            local = community.search(db, user, q)
            wider = community.search(db, user, q, sources=("openbeautyfacts",))
    seen = {community.identity(p.brand, p.name) for p in local}
    results = local + [p for p in wider if community.identity(p.brand, p.name) not in seen]
    return SearchOut(status=status, message=message, results=[product_out(p, user) for p in results])


@router.get("/barcode/{code}", response_model=BarcodeOut)
def find_by_barcode(code: Annotated[str, Path(pattern=r"^[0-9]{8,14}$")], user: CurrentUser, db: DbSession):
    product = db.scalar(select(Product).where(
        visible_to(user.id), or_(Product.barcode == code, Product.external_id == code)).limit(1))
    if product is None:
        try:
            product = openbeautyfacts.lookup_barcode(db, code)
        except openbeautyfacts.SearchUnavailable:
            return BarcodeOut(status="unavailable")
    if product is None:
        return BarcodeOut(status="not_found")
    return BarcodeOut(status="found", product=product_out(product, user))


@router.post("/manual", response_model=ProductOut, status_code=201)
def create_product(body: ManualProductIn, user: CurrentUser, db: DbSession):
    product = community.contribute(
        db, user, name=body.name, brand=body.brand or None, category=body.category, source=body.source,
        ingredients_text=body.ingredients_text, barcode=body.barcode)
    db.commit()
    return product_out(product, user)


@router.post("/{product_id}/ingredients", response_model=ProductOut)
def add_missing_ingredients(product_id: int, body: IngredientsIn, user: CurrentUser, db: DbSession):
    """Fill in a product that has no ingredient list yet, for everyone."""
    product = _visible_product(db, user.id, product_id)
    if product.ingredient_links:
        raise ApiError(409, "has_ingredients", "This product already has ingredients. You can suggest a correction.")
    if community.is_sample_label(db, body.ingredients_text):
        raise ApiError(422, "sample_text", "That's the demo sample, not your label. Please type what's printed.")
    community.add_ingredients(db, user, product, body.ingredients_text, body.source)
    db.commit()
    return product_out(product, user)


@router.post("/{product_id}/suggestions", status_code=201)
def suggest_correction(product_id: int, body: SuggestionIn, user: CurrentUser, db: DbSession):
    community.suggest(db, user, _visible_product(db, user.id, product_id), body.ingredients_text, body.note)
    db.commit()
    return {"status": "received"}


@router.post("/label-scan", response_model=LabelScanOut)
def scan_label(user: CurrentUser, db: DbSession, image: Annotated[UploadFile, File()]):
    """Read a label photo. The image is held only for this request and never stored."""
    try:
        data = image.file.read(MAX_IMAGE_BYTES + 1)
    finally:
        image.file.close()
    if len(data) > MAX_IMAGE_BYTES:
        raise ApiError(413, "image_too_large", "Please use a photo under 5 MB.")
    media_type = sniff_image(data)
    if media_type is None:
        raise ApiError(415, "unsupported_image", "Please upload a JPEG, PNG or WebP photo.")

    try:
        provider = get_provider()
        text = provider.extract_ingredients(data, media_type)[:6000]
    except AIError as error:
        raise ApiError(502, "ai_unavailable", str(error)) from error

    known = {i.inci_name: i for i in db.scalars(select(Ingredient))}
    lookup = build_lookup((i.inci_name, i.aliases) for i in known.values())
    preview = []
    for parsed in normalize(text, lookup):
        row = known.get(parsed.name)
        if row:
            out = IngredientOut.model_validate(row)
            out.allergy_match = matches_dislike(row, user.allergies)
        else:
            out = IngredientOut(inci_name=parsed.name, display_name=label_name(parsed), classes=[],
                                comedogenic_rating=None, notes=None)
        preview.append(out)
    return LabelScanOut(extracted_text=text, ingredients=preview, provider=provider.name,
                        is_sample=provider.is_mock)
