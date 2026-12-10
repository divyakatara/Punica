bad_ingredients = ["Alcohol", "Fragrance"]
good_ingredients = ["Niacinamide", "Hyaluronic Acid"]


def analyze_ingredients(ingredients: list[str]) -> list[dict[str, str]]:
    result = []

    for ing in ingredients:
        if ing in bad_ingredients:
            result.append({"ingredient": ing, "status": "bad"})
        elif ing in good_ingredients:
            result.append({"ingredient": ing, "status": "good"})
        else:
            result.append({"ingredient": ing, "status": "neutral"})

    return result