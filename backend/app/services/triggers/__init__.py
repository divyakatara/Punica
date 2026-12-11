"""Personal breakout-trigger detection.

Pipeline: history -> daily exposure features and flare labels -> Bayesian screening per factor
and lag -> L2 logistic adjustment -> ranked findings. Everything here is pure (no database);
`store.py` is the only module that touches it. See docs/BENCHMARK.md for how it is evaluated.

A finding is an association in one person's logs. It is not evidence of cause.
"""

from app.services.triggers.engine import analyze
from app.services.triggers.types import Analysis, Config, DayRecord, Finding, History, ProductInfo

__all__ = ["Analysis", "Config", "DayRecord", "Finding", "History", "ProductInfo", "analyze"]
