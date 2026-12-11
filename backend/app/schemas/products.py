import datetime as dt
from typing import Annotated, Literal

from pydantic import Field, StringConstraints

from app.schemas.common import Out, ShortText, Strict

Category = Literal["cleanser", "toner", "essence", "serum", "treatment", "eye_cream", "moisturiser",
                   "face_oil", "sunscreen", "mask", "other"]
Status = Literal["active", "paused", "finished"]
Barcode = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[0-9]{8,14}$")]


class IngredientOut(Out):
    inci_name: str
    display_name: str
    classes: list[str]
    comedogenic_rating: int | None
    notes: str | None
    allergy_match: bool = False


class ProductOut(Out):
    id: int
    name: str
    brand: str | None
    category: str
    source: str
    ingredients: list[IngredientOut]
    has_ingredients: bool
    community: bool = False  # added by a user, not verified


class ShelfEntryOut(Out):
    id: int
    status: str
    opened_on: dt.date | None
    expiry_months: int | None
    expires_on: dt.date | None
    started_on: dt.date | None
    stopped_on: dt.date | None
    is_patch_test: bool
    product: ProductOut


class ShelfAddIn(Strict):
    product_id: int
    opened_on: dt.date | None = None
    expiry_months: int | None = Field(default=None, ge=1, le=60)
    patch_test: bool = False


class ShelfUpdateIn(Strict):
    """Partial update: only the fields that are sent change."""

    status: Status | None = None
    opened_on: dt.date | None = None
    expiry_months: int | None = Field(default=None, ge=1, le=60)
    is_patch_test: bool | None = None


class ManualProductIn(Strict):
    name: ShortText = Field(min_length=1)
    brand: ShortText | None = None
    category: Category = "other"
    ingredients_text: str = Field(default="", max_length=6000)
    source: Literal["manual", "label_scan"] = "manual"
    barcode: Barcode | None = None


class SearchOut(Out):
    status: Literal["ok", "unavailable"]
    message: str | None = None
    results: list[ProductOut]


class LabelScanOut(Out):
    """A preview for the user to check. Nothing is saved yet."""

    extracted_text: str
    ingredients: list[IngredientOut]
    provider: str
    is_sample: bool


class IngredientsIn(Strict):
    ingredients_text: str = Field(min_length=3, max_length=6000)
    source: Literal["manual", "label_scan"] = "manual"


class SuggestionIn(Strict):
    ingredients_text: str = Field(min_length=3, max_length=6000)
    note: str | None = Field(default=None, max_length=300)


class BarcodeOut(Out):
    status: Literal["found", "not_found", "unavailable"]
    product: ProductOut | None = None
