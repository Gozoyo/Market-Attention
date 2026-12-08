"""Frozen ABCD sector budget policy; no price/label or broker side effects."""
import numpy as np
import pandas as pd

EVENT_DISTANCE = 0.10
EVENT_STEP = 0.10
EVENT_MONTH_BUDGET = 0.20
COOLDOWN_SESSIONS = 5

def rank_budget(scores):
    x = pd.Series(scores, dtype=float).dropna().sort_index()
    if len(x) < 5:
        raise ValueError('Insufficient eligible sectors')
    # Average ties: all-constant EN predictions imply equal weighting.
    ranks = x.rank(method='average')
    w = 2.0 * (ranks - 1.0) / (len(x) * (len(x)-1.0))
    if w.max() > .25 + 1e-12 or abs(w.sum()-1) > 1e-10:
        raise ValueError('Sector budget constraint failed')
    return w.to_dict()

def distance(a, b):
    return .5 * sum(abs(a.get(k, 0.) - b.get(k, 0.)) for k in set(a)|set(b))

class BudgetPolicy:
    def __init__(self, events=False):
        self.events = events
        self.book = {}
        self.month = None
        self.budget_month = None
        self.used = 0.
        self.last_update = -10000
        self.previous_delta = None

    def step(self, signal_date, session_index, target, execution_date=None):
        month = str(signal_date)[:7]
        execution_month = str(execution_date or signal_date)[:7]
        if execution_month != self.budget_month:
            self.budget_month, self.used = execution_month, 0.
        delta = {k:target.get(k,0)-self.book.get(k,0) for k in set(target)|set(self.book)}
        dist = distance(target, self.book)
        if month != self.month:
            self.month = month
            self.book = dict(target)
            self.last_update = session_index
            self.previous_delta = None
            return dict(changed=True, reason='monthly', distance=dist, migrated=dist)
        change = dict(changed=False, reason='none', distance=dist, migrated=0.)
        aligned = self.previous_delta is not None and sum(v*self.previous_delta.get(k,0) for k,v in delta.items()) > 0
        armed = dist >= EVENT_DISTANCE-1e-12
        if (self.events and armed and aligned and session_index-self.last_update >= COOLDOWN_SESSIONS
                and self.used < EVENT_MONTH_BUDGET-1e-12):
            amount = min(dist, EVENT_STEP, EVENT_MONTH_BUDGET-self.used)
            fraction = amount / dist
            self.book = {k:self.book.get(k,0)+fraction*v for k,v in delta.items()}
            self.book = {k:v for k,v in self.book.items() if v > 1e-12}
            self.used += amount
            self.last_update = session_index
            change.update(changed=True, reason='event', migrated=amount)
            self.previous_delta = None
        else:
            self.previous_delta = delta if armed else None
        return change
