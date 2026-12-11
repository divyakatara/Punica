"""Score trigger detection methods against the planted truth in simulated users."""

from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np

from app.services.conflicts import ShelfItem, check_shelf
from app.services.triggers.engine import analyze
from app.services.triggers.features import LAGS, calendar, lagged, lifestyle_series, product_series
from app.services.triggers.outcome import flare_labels
from app.services.triggers.simulate import SimUser
from app.services.triggers.types import Config, History

TOP_K = 3
Ref = tuple[str, str]


@dataclass
class Prediction:
    refs: set[Ref]  # every factor this prediction names (a group is indistinguishable)
    lag: int | None = None
    confidence: str | None = None


Method = Callable[[SimUser, History], list[Prediction]]


def engine_method(config: Config = Config()) -> Method:
    def run(_: SimUser, history: History) -> list[Prediction]:
        return [Prediction({(f.type, f.key) for f in [finding.factor, *finding.aliases]},
                           finding.lag_days, finding.confidence)
                for finding in analyze(history, config).triggers]
    return run


def _product_refs(history: History, product_id: int) -> set[Ref]:
    """Baselines get credit for a product if it merely contains the planted ingredient or class."""
    product = history.products[product_id]
    refs = {("product", str(product_id))}
    for ingredient in product.ingredients:
        refs.add(("ingredient", ingredient.inci_name))
        refs |= {("class", c) for c in ingredient.classes}
    return refs


def _days_used(history: History, product_id: int) -> int:
    return sum(1 for d in history.days if d.products and product_id in d.products)


def conflict_rule_method(user: SimUser, history: History) -> list[Prediction]:
    """Naive baseline: blame every product that takes part in an ingredient-conflict rule."""
    items = [ShelfItem(p.id, p.name, user.categories[p.id], frozenset(c for i in p.ingredients for c in i.classes))
             for p in history.products.values()]
    flagged = {pid for conflict in check_shelf(items) for pid in conflict.product_ids}
    return [Prediction(_product_refs(history, pid))
            for pid in sorted(flagged, key=lambda pid: -_days_used(history, pid))]


def most_used_method(_: SimUser, history: History) -> list[Prediction]:
    """Naive baseline: blame whatever is used most."""
    return [Prediction(_product_refs(history, pid))
            for pid in sorted(history.products, key=lambda pid: -_days_used(history, pid))]


def raw_ratio_method(_: SimUser, history: History) -> list[Prediction]:
    """Naive correlation: rank every factor by its raw flare-rate ratio, with no statistics."""
    days = calendar(history)
    flares = flare_labels(days)
    ranked = []
    for item in product_series(history, days) + lifestyle_series(days):
        best = None
        for lag in LAGS:
            column = lagged(item.values, lag)
            exposed = (column == 1) & ~np.isnan(flares)
            unexposed = (column == 0) & ~np.isnan(flares)
            if exposed.sum() >= 3 and unexposed.sum() >= 3:
                ratio = (flares[exposed].mean() + 0.01) / (flares[unexposed].mean() + 0.01)
                if ratio > 1 and (best is None or ratio > best[0]):
                    best = (ratio, lag)
        if best:
            ranked.append((best[0], Prediction({(f.type, f.key) for f in item.factors}, best[1])))
    return [prediction for _, prediction in sorted(ranked, key=lambda pair: -pair[0])]


@dataclass
class Scores:
    true_positives: int = 0
    predictions: int = 0
    planted: int = 0
    exact_lag: int = 0
    clean_users: int = 0
    clean_users_flagged: int = 0
    group_sizes: list[int] = field(default_factory=list)
    by_type: dict[str, list[int]] = field(default_factory=dict)  # type -> [found, planted]
    by_confidence: dict[str, list[int]] = field(default_factory=dict)  # level -> [correct, shown]

    @property
    def precision(self) -> float:
        return self.true_positives / self.predictions if self.predictions else 0.0

    @property
    def recall(self) -> float:
        return self.true_positives / self.planted if self.planted else 0.0

    @property
    def f1(self) -> float:
        total = self.precision + self.recall
        return 2 * self.precision * self.recall / total if total else 0.0

    @property
    def lag_accuracy(self) -> float:
        return self.exact_lag / self.true_positives if self.true_positives else 0.0

    @property
    def false_positive_rate(self) -> float:
        return self.clean_users_flagged / self.clean_users if self.clean_users else 0.0


def evaluate(users: list[SimUser], method: Method, n_days: int | None = None) -> Scores:
    """Top-3 scoring. `n_days` truncates every history; otherwise each user's own length is used."""
    scores = Scores()
    for user in users:
        history = user.truncated(n_days or user.n_days)
        truth = {(t.type, t.key): t for t in user.planted}
        predictions = [p for p in method(user, history)
                       if p.refs & truth.keys() or not p.refs & user.neutral][:TOP_K]
        remaining = dict(truth)
        for prediction in predictions:
            hit = next((ref for ref in remaining if ref in prediction.refs), None)
            if hit:
                trigger = remaining.pop(hit)
                scores.true_positives += 1
                scores.exact_lag += prediction.lag == trigger.lag
                scores.group_sizes.append(len(prediction.refs))
            if prediction.confidence:
                level = scores.by_confidence.setdefault(prediction.confidence, [0, 0])
                level[0] += hit is not None
                level[1] += 1
        scores.predictions += len(predictions)
        scores.planted += len(truth)
        for ref in truth:
            tally = scores.by_type.setdefault(ref[0], [0, 0])
            tally[0] += ref not in remaining
            tally[1] += 1
        if not truth:
            scores.clean_users += 1
            scores.clean_users_flagged += bool(predictions)
    return scores
