"""Layer 2: L2-regularised logistic regression, so candidates compete to explain the flares."""

import numpy as np
from sklearn.linear_model import LogisticRegression

# Common causes that are always adjusted for, taken from the previous day.
CONFOUNDERS = ("stress_high", "short_sleep", "cycle:luteal", "cycle:menstrual")


def adjusted_log_odds(columns: list[np.ndarray], flares: np.ndarray, alpha: float) -> np.ndarray:
    """One adjusted coefficient per column. Unknown values are filled with the column mean."""
    known = ~np.isnan(flares)
    y = flares[known]
    if not columns or len(np.unique(y)) < 2:
        return np.zeros(len(columns))
    x = np.vstack([column[known] for column in columns]).T
    means = np.array([np.mean(col[~np.isnan(col)]) if (~np.isnan(col)).any() else 0.0 for col in x.T])
    x = np.where(np.isnan(x), means, x)
    model = LogisticRegression(alpha=alpha, max_iter=1000).fit(x, y)
    return model.coef_[0]
