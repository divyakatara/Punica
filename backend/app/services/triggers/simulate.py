"""Synthetic users with known ("planted") triggers, for evaluating the engine.

The generator is deliberately unfriendly in the ways real diaries are: about a fifth of days
are missing, flares persist from one day to the next (breaking the engine's independence
assumption), stress and cycle phase cause flares on their own, short sleep follows stress,
and there is random noise in what gets recorded. Run run_benchmark.py to use it.
"""

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np

from app.services.catalog import load_seed
from app.services.triggers.features import IGNORED_CLASSES, IGNORED_INGREDIENTS, NOTABLE_CLASSES
from app.services.triggers.types import DayRecord, History, IngredientInfo, ProductInfo

START = date(2026, 1, 1)
MAX_DAYS = 90

# (name, category, ingredient list). Every ingredient is in the seed data.
CATALOGUE: list[tuple[str, str, str]] = [
    ("Gel Cleanser", "cleanser", "water, sodium laureth sulfate, cocamidopropyl betaine, glycerin, parfum, linalool"),
    ("Milk Cleanser", "cleanser", "water, glycerin, caprylic/capric triglyceride, glyceryl stearate, panthenol"),
    ("Foam Wash", "cleanser", "water, sodium cocoyl isethionate, coco-glucoside, salicylic acid, melaleuca alternifolia leaf oil"),
    ("Balm Cleanser", "cleanser", "caprylic/capric triglyceride, isopropyl palmitate, helianthus annuus seed oil, tocopherol, limonene"),
    ("Rose Toner", "toner", "water, butylene glycol, glycerin, parfum, geraniol, citronellol"),
    ("Witch Hazel Toner", "toner", "hamamelis virginiana water, alcohol denat, glycerin, menthol"),
    ("Glow Toner", "toner", "water, glycolic acid, aloe barbadensis leaf juice, propanediol"),
    ("Hydrating Essence", "essence", "water, snail secretion filtrate, sodium hyaluronate, betaine, panthenol"),
    ("Niacinamide Serum", "serum", "water, niacinamide, zinc pca, pentylene glycol, xanthan gum"),
    ("Vitamin C Serum", "serum", "water, ascorbic acid, ferulic acid, tocopherol, propanediol"),
    ("Retinol Serum", "serum", "water, retinol, squalane, caprylic/capric triglyceride, bakuchiol"),
    ("Peptide Serum", "serum", "water, palmitoyl tripeptide-1, acetyl hexapeptide-8, glycerin, carbomer"),
    ("Citrus Bright Serum", "serum", "water, sodium ascorbyl phosphate, citrus limon peel oil, limonene, citral, alcohol denat"),
    ("BHA Liquid", "treatment", "water, butylene glycol, salicylic acid, centella asiatica extract"),
    ("AHA Night Peel", "treatment", "water, glycolic acid, lactic acid, mandelic acid, sodium hydroxide"),
    ("Spot Gel", "treatment", "water, benzoyl peroxide, carbomer, propylene glycol"),
    ("Azelaic Cream", "treatment", "water, azelaic acid, dimethicone, cetearyl alcohol"),
    ("Cocoa Night Cream", "moisturiser", "water, theobroma cacao seed butter, cocos nucifera oil, cetyl alcohol, methylparaben"),
    ("Ceramide Cream", "moisturiser", "water, glycerin, ceramide np, ceramide ap, cholesterol, dimethicone, phenoxyethanol"),
    ("Gel Moisturiser", "moisturiser", "water, glycerin, dimethicone, sodium hyaluronate, allantoin, ethylhexylglycerin"),
    ("Rich Repair Cream", "moisturiser", "water, butyrospermum parkii butter, lanolin, stearic acid, isopropyl myristate, propylparaben"),
    ("Lavender Sleep Cream", "moisturiser", "water, squalane, lavandula angustifolia oil, linalool, glyceryl stearate, coumarin"),
    ("Mineral SPF", "sunscreen", "water, zinc oxide, titanium dioxide, caprylic/capric triglyceride, dimethicone"),
    ("Daily SPF", "sunscreen", "water, ethylhexyl methoxycinnamate, octocrylene, butyl methoxydibenzoylmethane, parfum, alcohol denat"),
    ("Water SPF", "sunscreen", "water, bis-ethylhexyloxyphenol methoxyphenyl triazine, ethylhexyl triazone, propanediol, niacinamide"),
    ("Rosehip Oil", "face_oil", "rosa canina fruit oil, tocopherol"),
    ("Glow Oil", "face_oil", "argania spinosa kernel oil, simmondsia chinensis seed oil, triticum vulgare germ oil, eugenol"),
    ("Clay Mask", "mask", "water, sulfur, salicylic acid, eucalyptus globulus leaf oil, glyceryl stearate"),
    ("Honey Sleep Mask", "mask", "water, glycerin, cera alba, petrolatum, citrus aurantium dulcis peel oil"),
    ("Eye Cream", "eye_cream", "water, glycerin, cetyl alcohol, copper tripeptide-1, methylisothiazolinone"),
]

