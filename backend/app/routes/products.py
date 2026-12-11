from typing import Annotated

from fastapi import APIRouter, File, Query, UploadFile
from sqlalchemy import or_, select

from app.deps import CurrentUser, DbSession
from app.errors import ApiError
from app.models import Ingredient, Product
from app.schemas.products import IngredientOut, LabelScanOut, ManualProductIn, ProductOut, SearchOut
from app.services import openbeautyfacts
from app.services.ai import AIError, get_provider
from app.services.catalog import set_ingredients
from app.services.ingredient_normalizer import build_lookup, label_name, normalize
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


@router.get("/search", response_model=SearchOut)
def search_products(user: CurrentUser, db: DbSession, q: Annotated[str, Query(min_length=2, max_length=120)]):
    try:
        products = openbeautyfacts.search(db, q)
    except openbeautyfacts.SearchUnavailable:
        db.rollback()
        # Fall back to anything we already know about.
        pattern = f"%{q.strip()}%"
        products = db.scalars(
            select(Product)
            .where(Product.created_by_user_id.is_(None), or_(Product.name.ilike(pattern), Product.brand.ilike(pattern)))
            .limit(15)
        ).all()
        return SearchOut(
            status="unavailable",
            message="Product search is unavailable right now. You can type the product in instead.",
            results=[product_out(p, user) for p in products],
        )
    return SearchOut(status="ok", results=[product_out(p, user) for p in products])


@router.post("/manual", response_model=ProductOut, status_code=201)
def create_product(body: ManualProductIn, user: CurrentUser, db: DbSession):
    product = Product(name=body.name, brand=body.brand or None, category=body.category,
                      source=body.source, created_by_user_id=user.id)
    db.add(product)
    if body.ingredients_text.strip():
        set_ingredients(db, product, body.ingredients_text)
    db.commit()
    return product_out(product, user)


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
