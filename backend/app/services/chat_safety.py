"""Rule-based safety net that works whatever the model says (or if there is no model)."""

import re
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class SafetyNotice:
    level: Literal["urgent", "see_dermatologist"]
    message: str


URGENT = SafetyNotice(
    "urgent",
    "Swelling of the face, lips, tongue or throat, or any difficulty breathing, needs urgent care. "
    "Please contact your local emergency number or go to the nearest emergency department now. "
    "Don't wait for an app.",
)
SEE_DERMATOLOGIST = SafetyNotice(
    "see_dermatologist",
    "What you describe is worth having a dermatologist or doctor look at soon. "
    "In the meantime, stop any newly introduced product and keep things very gentle.",
)

_FACE_PART = r"(face|lips?|tongue|throat|mouth)"
_SWELL = r"(swell(ing|s|ed)?|swollen|puffed up|puffing up)"
_URGENT_PATTERNS = (
    rf"\b{_SWELL}\b.{{0,40}}\b{_FACE_PART}\b",
    rf"\b{_FACE_PART}\b.{{0,40}}\b{_SWELL}\b",
    r"\b(can'?t|cannot|hard to|difficult(y)?( to)?|trouble|struggling to) breath(e|ing)\b",
    r"\bshort(ness)? of breath\b",
    r"\bthroat\b.{0,20}\b(clos|tight)",
    r"\banaphyla",
)
_DERM_PATTERNS = (
    r"\b(hives|welts|blister(s|ing|ed)?|oozing|pus|infected|infection|fever|bleeding)\b",
    r"\b(painful|severe|severely|unbearable|cystic|spreading|spread(s)? (to|across|over))\b",
    r"\b(hurts?|burns?) (a lot|badly|so much)\b",
    r"\b(eyelids?|eye area|(around|near|in|under) (my |the )?eyes?)\b.{0,60}\b(swell|swollen|red|itch|rash|burn|sting|flak)",
    r"\b(swell|swollen|red|itch|rash|burn|sting|flak)\w*\b.{0,60}\b(eyelids?|eye area|(around|near|in|under) (my |the )?eyes?)\b",
    rf"\b{_SWELL}\b",
)


def check(message: str) -> SafetyNotice | None:
    text = " ".join(message.lower().replace("’", "'").split())
    if any(re.search(p, text) for p in _URGENT_PATTERNS):
        return URGENT
    if any(re.search(p, text) for p in _DERM_PATTERNS):
        return SEE_DERMATOLOGIST
    return None
