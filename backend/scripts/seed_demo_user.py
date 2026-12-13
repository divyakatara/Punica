"""Create demo@punica.app with 60 days of history containing two planted patterns.

    python -m scripts.seed_demo_user      (re-running replaces the demo account only)

The data is constructed so the patterns are visible: a heavy night cream followed by flares
two days later, and dairy followed by flares the next day. It is a demonstration, not evidence
of how well detection works (see docs/BENCHMARK.md for that).
"""

from datetime import timedelta

import numpy as np
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.deps import local_today
from app.models import (
    Breakout, DailyLog, Product, RoutineEvent, TriggerFinding, User, UserProduct)
from app.models.common import utcnow
from app.security import hash_password
from app.services.catalog import seed_ingredients, set_ingredients
from app.services.streaks import refresh_streak
from app.services.triggers import store
from app.services.triggers.simulate import CATALOGUE

EMAIL, PASSWORD, DAYS = "demo@punica.app", "punica-demo", 60
# Chosen so the demo shows both patterns and nothing else. Both surfaced for 10 of seeds 1-15.
DEMO_SEED = 6
# product name -> (slots, share of days used)
ROUTINE = {
    "Milk Cleanser": (("am", "pm"), 0.95),
    "Niacinamide Serum": (("am",), 0.8),
    "Mineral SPF": (("am",), 0.85),
    "Ceramide Cream": (("am",), 0.9),
    "Cocoa Night Cream": (("pm",), 0.25),
    "BHA Liquid": (("pm",), 0.35),
}
# product name -> (opened this many days ago, good for months): a shelf with fresh and nearly finished jars.
OPENED = {
    "Milk Cleanser": (12, 12),
    "Niacinamide Serum": (75, 6),
    "Mineral SPF": (40, 12),
    "Ceramide Cream": (161, 6),
    "Cocoa Night Cream": (120, 12),
    "BHA Liquid": (200, 12),
}


def _wipe(db: Session) -> None:
    user = db.scalar(select(User).where(User.email == EMAIL))
    if user:
        db.execute(delete(Product).where(Product.contributed_by == user.id, Product.shared.is_(False)))
        db.delete(user)
        db.commit()
        db.expunge_all()  # the database cascaded the rows; forget the cached objects too


def seed_demo(db: Session, seed: int = DEMO_SEED) -> User:
    seed_ingredients(db)
    _wipe(db)
    rng = np.random.default_rng(seed)
    user = User(
        email=EMAIL, password_hash=hash_password(PASSWORD), name="Mira", skin_types=["combination", "acne_prone"],
        concerns=["acne"], allergies=["fragrance"], routine_time="10 minutes", onboarded_at=utcnow(),
        city="Pune", lat=18.52, lon=73.86, timezone="Asia/Kolkata")
    db.add(user)
    db.flush()
    today = local_today(user)
    start = today - timedelta(days=DAYS - 1)

    catalogue = {name: (category, text) for name, category, text in CATALOGUE}
    products: dict[str, Product] = {}
    for name in ROUTINE:
        category, text = catalogue[name]
        product = Product(name=name, brand="Demo", category=category, source="manual", contributed_by=user.id)
        db.add(product)
        set_ingredients(db, product, text)
        db.flush()
        opened_days_ago, months = OPENED[name]
        db.add(UserProduct(user_id=user.id, product_id=product.id, started_on=start,
                           opened_on=today - timedelta(days=opened_days_ago), expiry_months=months))
        products[name] = product

    used = {name: rng.random(DAYS) < share for name, (_, share) in ROUTINE.items()}
    dairy = rng.random(DAYS) < 0.3
    for t in range(DAYS):
        day = start + timedelta(days=t)
        for name, (slots, _) in ROUTINE.items():
            if used[name][t]:
                for slot in slots:
                    db.add(RoutineEvent(user_id=user.id, local_date=day, slot=slot, product_id=products[name].id))

        chance = 0.03
        if t >= 2 and used["Cocoa Night Cream"][t - 2]:
            chance += 0.6
        if t >= 1 and dairy[t - 1]:
            chance += 0.55
        flare = rng.random() < chance
        if rng.random() < 0.08 and t != DAYS - 1:
            continue  # a missed check-in
        phase = ["menstrual"] * 5 + ["follicular"] * 8 + ["ovulation"] * 3 + ["luteal"] * 12
        log = DailyLog(
            user_id=user.id, local_date=day,
            skin_score=2 if flare else int(rng.choice([4, 5], p=[0.7, 0.3])),
            breakout_count=int(rng.integers(2, 4)) if flare else 0,
            irritation=int(rng.random() < 0.15), dryness=int(rng.integers(0, 2)), oiliness=int(rng.integers(0, 3)),
            mood=["calm"], stress=int(rng.integers(1, 6)), sleep_hours=float(round(rng.normal(7, 0.8) * 2) / 2),
            water_glasses=int(rng.integers(4, 10)), exercise=bool(rng.random() < 0.4),
            alcohol=bool(rng.random() < 0.12), cycle_phase=phase[t % len(phase)],
            food={"breakfast": "", "lunch": "", "dinner": "", "snacks": "",
                  "tags": (["dairy"] if dairy[t] else []) + (["caffeine"] if rng.random() < 0.5 else [])},
            environment=["makeup"] if rng.random() < 0.3 else [], digestion=["normal"],
            checked_in_at=utcnow(),
        )
        if flare:
            log.breakouts = [Breakout(zone=str(rng.choice(["chin", "jaw", "left_cheek"])), severity=2, type="papule")]
        db.add(log)
    db.commit()
    refresh_streak(db, user, today)
    store.recompute(db, user.id, today)
    return user


def main() -> None:
    with SessionLocal() as db:
        user = seed_demo(db)
        found = db.scalars(select(TriggerFinding).where(TriggerFinding.user_id == user.id)).all()
        print(f"Demo account ready: {EMAIL} / {PASSWORD}")
        for row in found:
            print(f"  {row.kind:7s} {row.confidence:6s} {row.evidence['sentence']}")


if __name__ == "__main__":
    main()
