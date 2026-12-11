"""Create the key pair Web Push needs and add it to backend/.env.

    python -m scripts.generate_vapid_keys

Existing values are never overwritten: changing keys would silently break every subscription.
"""

import base64

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from app.config import BACKEND_DIR

PLACEHOLDER_SUBJECT = "mailto:admin@example.com"


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def generate() -> tuple[str, str]:
    """(public, private) in the base64url form browsers and pywebpush expect."""
    key = ec.generate_private_key(ec.SECP256R1())
    public = key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    private = key.private_numbers().private_value.to_bytes(32, "big")
    return _b64(public), _b64(private)


def main() -> None:
    path = BACKEND_DIR / ".env"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    values = dict(line.split("=", 1) for line in text.splitlines() if "=" in line and not line.startswith("#"))
    if values.get("VAPID_PUBLIC_KEY") or values.get("VAPID_PRIVATE_KEY"):
        print(f"VAPID keys are already set in {path}. Nothing changed.")
        return

    public, private = generate()
    new = {"VAPID_PUBLIC_KEY": public, "VAPID_PRIVATE_KEY": private}
    if not values.get("VAPID_SUBJECT"):
        new["VAPID_SUBJECT"] = PLACEHOLDER_SUBJECT
    # Replace empty placeholder lines rather than leaving duplicates.
    kept = [line for line in text.splitlines() if line.split("=", 1)[0] not in new]
    path.write_text("\n".join([*kept, *(f"{k}={v}" for k, v in new.items())]) + "\n", encoding="utf-8")
    print(f"Added VAPID keys to {path}. Set VAPID_SUBJECT to a contact address before going live, then restart.")


if __name__ == "__main__":
    main()
