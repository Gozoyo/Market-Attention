"""Frozen signal rules shared by cloud execution and offline feature preparation."""
from collections import deque
from datetime import date
import math
import numpy as np

RULES = {
    **{key: (1, (key,)) for key in ("M1", "M2", "M3", "M4", "M5", "O1", "O2", "O3", "C1", "C2", "TREND50")},
    "X1": (2, ("M1", "M3")),
    "X2_DOLLAR": (2, ("M1", "M3", "M4")),
    "X2_GAS": (2, ("M1", "M3", "M5")),
    "X2_ALL": (3, ("M1", "M3", "M4", "M5")),
    "X3": (3, ("M1", "M3", "O1")),
    "X4": (2, ("C1", "C2")),
    "X5": (3, ("M1", "M3", "C1")),
    "X6_SKEW": (3, ("M1", "M3", "O2")),
    "X6_PROB": (3, ("M1", "M3", "O3")),
    "X7": (3, ("M1", "M3", "TREND50")),
    "M2_TREND": (2, ("M2", "TREND50")),
}


def evaluate(candidate, flags):
    """Require every constituent to be known, even when a partial vote would suffice."""
    votes, keys = RULES[candidate]
    values = [flags.get(k) for k in keys]
    if any(x is None for x in values):
        return None
    return sum(values) >= votes


class Percentile:
    def __init__(self):
        self.prior = deque(maxlen=756)

    def observe(self, session, value):
        while self.prior and (session - self.prior[0][0]).days > 1096:
            self.prior.popleft()
        # Threshold excludes the current observation. NaNs never enter the reference sample.
        threshold = float(np.quantile([v for _, v in self.prior], .8)) if len(self.prior) >= 252 else None
        if value is None or not math.isfinite(value):
            return None
        self.prior.append((session, value))
        return value > threshold if threshold is not None else None


def weighted_correlation(returns, weights):
    """(Portfolio variance - diagonal variance) / volatility-weighted pair mass."""
    x, w = np.asarray(returns, float), np.asarray(weights, float)
    if (x.shape != (21, len(w)) or len(w) < 2 or not np.isfinite(x).all()
            or not np.isfinite(w).all() or (w < 0).any()):
        return None
    sd = x.std(axis=0, ddof=1)
    a = w * sd
    diagonal = float(a @ a)
    cross = float(a.sum() ** 2 - diagonal)
    if cross <= 1e-16:
        return None
    return float(np.clip(((x @ w).var(ddof=1) - diagonal) / cross, -1.0, 1.0))


def training_seed(history, before):
    """Scout rows are labeled with the execution session; avoid overlapping course observations."""
    state = Percentile()
    for d, v in history:
        session = date.fromisoformat(d)
        if session >= before:
            break
        state.observe(session, v)
    return state
