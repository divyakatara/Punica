"""The only part of the engine that reads or writes the database."""

from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import DailyLog, Product, ProductIngredient, RoutineEvent, TriggerFinding
from app.models.common import utcnow
from app.services.triggers import evidence
from app.services.triggers.engine import analyze
from app.services.triggers.types import Analysis, DayRecord, History, IngredientInfo, ProductInfo

HISTORY_DAYS = 365


def _day_record(log: DailyLog) -> DayRecord:
    spots = log.breakout_count
    if spots is None and log.breakouts:
        spots = len(log.breakouts)  # marked on the face map but not counted
    return DayRecord(
        date=log.local_date, skin_score=log.skin_score, breakout_count=spots, irritation=log.irritation,
        stress=log.stress, sleep_hours=log.sleep_hours, alcohol=log.alcohol, cycle_phase=log.cycle_phase,
        food_tags=None if log.food is None else frozenset(log.food.get("tags", [])),
        environment=None if log.environment is None else frozenset(log.environment),
        weather=log.weather_snapshot,
    )


def load_history(db: Session, user_id: int, today: date) -> History:
    since = today - timedelta(days=HISTORY_DAYS)
    logs = db.scalars(select(DailyLog).where(
        DailyLog.user_id == user_id, DailyLog.local_date.between(since, today)))
    days = {log.local_date: _day_record(log) for log in logs}

    used: dict[date, set[int]] = {}
    for event in db.scalars(select(RoutineEvent).where(
            RoutineEvent.user_id == user_id, RoutineEvent.local_date.between(since, today))):
        used.setdefault(event.local_date, set()).add(event.product_id)
    for day, product_ids in used.items():
        days.setdefault(day, DayRecord(date=day)).products = frozenset(product_ids)

    all_ids = set().union(*used.values()) if used else set()
    products = db.scalars(select(Product).where(Product.id.in_(all_ids)).options(
        selectinload(Product.ingredient_links).joinedload(ProductIngredient.ingredient)))
    return History(
        days=list(days.values()),
        products={p.id: ProductInfo(p.id, p.name, tuple(
            IngredientInfo(link.ingredient.inci_name, link.ingredient.display_name,
                           tuple(link.ingredient.classes))
            for link in p.ingredient_links)) for p in products},
    )


def recompute(db: Session, user_id: int, today: date) -> Analysis:
    """Run the engine and save its findings, keeping the user's earlier verdicts."""
    analysis = analyze(load_history(db, user_id, today))
    try:
        _save(db, user_id, analysis)
    except IntegrityError:
        db.rollback()  # a simultaneous recompute inserted first; update its rows instead
        _save(db, user_id, analysis)
    return analysis


def _save(db: Session, user_id: int, analysis: Analysis) -> None:
    rows = {(r.factor_type, r.factor_key): r for r in db.scalars(
        select(TriggerFinding).where(TriggerFinding.user_id == user_id))}
    for row in rows.values():
        row.is_current = False

    now = utcnow()
    for finding in [*analysis.triggers, *analysis.helpers]:
        key = (finding.factor.type, finding.factor.key)
        row = rows.get(key)
        if row is None:
            row = TriggerFinding(user_id=user_id, factor_type=key[0], factor_key=key[1], status="suspect")
            db.add(row)
            rows[key] = row
        row.kind, row.lag_days, row.confidence = finding.kind, finding.lag_days, finding.confidence
        row.effect_size, row.score = round(finding.risk_ratio, 3), finding.score
        row.evidence = evidence.to_dict(finding, analysis.flare_days)
        row.is_current, row.computed_at = True, now
    db.commit()


def visible_findings(db: Session, user_id: int) -> list[TriggerFinding]:
    """Confirmed ones first (even if no longer detected), dismissed ones never."""
    rows = db.scalars(select(TriggerFinding).where(
        TriggerFinding.user_id == user_id, TriggerFinding.status != "dismissed"))
    shown = [r for r in rows if r.is_current or r.status == "confirmed"]
    return sorted(shown, key=lambda r: (r.status != "confirmed", -r.score))
