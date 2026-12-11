"""Layer 1: Beta-Binomial comparison of flare risk with and without an exposure.

Flare probability after exposure (p1) and without it (p0) each get a weak Beta prior centred on
the person's overall flare rate, so a factor seen three times cannot look dramatic on its own.
"""

import numpy as np
from scipy.special import betainc

_EDGES = np.linspace(0.0, 1.0, 401)


def posterior_params(flares: np.ndarray, days: np.ndarray, base_rate: float, strength: float):
    return flares + strength * base_rate, days - flares + strength * (1 - base_rate)


def prob_greater(a1, b1, a0, b0) -> np.ndarray:
    """P(p1 > p0) for independent Beta variables, vectorised over many tests.

    Integrates F0 against the probability mass of p1 in each bin, which stays accurate when a
    Beta density spikes at 0 or 1.
    """
    a1, b1, a0, b0 = (np.atleast_1d(v).astype(float)[:, None] for v in (a1, b1, a0, b0))
    mass1 = np.diff(betainc(a1, b1, _EDGES), axis=1)
    midpoints = (_EDGES[:-1] + _EDGES[1:]) / 2
    return np.clip(np.sum(mass1 * betainc(a0, b0, midpoints), axis=1), 0.0, 1.0)


def risk_ratio_interval(a1, b1, a0, b0, rng: np.random.Generator, samples: int = 4000):
    """Posterior median and 90% credible interval of p1 / p0."""
    ratio = rng.beta(a1, b1, samples) / np.maximum(rng.beta(a0, b0, samples), 1e-9)
    low, mid, high = np.quantile(ratio, [0.05, 0.5, 0.95])
    return float(mid), float(low), float(high)


def benjamini_hochberg(p_values: np.ndarray, q: float) -> np.ndarray:
    """Boolean mask of discoveries with the false discovery rate held at q."""
    passed = np.zeros(len(p_values), dtype=bool)
    if not len(p_values):
        return passed
    order = np.argsort(p_values)
    below = p_values[order] <= q * np.arange(1, len(p_values) + 1) / len(p_values)
    if below.any():
        passed[order[: np.nonzero(below)[0].max() + 1]] = True
    return passed


MIN_SHIFT = 4  # shifts of 0-3 days would still line up with the lags being tested


def family_wise_p(columns: np.ndarray, flares: np.ndarray, base_rate: float, strength: float,
                  min_exposed: int, min_unexposed: int, sign: int) -> np.ndarray:
    """Chance that *any* of the tests would look this strong if flares were unrelated to them.

    Max-statistic permutation test: the flare series is rotated in time, which keeps its streaks
    but breaks its link to the exposures, and the strongest statistic over all tests is recorded
    for every rotation. This accounts for the many, overlapping tests run on one person.
    `columns` is days x tests; `sign` is +1 for raised risk and -1 for lowered risk.
    """
    exposed, unexposed = (columns == 1).T.astype(float), (columns == 0).T.astype(float)
    days = len(flares)
    shifts = [0, *range(MIN_SHIFT, days - MIN_SHIFT + 1)]
    rotated = np.column_stack([np.roll(flares, s) for s in shifts])
    known, flared = (~np.isnan(rotated)).astype(float), np.nan_to_num(rotated)

    def moments(group: np.ndarray):
        n, hits = group @ known, group @ flared
        mean = (hits + strength * base_rate) / (n + strength)
        return n, mean, mean * (1 - mean) / (n + strength + 1)

    n1, mean1, var1 = moments(exposed)
    n0, mean0, var0 = moments(unexposed)
    z = sign * (mean1 - mean0) / np.sqrt(var1 + var0)
    z[(n1 < min_exposed) | (n0 < min_unexposed)] = -np.inf
    null_max = z[:, 1:].max(axis=0)
    return (1 + np.sum(null_max[None, :] >= z[:, 0:1] - 1e-9, axis=1)) / (1 + len(null_max))
