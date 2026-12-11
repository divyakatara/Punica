import httpx
import pytest

from app.models import Product, ProductSuggestion
from app.services import community, openbeautyfacts
from app.services.ai.mock import SAMPLE_LABEL
from app.services.catalog import load_starter_catalog, seed_ingredients, seed_starter_catalog


@pytest.fixture(autouse=True)
def seeded(db):
    seed_ingredients(db)


@pytest.fixture
def starter(db):
    seed_starter_catalog(db)


def add(client, headers, name="Rose Mist", **fields):
    response = client.post("/products/manual", headers=headers, json={"name": name, **fields})
    assert response.status_code == 201, response.text
    return response.json()


def find(client, headers, query):
    response = client.get("/products/search", params={"q": query, "local_only": True}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()["results"]


def test_starter_file_holds_names_only():
    entries = load_starter_catalog()
    assert len(entries) >= 150
    assert all(set(e) == {"brand", "name", "category", "ingredients_status"} for e in entries)
    assert {e["ingredients_status"] for e in entries} == {"missing"}
    keys = [community.identity(e["brand"], e["name"]) for e in entries]
    assert len(keys) == len(set(keys))


def test_seeding_twice_adds_nothing(db, starter):
    assert seed_starter_catalog(db) == 0


@pytest.mark.parametrize("query", ["ahaglow", "aha glow", "Ahaglow face wash", "ahaglo", "AHA-GLOW"])
def test_fuzzy_search_finds_ahaglow(client, alice, starter, query):
    results = find(client, alice[0], query)
    assert results and results[0]["brand"] == "Ahaglow", [r["name"] for r in results]


def test_fuzzy_search_ignores_accents_and_unrelated_things(client, alice, starter):
    assert any(r["name"].startswith("Sébium") for r in find(client, alice[0], "sebium foaming"))
    assert find(client, alice[0], "zzqx") == []


def test_added_products_are_shared_without_saying_who(client, alice, bob):
    product = add(client, alice[0], brand="Homebrew", ingredients_text="Water, Glycerin")
    assert product["community"] is True
    seen = find(client, bob[0], "homebrew rose")
    assert [p["id"] for p in seen] == [product["id"]]
    assert "contributed_by" not in seen[0]
    assert client.post("/shelf", json={"product_id": product["id"]}, headers=bob[0]).status_code == 201


def test_popular_products_rank_first(client, alice, bob):
    first = add(client, alice[0], name="Daily Gel A", brand="Zed")
    second = add(client, alice[0], name="Daily Gel B", brand="Zed")
    assert [p["id"] for p in find(client, alice[0], "zed daily gel")] == [first["id"], second["id"]]
    client.post("/shelf", json={"product_id": second["id"]}, headers=bob[0])
    assert [p["id"] for p in find(client, alice[0], "zed daily gel")] == [second["id"], first["id"]]


def test_typing_a_starter_product_fills_it_for_everyone(client, alice, bob, starter):
    empty = find(client, alice[0], "ahaglow acne control")[0]
    assert empty["has_ingredients"] is False and empty["community"] is False
    filled = add(client, alice[0], name="acne control moisturising gel", brand="Aha Glow",
                 ingredients_text="Water, Glycerin", source="label_scan")
    assert filled["id"] == empty["id"] and filled["community"] is True
    assert find(client, bob[0], "ahaglow acne control")[0]["has_ingredients"] is True


def test_ingredients_can_only_be_filled_once_then_suggested(client, alice, bob, starter, db):
    product = find(client, alice[0], "ahaglow acne control")[0]
    url = f"/products/{product['id']}"
    sample = client.post(f"{url}/ingredients", json={"ingredients_text": SAMPLE_LABEL}, headers=alice[0])
    assert sample.status_code == 422
    filled = client.post(f"{url}/ingredients", json={"ingredients_text": "Water, Glycerin"}, headers=alice[0])
    assert filled.status_code == 200 and len(filled.json()["ingredients"]) == 2
    again = client.post(f"{url}/ingredients", json={"ingredients_text": "Water"}, headers=bob[0])
    assert again.status_code == 409
    sent = client.post(f"{url}/suggestions", json={"ingredients_text": "Water, Squalane"}, headers=bob[0])
    assert sent.status_code == 201
    assert db.query(ProductSuggestion).one().ingredients_text == "Water, Squalane"
    assert len(find(client, bob[0], "ahaglow acne control")[0]["ingredients"]) == 2  # unchanged


def test_a_different_label_stays_private_and_is_recorded(client, alice, bob, db):
    shared = add(client, alice[0], brand="Acme", ingredients_text="Water, Glycerin")
    same = add(client, bob[0], brand="ACME", ingredients_text="water, glycerin")
    assert same["id"] == shared["id"]
    own = add(client, bob[0], brand="Acme", ingredients_text="Water, Squalane")
    assert own["id"] != shared["id"] and own["community"] is False
    assert [p["id"] for p in find(client, alice[0], "acme rose mist")] == [shared["id"]]
    assert db.query(ProductSuggestion).one().product_id == shared["id"]


def test_the_demo_sample_label_is_never_shared(client, alice, bob):
    product = add(client, alice[0], name="Scanned Thing", ingredients_text=SAMPLE_LABEL, source="label_scan")
    assert product["community"] is False
    assert find(client, bob[0], "scanned thing") == []
    assert client.post("/shelf", json={"product_id": product["id"]}, headers=bob[0]).status_code == 404


def test_account_deletion_keeps_the_shared_product(client, alice, db):
    product = add(client, alice[0], ingredients_text="Water")
    db.execute(Product.__table__.metadata.tables["users"].delete())
    db.commit()
    kept = db.get(Product, product["id"])
    assert kept is not None and kept.contributed_by is None


def test_country_follows_the_users_timezone(client, alice, db):
    client.put("/profile", json={"timezone": "Asia/Kolkata"}, headers=alice[0])
    assert db.get(Product, add(client, alice[0])["id"]).country == "IN"


def barcode_reply(monkeypatch, payload=None, error=None):
    def fake_get(url, **kwargs):
        if error:
            raise error
        return httpx.Response(200, json=payload, request=httpx.Request("GET", url))

    monkeypatch.setattr(openbeautyfacts.httpx, "get", fake_get)


def test_barcode_unknown_is_saved_and_matches_next_time(client, alice, bob, monkeypatch):
    barcode_reply(monkeypatch, {"status": 0})
    code = "8901234567890"
    assert client.get(f"/products/barcode/{code}", headers=alice[0]).json()["status"] == "not_found"
    product = add(client, alice[0], barcode=code)
    barcode_reply(monkeypatch, error=httpx.ConnectError("must not be needed"))
    body = client.get(f"/products/barcode/{code}", headers=bob[0]).json()
    assert body["status"] == "found" and body["product"]["id"] == product["id"]
    assert add(client, bob[0], name="Another name", barcode=code)["id"] == product["id"]


def test_barcode_known_to_open_beauty_facts(client, alice, monkeypatch):
    barcode_reply(monkeypatch, {"status": 1, "product": {"product_name": "Calm Cream", "brands": "Acme"}})
    body = client.get("/products/barcode/3600000000000", headers=alice[0]).json()
    assert body["status"] == "found" and body["product"]["source"] == "openbeautyfacts"


def test_barcode_errors(client, alice, monkeypatch):
    barcode_reply(monkeypatch, error=httpx.ConnectTimeout("slow"))
    assert client.get("/products/barcode/3600000000000", headers=alice[0]).json()["status"] == "unavailable"
    assert client.get("/products/barcode/12ab", headers=alice[0]).status_code == 422
    assert client.post("/products/manual", json={"name": "x", "barcode": "123"},
                       headers=alice[0]).status_code == 422


def test_full_search_lists_local_results_before_open_beauty_facts(client, alice, monkeypatch):
    add(client, alice[0], name="Calm Gel", brand="Local")
    barcode_reply(monkeypatch, {"products": [
        {"code": "1", "product_name": "Calm Cream", "brands": "Acme"},
        {"code": "2", "product_name": "Calm Gel", "brands": "Local"},  # duplicate of ours
    ]})
    body = client.get("/products/search?q=calm", headers=alice[0]).json()
    assert [p["name"] for p in body["results"]] == ["Calm Gel", "Calm Cream"]


def test_filling_an_open_beauty_facts_product_does_not_duplicate_it(client, alice, monkeypatch, db):
    barcode_reply(monkeypatch, {"products": [{"code": "42", "product_name": "Bare Balm", "brands": "Acme"}]})
    first = client.get("/products/search?q=bare balm", headers=alice[0]).json()["results"][0]
    client.post(f"/products/{first['id']}/ingredients", json={"ingredients_text": "Water"}, headers=alice[0])
    again = client.get("/products/search?q=balm", headers=alice[0]).json()["results"]
    assert [p["id"] for p in again] == [first["id"]] and again[0]["community"] is True
    assert db.query(Product).count() == 1
