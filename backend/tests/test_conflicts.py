from datetime import date

from app.models import Product, UserProduct
from app.services.catalog import seed_ingredients, set_ingredients
from app.services.conflicts import ShelfItem, check_day, check_shelf, check_slot


def item(pid, *classes, category="serum"):
    return ShelfItem(pid, f"Product {pid}", category, frozenset(classes))


def test_retinoid_and_aha_in_one_slot_is_high():
    [conflict] = check_slot([item(1, "retinoid"), item(2, "aha", "exfoliant")], "pm")
    assert conflict.severity == "high" and conflict.rule_id == "retinoid_aha"
    assert "alternate" in conflict.suggestion.lower()


def test_order_does_not_matter():
    assert check_slot([item(2, "aha"), item(1, "retinoid")], "pm")[0].rule_id == "retinoid_aha"


def test_separate_slots_do_not_clash():
    assert check_day([item(2, "aha")], [item(1, "retinoid")]) == []


def test_one_formula_with_two_actives_is_not_flagged():
    assert check_slot([item(1, "aha", "bha")], "pm") == []


def test_rinse_off_products_are_softened():
    [conflict] = check_slot([item(1, "retinoid"), item(2, "aha", category="cleanser")], "pm")
    assert conflict.severity == "medium"


def test_retinoid_in_the_morning_and_severity_order():
    found = check_day([item(1, "retinoid"), item(2, "aha")], [])
    assert [c.severity for c in found] == ["high", "caution"]


def test_shelf_check_labels_its_slot():
    assert check_shelf([item(1, "benzoyl_peroxide"), item(2, "retinoid")])[0].slot == "shelf"


def test_real_ingredient_names_are_detected_through_the_api(client, alice, db):
    """Regression: the old code only matched the literal strings "AHA" and "BHA"."""
    headers, user_id = alice
    seed_ingredients(db)
    ids = []
    for name, text in [("Night serum", "Aqua, Retinol, Squalane"), ("Toner", "Water, Glycolic Acid")]:
        product = Product(name=name, source="manual", created_by_user_id=user_id)
        db.add(product)
        set_ingredients(db, product, text)
        db.flush()
        db.add(UserProduct(user_id=user_id, product_id=product.id))
        ids.append(product.id)
    db.commit()

    body = client.put(f"/routine/{date.today()}", json={"pm": ids}, headers=headers).json()
    assert body["conflicts"][0]["title"] == "Retinoid + AHA"
    shelf = client.get("/routine/conflicts/shelf", headers=headers).json()
    assert shelf[0]["severity"] == "high"