PLANTABLE_LIFESTYLE = ("food:dairy", "food:sugar", "food:fried", "alcohol", "short_sleep", "env:makeup")
_SEED = {entry["inci_name"]: entry for entry in load_seed()}


@dataclass(frozen=True)
class Planted:
    type: str
    key: str
    lag: int
    odds_ratio: float


@dataclass
class SimUser:
    history: History
    planted: list[Planted]
    neutral: set[tuple[str, str]]  # real background causes: neither right nor wrong to report
    n_days: int
    categories: dict[int, str]

    def truncated(self, n_days: int) -> History:
        end = START + timedelta(days=n_days)
        return History([d for d in self.history.days if d.date < end], self.history.products)


def product_info(product_id: int, name: str, ingredient_list: str) -> ProductInfo:
    names = [n.strip() for n in ingredient_list.split(",")]
    return ProductInfo(product_id, name, tuple(
        IngredientInfo(n, _SEED[n]["display_name"], tuple(_SEED[n]["classes"])) for n in names))


def _pick_products(rng: np.random.Generator) -> list[int]:
    by_category: dict[str, list[int]] = {}
    for index, (_, category, _) in enumerate(CATALOGUE):
        by_category.setdefault(category, []).append(index)
    chosen = [int(rng.choice(by_category[c])) for c in ("cleanser", "moisturiser", "sunscreen")]
    others = [i for i in range(len(CATALOGUE)) if i not in chosen]
    extra = int(rng.integers(2, 8))
    chosen += [int(i) for i in rng.choice(others, size=extra, replace=False)]
    return chosen


def _usage(rng: np.random.Generator, n_products: int) -> np.ndarray:
    """days x products: who used what. Habits are streaky and products come and go."""
    used = np.zeros((MAX_DAYS, n_products), dtype=bool)
    for j in range(n_products):
        rate = rng.choice([0.93, 0.55, 0.25], p=[0.35, 0.35, 0.30])
        start = int(rng.integers(10, 50)) if rng.random() < 0.35 else 0
        stop = int(rng.integers(start + 20, MAX_DAYS)) if rng.random() < 0.15 else MAX_DAYS
        previous = rng.random() < rate
        for t in range(start, stop):
            previous = previous if rng.random() < 0.3 else rng.random() < rate
            used[t, j] = previous
    return used


def _lifestyle(rng: np.random.Generator) -> list[dict]:
    food_rates = {t: rng.uniform(0.1, 0.6) for t in ("dairy", "sugar", "spicy", "fried", "caffeine")}
    env_rates = {"pool": 0.06, "travel": 0.07, "heavy_sun": 0.1, "dust": 0.1, "new_pillowcase": 0.12,
                 "makeup": rng.uniform(0.2, 0.7)}
    tracks_cycle = rng.random() < 0.8
    cycle_length, cycle_offset = int(rng.integers(26, 33)), int(rng.integers(0, 28))
    humidity_mean, uv_mean, aqi_mean = rng.uniform(40, 80), rng.uniform(3, 8), rng.uniform(40, 110)

    tension, humidity, uv, aqi = 0.0, 0.0, 0.0, 0.0
    days = []
    for t in range(MAX_DAYS):
        tension = 0.6 * tension + rng.normal(0, 0.9)
        humidity = 0.6 * humidity + rng.normal(0, 7)
        uv = 0.5 * uv + rng.normal(0, 1.1)
        aqi = 0.6 * aqi + rng.normal(0, 18)
        phase = None
        if tracks_cycle:
            position = (t + cycle_offset) % cycle_length
            phase = ("menstrual" if position < 5 else "follicular" if position < 13
                     else "ovulation" if position < 16 else "luteal")
        weekend = (START + timedelta(days=t)).weekday() in (4, 5)
        days.append(dict(
            stress=int(np.clip(round(2.7 + tension), 1, 5)),
            sleep_hours=float(np.clip(7.1 - 0.55 * tension + rng.normal(0, 0.8), 3, 10)),
            alcohol=bool(rng.random() < (0.35 if weekend else 0.07)),
            cycle_phase=phase,
            food_tags=frozenset(t for t, r in food_rates.items() if rng.random() < r),
            environment=frozenset(k for k, r in env_rates.items() if rng.random() < r),
            weather=dict(humidity=float(np.clip(humidity_mean + humidity, 15, 98)),
                         uv_index=float(np.clip(uv_mean + uv, 0, 11)),
                         us_aqi=float(np.clip(aqi_mean + aqi, 5, 300))),
        ))
    return days


def _lifestyle_exposure(key: str, days: list[dict]) -> np.ndarray:
    if key == "short_sleep":
        return np.array([d["sleep_hours"] < 6 for d in days])
    if key == "alcohol":
        return np.array([d["alcohol"] for d in days])
    kind, tag = key.split(":")
    return np.array([tag in d["food_tags" if kind == "food" else "environment"] for d in days])


