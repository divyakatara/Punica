from fastapi import APIRouter

from app.deps import CurrentUser, DbSession, local_today
from app.errors import ApiError
from app.models import TriggerFinding, User
from app.schemas.insights import FeedbackIn, FindingOut, InsightsOut
from app.services.triggers import Config, store
from app.services.triggers.features import calendar
from app.services.triggers.outcome import flare_labels

router = APIRouter(prefix="/insights", tags=["insights"])


def _finding_out(row: TriggerFinding) -> FindingOut:
    return FindingOut(
        id=row.id, kind=row.kind, factor_type=row.factor_type, factor_key=row.factor_key,
        lag_days=row.lag_days, confidence=row.confidence, status=row.status, is_current=row.is_current,
        risk_ratio=row.effect_size,
        **{k: v for k, v in row.evidence.items() if k in FindingOut.model_fields},
    )


def _insights(db: DbSession, user: User) -> InsightsOut:
    labels = flare_labels(calendar(store.load_history(db, user.id, local_today(user))))
    logged = int((labels == labels).sum())  # NaN != NaN
    rows = store.visible_findings(db, user.id)
    ready = logged >= Config().min_days
    shown = [_finding_out(r) for r in rows] if ready else []
    return InsightsOut(
        ready=ready, logged_days=logged, days_needed=Config().min_days,
        flare_days=int(labels[labels == labels].sum()),
        computed_at=max((r.computed_at for r in rows), default=None),
        triggers=[f for f in shown if f.kind == "trigger"],
        helpers=[f for f in shown if f.kind == "helper"],
    )


@router.get("/triggers", response_model=InsightsOut)
def get_triggers(user: CurrentUser, db: DbSession):
    return _insights(db, user)


@router.post("/recompute", response_model=InsightsOut)
def recompute(user: CurrentUser, db: DbSession):
    store.recompute(db, user.id, local_today(user))
    return _insights(db, user)


@router.post("/triggers/{finding_id}/feedback", response_model=FindingOut)
def feedback(finding_id: int, body: FeedbackIn, user: CurrentUser, db: DbSession):
    row = db.get(TriggerFinding, finding_id)
    if row is None or row.user_id != user.id:
        raise ApiError(404, "not_found", "That finding doesn't exist.")
    row.status = body.verdict
    db.commit()
    return _finding_out(row)
