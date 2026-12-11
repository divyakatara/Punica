"""Which days count as a flare, relative to the person's own normal."""

from statistics import median

import numpy as np

from app.services.triggers.types import DayRecord

BASELINE_WINDOW = 28  # previous logged breakout counts that define "normal for you lately"
BASELINE_MIN = 7


def flare_labels(days: list[DayRecord | None]) -> np.ndarray:
    """1.0 flare, 0.0 not, NaN when nothing about the skin was logged.

    A day is a flare if breakouts are at least one above the rolling median, or irritation is
    2+, or the skin score is 2 or lower and at least one below the person's median score.
    """
    counts = [d.breakout_count for d in days if d and d.breakout_count is not None]
    scores = [d.skin_score for d in days if d and d.skin_score is not None]
    overall_count = median(counts) if counts else 0
    usual_score = median(scores) if scores else None

    labels = np.full(len(days), np.nan)
    previous: list[int] = []
    for i, day in enumerate(days):
        if day is None or (day.breakout_count, day.irritation, day.skin_score) == (None, None, None):
            continue
        recent = previous[-BASELINE_WINDOW:]
        baseline = median(recent) if len(recent) >= BASELINE_MIN else overall_count
        labels[i] = float(
            (day.breakout_count is not None and day.breakout_count >= baseline + 1)
            or (day.irritation is not None and day.irritation >= 2)
            or (day.skin_score is not None and day.skin_score <= 2 and day.skin_score <= usual_score - 1)
        )
        if day.breakout_count is not None:
            previous.append(day.breakout_count)
    return labels