def _plantable(products: list[ProductInfo], used: np.ndarray, lifestyle: list[dict]) -> dict[str, list]:
    """Possible triggers by type, limited to ones the user is exposed to on 10-85% of days."""
    members: dict[tuple[str, str], set[int]] = {}
    for column, product in enumerate(products):
        for ingredient in product.ingredients:
            classes = set(ingredient.classes) - IGNORED_CLASSES
            if ingredient.inci_name not in IGNORED_INGREDIENTS and classes & set(NOTABLE_CLASSES):
                members.setdefault(("ingredient", ingredient.inci_name), set()).add(column)
            for cls in classes & set(NOTABLE_CLASSES):
                members.setdefault(("class", cls), set()).add(column)
    exposures = {ref: used[:, sorted(cols)].any(axis=1) for ref, cols in members.items()}
    exposures |= {("lifestyle", k): _lifestyle_exposure(k, lifestyle) for k in PLANTABLE_LIFESTYLE}
    options: dict[str, list] = {"ingredient": [], "class": [], "lifestyle": []}
    for (kind, key), exposure in sorted(exposures.items()):
        if 0.10 <= exposure[:60].mean() <= 0.85:
            options[kind].append((key, exposure))
    return options


def simulate_user(rng: np.random.Generator, n_triggers: int | None = None) -> SimUser:
    picks = _pick_products(rng)
    products = [product_info(i + 1, CATALOGUE[i][0], CATALOGUE[i][2]) for i in picks]
    used = _usage(rng, len(products))
    lifestyle = _lifestyle(rng)

    options = _plantable(products, used, lifestyle)
    planted: list[Planted] = []
    exposures: list[np.ndarray] = []
    wanted = int(rng.integers(0, 4)) if n_triggers is None else n_triggers
    for _ in range(40):
        if len(planted) == wanted:
            break
        kind = str(rng.choice(["ingredient", "class", "lifestyle"], p=[0.4, 0.35, 0.25]))
        if not options[kind]:
            continue
        key, exposure = options[kind][int(rng.integers(len(options[kind])))]
        # Two triggers with (nearly) the same history could not be told apart by anyone.
        if any(np.mean(exposure == other) > 0.9 for other in exposures):
            continue
        planted.append(Planted(kind, key, int(rng.integers(1, 4)), float(np.exp(rng.uniform(1.2, 2.3)))))
        exposures.append(exposure)

    neutral: set[tuple[str, str]] = set()
    stress_effect = 0.9 if rng.random() < 0.5 else 0.0
    luteal_effect = 0.8 if lifestyle[0]["cycle_phase"] and rng.random() < 0.5 else 0.0
    if stress_effect:
        neutral.add(("lifestyle", "stress_high"))
    if luteal_effect:
        neutral.add(("lifestyle", "cycle:luteal"))

    base = rng.uniform(0.07, 0.18)
    usual_spots = int(rng.choice([0, 1, 2], p=[0.5, 0.35, 0.15]))
    records, previous_flare = [], False
    for t in range(MAX_DAYS):
        logit = np.log(base / (1 - base)) + 0.8 * previous_flare
        for trigger, exposure in zip(planted, exposures):
            if t >= trigger.lag and exposure[t - trigger.lag]:
                logit += np.log(trigger.odds_ratio)
        if t >= 1:
            logit += stress_effect * (lifestyle[t - 1]["stress"] >= 4)
            logit += luteal_effect * (lifestyle[t - 1]["cycle_phase"] == "luteal")
        flare = bool(rng.random() < 1 / (1 + np.exp(-logit)))
        previous_flare = flare

        looks_like_flare = flare or rng.random() < 0.03  # recording noise
        if looks_like_flare:
            only_irritation = rng.random() < 0.1
            spots = usual_spots if only_irritation else usual_spots + 1 + int(rng.poisson(0.6))
            irritation = 2 if only_irritation or rng.random() < 0.15 else int(rng.integers(0, 2))
            score = 2 if rng.random() < 0.7 else 3
        else:
            spots = usual_spots if rng.random() < 0.8 else max(usual_spots - 1, 0)
            irritation = int(rng.random() < 0.2)
            score = int(rng.choice([3, 4, 5], p=[0.2, 0.6, 0.2]))

        if rng.random() < 0.2:
            continue  # the user didn't open the app that day
        routine = None
        if rng.random() >= 0.05:
            routine = frozenset(products[j].id for j in np.nonzero(used[t])[0])
        records.append(DayRecord(date=START + timedelta(days=t), skin_score=score, breakout_count=spots,
                                 irritation=irritation, products=routine, **lifestyle[t]))

    return SimUser(
        history=History(records, {p.id: p for p in products}),
        planted=planted,
        neutral=neutral,
        n_days=int(rng.integers(60, MAX_DAYS + 1)),
        categories={i + 1: CATALOGUE[i][1] for i in picks},
    )


def simulate_users(n_users: int = 300, seed: int = 2027, n_triggers: int | None = None) -> list[SimUser]:
    rng = np.random.default_rng(seed)
    return [simulate_user(rng, n_triggers) for _ in range(n_users)]
