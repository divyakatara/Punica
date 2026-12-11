from datetime import date

import httpx
import pytest

from app.config import Settings
from app.services import openbeautyfacts
from app.services.ai import AIError, get_provider
from app.services.ai.mock import MOCK_PREFIX
from app.services.catalog import seed_ingredients
from app.services.products import add_months

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 64
ITEMS = [
    {"code": "111", "product_name": "Calm Cream", "brands": "Acme, Other", "categories_tags": ["en:moisturizer"],
     "ingredients_text_en": "Aqua, Glycerin, Parfum"},
    {"code": "222", "product_name": "Mystery Gel", "categories_tags": []},
    {"code": "", "product_name": "No code"},
]


@pytest.fixture
def seeded(db):
    seed_ingredients(db)


def obf_reply(monkeypatch, products=None, error=None):
    calls = []

    def fake_get(url, **kwargs):
        calls.append(kwargs["params"]["search_terms"])
        if error:
            raise error
        return httpx.Response(200, json={"products": products}, request=httpx.Request("GET", url))

    monkeypatch.setattr(openbeautyfacts.httpx, "get", fake_get)
    return calls


def test_search_maps_normalises_and_caches(client, alice, seeded, monkeypatch):
    calls = obf_reply(monkeypatch, ITEMS)
    body = client.get("/products/search?q=Calm", headers=alice[0]).json()
    assert body["status"] == "ok"
    cream, gel = body["results"]
    assert cream["brand"] == "Acme" and cream["category"] == "moisturiser"
    assert [i["inci_name"] for i in cream["ingredients"]] == ["water", "glycerin", "parfum"]
    assert gel["has_ingredients"] is False and gel["ingredients"] == []
    again = client.get("/products/search?q=  calm ", headers=alice[0]).json()
    assert [p["id"] for p in again["results"]] == [cream["id"], gel["id"]]
    assert calls == ["calm"]  # second search came from the cache


def test_search_falls_back_when_the_service_is_down(client, alice, seeded, monkeypatch):
    obf_reply(monkeypatch, ITEMS)
    client.get("/products/search?q=calm", headers=alice[0])
    obf_reply(monkeypatch, error=httpx.ConnectTimeout("slow"))
    body = client.get("/products/search?q=cream", headers=alice[0]).json()
    assert body["status"] == "unavailable" and body["message"]
    assert [p["name"] for p in body["results"]] == ["Calm Cream"]


def test_manual_product_allergy_flags_are_per_user(client, alice, bob, seeded):
    client.put("/profile", json={"allergies": ["fragrance"]}, headers=alice[0])
    product = client.post("/products/manual", headers=alice[0], json={
        "name": "Rose Mist", "category": "toner", "ingredients_text": "Water, Linalool, Glycerin, Moonbeam Extract",
    }).json()
    flags = {i["inci_name"]: i["allergy_match"] for i in product["ingredients"]}
    assert flags == {"water": False, "linalool": True, "glycerin": False, "moonbeam extract": False}
    # The product is shared, but the flags follow whoever is looking.
    seen = client.post("/shelf", json={"product_id": product["id"]}, headers=bob[0]).json()["product"]
    assert not any(i["allergy_match"] for i in seen["ingredients"])


def test_shelf_lifecycle(client, alice, bob, seeded):
    headers = alice[0]
    product = client.post("/products/manual", json={"name": "Serum"}, headers=headers).json()
    added = client.post("/shelf", headers=headers, json={
        "product_id": product["id"], "opened_on": "2026-01-31", "expiry_months": 1, "patch_test": True,
    })
    assert added.status_code == 201
    entry = added.json()
    assert entry["expires_on"] == "2026-02-28" and entry["is_patch_test"] is True
    assert client.post("/shelf", json={"product_id": product["id"]}, headers=headers).status_code == 409

    paused = client.patch(f"/shelf/{entry['id']}", json={"status": "paused"}, headers=headers).json()
    assert paused["status"] == "paused" and paused["stopped_on"]
    resumed = client.patch(f"/shelf/{entry['id']}", json={"status": "active"}, headers=headers).json()
    assert resumed["stopped_on"] is None

    assert client.patch(f"/shelf/{entry['id']}", json={"status": "paused"}, headers=bob[0]).status_code == 404
    assert client.delete(f"/shelf/{entry['id']}", headers=bob[0]).status_code == 404

    today = date.today().isoformat()
    client.put(f"/routine/{today}", json={"am": [product["id"]]}, headers=headers)
    assert client.delete(f"/shelf/{entry['id']}", headers=headers).status_code == 204
    # History survives and the day can still be edited.
    assert client.get(f"/routine/{today}", headers=headers).json()["am"] == [product["id"]]
    assert client.put(f"/routine/{today}", json={"pm": [product["id"]]}, headers=headers).status_code == 200


def test_add_months_clamps_to_month_end():
    assert add_months(date(2026, 1, 31), 13) == date(2027, 2, 28)
    assert add_months(date(2026, 12, 15), 1) == date(2027, 1, 15)


def test_label_scan_with_mock_returns_labelled_preview_without_saving(client, alice, seeded):
    response = client.post("/products/label-scan", headers=alice[0], files={"image": ("l.png", PNG, "image/png")})
    body = response.json()
    assert response.status_code == 200 and body["is_sample"] is True and body["provider"] == "mock"
    assert "salicylic acid" in [i["inci_name"] for i in body["ingredients"]]
    assert client.get("/shelf", headers=alice[0]).json() == []


def test_label_scan_rejects_wrong_type_and_size(client, alice):
    gif = client.post("/products/label-scan", headers=alice[0], files={"image": ("a.png", b"GIF89a....", "image/png")})
    assert gif.status_code == 415
    big = client.post("/products/label-scan", headers=alice[0],
                      files={"image": ("big.png", PNG + b"0" * (5 * 1024 * 1024), "image/png")})
    assert big.status_code == 413
    assert client.post("/products/label-scan", files={"image": ("l.png", PNG, "image/png")}).status_code == 401


def test_provider_selection():
    assert get_provider(Settings(ai_provider="mock")).chat("sys", []).startswith(MOCK_PREFIX)
    for name in ("gemini", "anthropic"):
        with pytest.raises(AIError):
            get_provider(Settings(ai_provider=name, gemini_api_key="", anthropic_api_key=""))
