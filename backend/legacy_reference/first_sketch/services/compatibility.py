conflicts = [
    ("Retinol", "AHA"),
    ("Retinol", "BHA"),
    ("Vitamin C", "Retinol"),
]


def check_compatibility(products: list[dict]) -> list[str]:
    issues = []

    all_ingredients = []
    for product in products:
        all_ingredients.extend(product.get("ingredients", []))

    for first, second in conflicts:
        if first in all_ingredients and second in all_ingredients:
            issues.append(f"{first} + {second} may cause irritation")

    return issues