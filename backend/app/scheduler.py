"""The in-process job that sends expiry pushes. Good enough for a single server."""

import logging
from datetime import UTC, datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import Settings
from app.db import SessionLocal
from app.services.push import send_due_pushes

logger = logging.getLogger("punica")


def check_expiries() -> None:
    try:
        with SessionLocal() as db:
            sent = send_due_pushes(db, datetime.now(UTC))
        if sent:
            logger.info("Sent %s expiry reminder(s)", sent)
    except Exception:  # a failed run must not stop later ones
        logger.exception("Expiry check failed")


def start_scheduler(settings: Settings) -> BackgroundScheduler | None:
    """Hourly, so each user's reminders go out on their own morning. None if push is not set up."""
    if not (settings.scheduler_enabled and settings.push_configured):
        return None
    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(check_expiries, "interval", hours=1, next_run_time=datetime.now(UTC) + timedelta(seconds=30),
                      max_instances=1, coalesce=True)
    scheduler.start()
    return scheduler
