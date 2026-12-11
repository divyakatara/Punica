from datetime import UTC, datetime, timedelta

import jwt

from app.models import User
from tests.conftest import signup


def test_health_is_public(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_signup_hashes_password_and_returns_token(client, db):
    headers, user_id = signup(client, "New@Example.com")
    user = db.get(User, user_id)
    assert user.email == "new@example.com"
    assert user.password_hash.startswith("$argon2id$")
    me = client.get("/auth/me", headers=headers).json()
    assert me["email"] == "new@example.com" and me["onboarded"] is False
    assert "password_hash" not in me


def test_duplicate_email_is_rejected(client, alice):
    response = client.post("/auth/signup", json={"email": "ALICE@example.com", "password": "another-one"})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "email_taken"


def test_login_checks_the_password(client, alice):
    good = client.post("/auth/login", json={"email": "alice@example.com", "password": "correct-horse"})
    assert good.status_code == 200 and good.json()["access_token"]
    for email, password in [("alice@example.com", "wrong"), ("nobody@example.com", "correct-horse")]:
        bad = client.post("/auth/login", json={"email": email, "password": password})
        assert bad.status_code == 401
        assert bad.json()["error"]["code"] == "bad_credentials"


def test_weak_password_and_bad_email_are_rejected(client):
    response = client.post("/auth/signup", json={"email": "nope", "password": "short"})
    assert response.status_code == 422
    assert {f["field"] for f in response.json()["error"]["fields"]} == {"email", "password"}


def test_protected_routes_need_a_valid_token(client, alice):
    expired = jwt.encode(
        {"sub": str(alice[1]), "exp": datetime.now(UTC) - timedelta(minutes=1)},
        "test-secret-that-is-long-enough-for-hs256-signing", algorithm="HS256",
    )
    forged = jwt.encode({"sub": str(alice[1]), "exp": datetime.now(UTC) + timedelta(hours=1)},
                        "someone-elses-secret-also-long-enough-for-hs256", algorithm="HS256")
    for path in ["/auth/me", "/profile", "/logs", "/routine/2026-01-01", "/streak"]:
        assert client.get(path).status_code == 401, path
    for token in [expired, forged, "garbage"]:
        assert client.get("/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_profile_partial_update_and_onboarding(client, alice):
    headers = alice[0]
    body = {"name": "Alice", "skin_types": ["oily", "sensitive"], "concerns": ["Acne"], "onboarded": True}
    saved = client.put("/profile", json=body, headers=headers).json()
    assert saved["onboarded"] is True and saved["concerns"] == ["acne"]
    again = client.put("/profile", json={"allergies": ["Fragrance"]}, headers=headers).json()
    assert again["name"] == "Alice" and again["allergies"] == ["fragrance"]
    assert client.put("/profile", json={"timezone": "Mars/Base"}, headers=headers).status_code == 422
    assert client.put("/profile", json={"skin_types": ["shiny"]}, headers=headers).status_code == 422
