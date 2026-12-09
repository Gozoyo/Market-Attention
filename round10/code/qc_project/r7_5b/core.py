"""Round 7, 7.5-B: the logic of the rulebook v2 protection layers (pure Python; the same file runs on QC and locally).

The F1 engine gives the 15 target weights of each month (base, before volatility scaling) and the composite-score ranking (order).
This file only does three things: layer 2 (a stock leaves on a confirmed down state: the three ways M / D / R), layer 1 (total
exposure capped at 50% when SPY is down), and the target weights of the two layers together.
It does not place orders; orders are placed in main.py with F1's own rebalance().

state_of(sym) returns 'up' / 'range' / 'down', or None when not ready (not counted as down).
"""

CAP = 0.50
# Rulebook v2, section 6: id -> (layer 1, way of layer 2)
VERSIONS = {
    'V2-0': (False, None),
    'V2-1': (True, None),
    'V2-2M': (True, 'M'),
    'V2-2D': (True, 'D'),
    'V2-2R': (True, 'R'),
    'V2-L2M': (False, 'M'),
    'V2-L2D': (False, 'D'),
}


class Slot:
    """One slot F1 selected this month: the stock originally selected (base), the F1 target weight w (before volatility scaling), and who is in it now, occ (None = empty, the money is in BIL)."""
    __slots__ = ('base', 'w', 'occ', 'why')

    def __init__(self, base, w):
        self.base, self.w, self.occ, self.why = base, w, base, 'F1'


class Layers:
    def __init__(self, ver, cap=CAP):
        self.l1, self.l2 = VERSIONS[ver]
        self.ver, self.cap = ver, cap
        self.slots, self.order = [], []
        self.cap_on, self.kappa = False, 1.0

    # ---- monthly rebalance: F1 gives new target weights ----
    def rebuild(self, base, order, state_of, tradable):
        """base: {sym: w} (F1 target weights, before volatility scaling); order: the candidate pool from the highest composite score down; returns the slots blocked by layer 2."""
        self.slots = [Slot(s, w) for s, w in base.items()]
        self.order = list(order)
        blocked = []
        if self.l2:
            for sl in self.slots:
                if state_of(sl.base) == 'down':
                    sl.occ = None
                    sl.why = 'blocked'
                    blocked.append(sl)
            if self.l2 == 'R':
                for sl in blocked:
                    self.refill(sl, state_of, tradable)
        return blocked

    def taken(self):
        return {sl.occ for sl in self.slots if sl.occ is not None} | {sl.base for sl in self.slots}

    def refill(self, sl, state_of, tradable):
        """Way R: slot sl has become empty; take from the composite-score ranking the next stock that is "not held, not in the down state, tradable"."""
        have = self.taken()
        for s in self.order:
            if s in have or not tradable(s) or state_of(s) == 'down':
                continue
            sl.occ, sl.why = s, 'replace'
            return s
        sl.occ, sl.why = None, 'empty'
        return None

    # ---- every day ----
    def l2_day(self, active, state_of, tradable):
        """Stock layer: returns a list of events. active(sym) = held now (or with an order placed today to hold it).

        exit: the stock in a slot is confirmed down and is sold; M and D leave the slot empty, R replaces it with the next one.
        enter (D only): the slot is empty and base is no longer in the down state; base is bought back at the F1 target weight.
        """
        out = []
        if not self.l2:
            return out
        for sl in self.slots:
            if sl.occ is None or not active(sl.occ) or state_of(sl.occ) != 'down':
                continue
            old = sl.occ
            sl.occ, sl.why = None, 'sold'
            new = self.refill(sl, state_of, tradable) if self.l2 == 'R' else None
            out.append(('exit', sl, old, new))
        if self.l2 == 'D':
            for sl in self.slots:
                if sl.occ is None and state_of(sl.base) != 'down' and tradable(sl.base):
                    sl.occ, sl.why = sl.base, 'rebuy'
                    out.append(('enter', sl, None, sl.base))
        return out

    def l1_change(self, spy_down):
        """Market layer: returns (whether the cap state changed)."""
        new = bool(self.l1 and spy_down)
        changed = new != self.cap_on
        self.cap_on = new
        return changed

    # ---- target weights ----
    def eff_total(self, scale):
        return sum(sl.w for sl in self.slots if sl.occ is not None) * scale

    def kappa_now(self, scale):
        """Compression factor of the cap: stocks are pressed down to 50% only if their total is still above 50% after layer 2; otherwise 1."""
        t = self.eff_total(scale)
        return self.cap / t if self.cap_on and t > self.cap else 1.0

    def weights(self, scale):
        out = {}
        for sl in self.slots:
            if sl.occ is not None:
                out[sl.occ] = out.get(sl.occ, 0.0) + sl.w * scale * self.kappa
        return out

    def n_empty(self):
        return sum(sl.occ is None for sl in self.slots)
