"""Pure calculations for the faster-protection experiments."""
import numpy as np


def ewma_annual_volatility(prices, weights, decay):
    prices = np.asarray(prices, dtype=float)
    weights = np.asarray(weights, dtype=float)
    if prices.ndim != 2 or prices.shape[0] != 253 or prices.shape[1] != len(weights):
        return None
    if not np.isfinite(prices).all() or (prices <= 0).any() or not np.isfinite(weights).all():
        return None
    if not 0 < decay < 1:
        raise ValueError("EWMA decay must be between zero and one")
    returns = (prices[1:] / prices[:-1] - 1.0) @ weights
    if len(returns) != 252 or not np.isfinite(returns).all():
        return None
    variance = float(np.mean(returns[:21] ** 2))
    for value in returns[21:]:
        variance = decay * variance + (1.0 - decay) * float(value * value)
    return float(np.sqrt(252.0 * max(variance, 0.0)))


def drawdown_state(defensive, recovery_count, drawdown, threshold,
                   recovery_fraction=0.5, recovery_sessions=5):
    """Update defensive state using strict, consecutive recovery closes."""
    if not 0 < recovery_fraction <= 1 or recovery_sessions < 1:
        raise ValueError("Recovery fraction and session count must be positive")
    if not defensive:
        if drawdown >= threshold:
            return True, 0, True, False
        return False, 0, False, False
    if drawdown + 1e-12 < threshold * recovery_fraction:
        recovery_count += 1
        if recovery_count >= recovery_sessions:
            return False, 0, False, True
        return True, recovery_count, False, False
    return True, 0, False, False
