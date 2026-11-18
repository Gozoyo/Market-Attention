"""Sizing shared by the quoted options and equity-delta comparison."""

HEDGES = {
    "B5_VOL": ("spread", "volatility", False),
    "B5": ("spread", "quarterly", False),
    "H95": ("put", "monthly", False),
    "PUT12": ("put", "monthly", False),
    "PUT24": ("put", "monthly", False),
    "HD95": ("put", "monthly", True),
    "H95_X1": ("put", "X1", False),
    "H95_O1": ("put", "O1", False),
    "H95_X3": ("put", "X3", False),
}
ANNUAL_GROSS_BUDGET = .012
CONTRACT_SIZE = 100
FEE = .65


def target_count(kind, schedule, nav, spot, long_ask, beta, equity,
                 outstanding, remaining_budget, stress=0., annual_budget=None):
    if min(nav, spot, long_ask, beta, equity) <= 0:
        return 0
    # Do not exceed the beta-adjusted notional of the sleeve.
    if schedule == "volatility":
        return max(0, int(stress * beta * equity * nav / (spot * CONTRACT_SIZE) - outstanding))
    frequency = 4 if kind == "spread" else 12
    budget = ANNUAL_GROSS_BUDGET if annual_budget is None else annual_budget
    premium_cap = min(budget * nav / frequency, remaining_budget)
    budget_count = int(premium_cap / (CONTRACT_SIZE * long_ask + FEE))
    beta_count = int(beta * equity * nav / (spot * CONTRACT_SIZE))
    return max(0, min(budget_count, beta_count - outstanding))


def stock_delta_cut(contract_delta, quantity, nav, spot, beta):
    # Dollar sensitivity to 1% SPY movement, divided by the equity sleeve beta.
    if min(nav, spot, beta) <= 0:
        return 0.
    return max(0., -contract_delta * quantity * CONTRACT_SIZE * spot / (nav * beta))
