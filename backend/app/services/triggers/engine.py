"""Put the layers together and rank what comes out."""

from dataclasses import dataclass

import numpy as np

from app.services.triggers import adjust, screening
from app.services.triggers.features import LAGS, FactorSeries, calendar, lagged, lifestyle_series, product_series
from app.services.triggers.outcome import flare_labels
from app.services.triggers.types import Analysis, Config, Finding, History

SIMILAR_OVERLAP = 0.75  # Jaccard overlap above which two findings are folded together
TIMELINE_DAYS = 60


@dataclass
class _Test:
    series: int
    lag: int
    column: np.ndarray
    exposed_days: int
    exposed_flares: int
    unexposed_days: int
    unexposed_flares: int


def _tests(series: list[FactorSeries], flares: np.ndarray, config: Config) -> list[_Test]:
    """Every factor and lag with enough days on both sides to compare."""
    tests = []
    known = ~np.isnan(flares)
    for index, item in enumerate(series):
        for lag in LAGS:
            column = lagged(item.values, lag)
            exposed, unexposed = known & (column == 1), known & (column == 0)
            n1, n0 = int(exposed.sum()), int(unexposed.sum())
            if n1 >= config.min_exposed and n0 >= config.min_unexposed:
                tests.append(_Test(index, lag, column, n1, int(flares[exposed].sum()),
                                   n0, int(flares[unexposed].sum())))
    return tests


def _overlap(a: np.ndarray, b: np.ndarray) -> float:
    both = ~np.isnan(a) & ~np.isnan(b)
    union = np.sum(both & ((a == 1) | (b == 1)))
    return float(np.sum(both & (a == 1) & (b == 1)) / union) if union else 0.0


def _timeline(days, values: np.ndarray, flares: np.ndarray, first_date) -> list[dict]:
    start = max(0, len(days) - TIMELINE_DAYS)
    return [
        {
            "date": (first_date + np.timedelta64(i, "D")).astype(str),
            "exposed": None if np.isnan(values[i]) else bool(values[i]),
            "flare": None if np.isnan(flares[i]) else bool(flares[i]),
        }
        for i in range(start, len(days))
    ]


def analyze(history: History, config: Config = Config(), seed: int = 0) -> Analysis:
    days = calendar(history)
    flares = flare_labels(days)
    known = ~np.isnan(flares)
    logged, flare_days = int(known.sum()), int(np.nansum(flares))
    if logged < config.min_days:
        return Analysis(ready=False, logged_days=logged, flare_days=flare_days)
    analysis = Analysis(ready=True, logged_days=logged, flare_days=flare_days)
    if flare_days == 0 or flare_days == logged:
        return analysis  # no contrast to learn from

    series = product_series(history, days) + lifestyle_series(days)
    tests = _tests(series, flares, config)
    if not tests:
        return analysis

    base_rate = flare_days / logged
    counts = np.array([[t.exposed_flares, t.exposed_days, t.unexposed_flares, t.unexposed_days] for t in tests])
    a1, b1 = screening.posterior_params(counts[:, 0], counts[:, 1], base_rate, config.prior_strength)
    a0, b0 = screening.posterior_params(counts[:, 2], counts[:, 3], base_rate, config.prior_strength)
    raises = screening.prob_greater(a1, b1, a0, b0)
    first_date = np.datetime64(min(d.date for d in history.days), "D")
    rng = np.random.default_rng(seed)
    columns = np.column_stack([t.column for t in tests])

    suspects: set = set()  # a factor already listed as a suspect is never also a helper
    for kind, probability in (("trigger", raises), ("helper", 1 - raises)):
        p = 1 - probability
        sign = 1 if kind == "trigger" else -1
        discovery = screening.benjamini_hochberg(p, config.fdr_q)
        family = screening.family_wise_p(columns, flares, base_rate, config.prior_strength,
                                         config.min_exposed, config.min_unexposed, sign)
        shown_by_family = family <= config.show_family_p
        # Two different guards: the permutation test and false-discovery control must agree.
        gate = {"family": shown_by_family, "bh": discovery, "both": shown_by_family & discovery,
                "posterior": p <= config.show_p}[config.gate]

        # Keep each factor's most convincing lag.
        best: dict[int, int] = {}
        for i, test in enumerate(tests):
            weight = config.any_lag_penalty if test.lag == 0 else 1.0
            if p[i] > config.candidate_p:
                continue
            current = best.get(test.series)
            if current is None or p[i] * weight < p[current] * (config.any_lag_penalty if tests[current].lag == 0 else 1):
                best[test.series] = i
        candidates = sorted(best.values(), key=lambda i: p[i])[:25]
        if not candidates:
            continue

        coefficients = None
        if config.adjust:
            chosen = {series[tests[i].series].factors[0].key for i in candidates}
            extra = [lagged(s.values, 1) for s in series
                     if s.factors[0].key in adjust.CONFOUNDERS and s.factors[0].key not in chosen
                     and not np.isnan(s.values).all()]
            coefficients = adjust.adjusted_log_odds(
                [tests[i].column for i in candidates] + extra, flares, config.regularisation_alpha)

        found: list[tuple[Finding, np.ndarray]] = []
        for position, i in enumerate(candidates):
            test = tests[i]
            ratio, low, high = screening.risk_ratio_interval(a1[i], b1[i], a0[i], b0[i], rng)
            adjusted = None if coefficients is None else float(coefficients[position])
            strength = sign * (adjusted if adjusted is not None else np.log(ratio))
            ratio_towards = ratio if kind == "trigger" else 1 / ratio
            # A helper is judged on the flares that happened without it.
            support = test.exposed_flares if kind == "trigger" else test.unexposed_flares
            if (not gate[i] or ratio_towards < config.min_risk_ratio
                    or strength < config.min_adjusted_log_odds or support < config.min_exposed_flares):
                continue

            if family[i] <= config.high_family_p and support >= config.min_exposed_flares + 1:
                confidence = "high"
            elif family[i] <= config.medium_family_p:
                confidence = "medium"
            else:
                confidence = "low"

            item = series[test.series]
            if item.factors[0] in suspects:
                continue
            found.append((Finding(
                kind=kind, factor=item.factors[0], aliases=item.factors[1:], similar=[], lag_days=test.lag,
                exposed_days=test.exposed_days, exposed_flares=test.exposed_flares,
                unexposed_days=test.unexposed_days, unexposed_flares=test.unexposed_flares,
                total_flares=test.exposed_flares + test.unexposed_flares,
                probability=float(probability[i]), risk_ratio=ratio, risk_ratio_low=low, risk_ratio_high=high,
                adjusted_odds_ratio=None if adjusted is None else float(np.exp(adjusted)),
                confidence=confidence,
                score=float(-np.log10(max(p[i], 1e-6)) * strength),
                timeline=_timeline(days, item.values, flares, first_date),
            ), item.values))

        kept: list[tuple[Finding, np.ndarray]] = []
        for finding, values in sorted(found, key=lambda pair: -pair[0].score):
            twin = next((k for k, other in kept if _overlap(values, other) >= SIMILAR_OVERLAP), None)
            if twin:
                twin.similar.append(finding.factor.label)
            else:
                kept.append((finding, values))
        limit = config.max_triggers if kind == "trigger" else config.max_helpers
        reported = [finding for finding, _ in kept[:limit]]
        suspects |= {finding.factor for finding in reported}
        setattr(analysis, f"{kind}s", reported)
    return analysis
