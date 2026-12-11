from types import SimpleNamespace

import pytest

from app.services.catalog import load_seed, seed_ingredients
from app.services.dislikes import matches_dislike

SEED = {e["inci_name"]: e for e in load_seed()}


def ingredient(name):
    entry = SEED.get(name) or {"inci_name": name, "display_name": name.title(), "aliases": [], "classes": []}
    return SimpleNamespace(**{k: entry[k] for k in ("inci_name", "display_name", "aliases", "classes")})


@pytest.mark.parametrize(("dislike", "name"), [
    ("fragrance", "parfum"), ("silicones", "dimethicone"), ("silicone", "cyclopentasiloxane"),
    ("mineral_oil", "mineral oil"), ("coconut_oil", "cocos nucifera oil"), ("nut_oil", "argania spinosa kernel oil"),
    ("nut_oil", "prunus amygdalus dulcis oil"), ("vitamin_c", "ethyl ascorbic acid"), ("bha", "salicylic acid"),
    ("chemical_filter", "octocrylene"), ("retinoid", "retinol"),
    # typed by the user
    ("Perfume", "linalool"), ("Salicylic Acid", "salicylic acid"), ("salicilic acid", "salicylic acid"),
    ("Glycerine", "glycerin"), ("snail", "snail secretion filtrate"), ("TURMERIC", "curcuma longa (turmeric) root extract"),
])
def test_matches(dislike, name):
    assert matches_dislike(ingredient(name), [dislike])


@pytest.mark.parametrize(("dislike", "name"), [
    ("none", "parfum"), ("mineral_oil", "helianthus annuus seed oil"), ("nut_oil", "cocos nucifera oil"),
    ("chemical_filter", "zinc oxide"), ("niacinamide", "glycerin"), ("a", "glycerin"), ("turmeric", "glycerin"),
])
def test_does_not_match(dislike, name):
    assert not matches_dislike(ingredient(name), [dislike])


def test_custom_dislikes_flag_products(client, alice, db):
    headers, _ = alice
    seed_ingredients(db)
    client.put("/profile", json={"allergies": ["Neem", "silicones"]}, headers=headers)
    product = client.post("/products/manual", headers=headers, json={
        "name": "Neem Gel", "ingredients_text": "Aqua, Azadirachta Indica (Neem) Leaf Extract, Dimethicone, Glycerin",
    }).json()
    assert [i["allergy_match"] for i in product["ingredients"]] == [False, True, True, False]


@pytest.mark.parametrize("body", [
    {"skin_types": []}, {"skin_types": ["not_sure", "oily"]}, {"allergies": ["none", "paraben"]},
])
def test_exclusive_choices_are_enforced(client, alice, body):
    assert client.put("/profile", json=body, headers=alice[0]).status_code == 422


def test_lists_can_be_cleared(client, alice):
    headers, _ = alice
    client.put("/profile", json={"concerns": ["acne", "tan lines on my nose"], "allergies": ["none"]}, headers=headers)
    body = client.put("/profile", json={"concerns": [], "allergies": []}, headers=headers).json()
    assert body["concerns"] == [] and body["allergies"] == []
