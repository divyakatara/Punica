import pytest

from app.services.catalog import load_seed
from app.services.ingredient_normalizer import build_lookup, normalize, split_label

LOOKUP = build_lookup((e["inci_name"], e["aliases"]) for e in load_seed())


def names(text):
    return [p.name for p in normalize(text, LOOKUP)]


def test_seed_is_large_and_unambiguous():
    seed = load_seed()
    assert len(seed) >= 60
    every = [n for e in seed for n in [e["inci_name"], *e["aliases"]]]
    assert len(every) == len(set(every))
    assert all(e["inci_name"] == e["inci_name"].lower() for e in seed)


def test_header_case_percentages_and_order():
    assert names("INGREDIENTS: Aqua, NIACINAMIDE 10%, Zinc PCA (1%).") == ["water", "niacinamide", "zinc pca"]


@pytest.mark.parametrize("text", ["Aqua/Water/Eau", "Water (Aqua)", "AQUA (WATER)", "water"])
def test_water_spellings(text):
    assert names(text) == ["water"]


def test_aliases_map_to_canonical_names():
    assert names("Vitamin C, Fragrance, SLS, Shea Butter, Coconut Oil") == [
        "ascorbic acid", "parfum", "sodium lauryl sulfate", "butyrospermum parkii butter", "cocos nucifera oil",
    ]


def test_latin_names_with_inner_parentheses():
    assert names("Butyrospermum Parkii (Shea) Butter, Cocos Nucifera (Coconut) Oil") == [
        "butyrospermum parkii butter", "cocos nucifera oil",
    ]


def test_commas_inside_brackets_or_numbers_do_not_split():
    assert split_label("1,2-Hexanediol, Extract (leaf, stem), Glycerin") == [
        "1,2-Hexanediol", "Extract (leaf, stem)", "Glycerin",
    ]


def test_other_separators_and_line_breaks():
    assert names("Glycerin • Squalane; Urea") == ["glycerin", "squalane", "urea"]
    assert names("Glycerin\nSqualane\nUrea") == ["glycerin", "squalane", "urea"]
    assert names("Glycerin, Cetearyl\nAlcohol, Urea") == ["glycerin", "cetearyl alcohol", "urea"]


@pytest.mark.parametrize("typo,expected", [
    ("Niacinarnide", "niacinamide"),
    ("Salicyclic Acid", "salicylic acid"),
    ("Phenoxyethanoi", "phenoxyethanol"),
    ("Dimethlcone", "dimethicone"),
])
def test_fuzzy_matches_typos(typo, expected):
    parsed = normalize(typo, LOOKUP)
    assert parsed[0].name == expected and parsed[0].matched


@pytest.mark.parametrize("text", [
    "Cetyl Esters", "Retinyl Linoleate", "Ceteareth-20", "Ethylene Glycol", "Polysorbate 80", "Lauroyl Lysine",
])
def test_similar_but_different_substances_are_not_merged(text):
    parsed = normalize(text, LOOKUP)[0]
    assert not parsed.matched and parsed.name == text.lower()


def test_close_pairs_stay_distinct():
    assert names("Cetyl Alcohol, Cetearyl Alcohol, Stearyl Alcohol, Methylparaben, Ethylparaben") == [
        "cetyl alcohol", "cetearyl alcohol", "stearyl alcohol", "methylparaben", "ethylparaben",
    ]


def test_duplicates_junk_and_empty_input():
    assert names("Glycerin, glycerine, , 123, *") == ["glycerin"]
    assert names("") == [] and names("   ") == []
    assert names("a" * 400) == []


def test_marketing_text_before_the_header_and_batch_codes_are_dropped():
    text = "| SANS PARFUM | 2051506 66 - INGREDIENTS: AQUA/WATER, GLYCERIN. (Code F.I.L. D213768/2)"
    assert names(text) == ["water", "glycerin"]


def test_may_contain_section_is_still_read():
    assert "titanium dioxide" in names("Glycerin [may contain: CI 77891]")
