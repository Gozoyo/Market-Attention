"""Round 4 strategy (docs/09_round4_protocol.md): the most-traded S&P 500 names, a per-stock trend switch,
and a portfolio risk layer. One class covers the whole training grid; each argument is one
pre-registered design dimension.

Monthly (last trading day, fill at the next close):
  1. List. Rank S&P 500 members with >= 252 days of history by 63-day average dollar volume;
     one slot per issuer (share classes deduplicated). Hold the top `n`. With `buffer` > 0 a
     listed name stays until its rank passes n + buffer (Novy-Marx & Velikov banding; the grid
     uses buffer = n, their 10%/20% rule).
  2. Base weights over the list: "ew" 1/n; "sqrtdv" proportional to sqrt(dollar volume);
     "dv" proportional to dollar volume, capped at 3/n; "ivol" proportional to 1/(63-day vol).
Switch (monthly, or every second Friday too with recheck="2W"; weights stay fixed in between):
  3. Each listed name gets a multiplier m in [0, 1] from its own trend:
       ("tsmom", L, "zero")  m = 1 if the L-day return > 0            (Moskowitz-Ooi-Pedersen)
       ("tsmom", L, "tbill") m = 1 if it beats the T-bill over L days (Antonacci absolute momentum)
       ("13612w",)           m = 1 if 12 r1 + 4 r3 + 2 r6 + r12 > 0   (Keller-Keuning VAA)
       ("vote",)             m = share of {1, 3, 12}-month returns > 0 (Hurst-Ooi-Pedersen)
       ("sma10m",)           m = 1 if close > mean of the last 10 month-end closes (Faber)
       ("hyst", L, h)        on/off with a band: off below -h, back on above +h
       ("none",)             m = 1
  4. The switched-off part of each base weight goes to `dest`: "cash" (T-bills); "redistribute"
     (to the names still on, pro rata, each capped at 1.5x its base weight, rest to cash); or
     "spy" (SPY while SPY is above its 10-month SMA, else cash).
Risk layer (checked every day, trades only when the scale moves by more than 10 points of NAV):
  5. vt = 0.20 / 0.15 / 0.12: scale all positions by min(1, vt / realized vol of the current
     portfolio over the last 21 days) (Moreira & Muir; a VaR limit in volatility form).
     dd = True: drawdown limit, half the scale while NAV is more than 8% below its 126-day high.
     The scale never exceeds 1: no leverage.
Robustness options (not part of the grid): `offset` rebalances `offset` trading days before
month end; `delay` = 1 fills one day later than usual (signal at t, fill at the close of t+2)."""
import numpy as np

from engine import Strategy
from megamomentum import dollar_volume_63
from strategies import Panel
from universe import dedupe, share_class_group

BAND = 0.10      # risk-layer trade threshold, fraction of NAV
VT_WIN = 21      # realized-vol window (days)
DD_WIN, DD_LIMIT, DD_SCALE = 126, 0.08, 0.5


class Rotation4(Strategy):
    family = "most-traded large caps + per-stock trend switch + risk layer"
    reproduction = "own design (round 4)"

    def __init__(self, name, rf, n=20, weight="ew", buffer=0, switch=("tsmom", 126, "zero"),
                 recheck="M", dest="cash", vt=None, dd=False, offset=0, delay=0):
        self.name, self.rf = name, rf
        self.n, self.weight, self.buffer, self.switch = n, weight, buffer, tuple(switch)
        self.recheck, self.dest, self.vt, self.dd = recheck, dest, vt, dd
        self.offset, self.delay = offset, delay
        self.source = ("own design; components: Moskowitz-Ooi-Pedersen / Antonacci time-series momentum, "
                       "Keller-Keuning 13612W, Faber 10-month SMA, Novy-Marx-Velikov banding, Moreira-Muir vol scaling")
        self.rules = self.__doc__

    def prepare(self, mkt):
        super().prepare(mkt)
        self.pn = pn = Panel.of(mkt)
        dollar_volume_63(pn)
        if not hasattr(pn, "ret0"):
            pn.ret0 = np.nan_to_num(pn.ret)
        self.group = share_class_group(mkt)
        self.tb = np.cumprod(1.0 + self.rf)               # T-bill index
        self.me = np.flatnonzero(mkt.month_end)
        self.rebal = np.zeros(mkt.T, bool)
        self.rebal[np.clip(self.me - self.offset, 0, None)] = True
        self.queue = []
        we = np.flatnonzero(mkt.week_end)
        self.biweekly = np.zeros(mkt.T, bool)
        self.biweekly[we[::2]] = True
        self.spy = mkt.idx("SPY")
        self.lst = np.array([], dtype=int)
        self.b = np.array([])                             # base weights of the list
        self.state = {}                                   # hysteresis on/off by column
        self.m = None
        self.base = np.zeros(mkt.N)
        self.scale = 1.0
        self.navs = []
        self.started = False

    # -- monthly list and base weights -------------------------------------------------------
    def _rebuild(self, t):
        pn, n = self.pn, self.n
        el = pn.eligible(t, 252)
        dv = np.where(el, pn.dv63[t], -np.inf)
        order = np.argsort(-dv, kind="stable")
        order = order[np.isfinite(dv[order])]
        ranked = dedupe(order[: 3 * n + 3 * self.buffer + 10], self.group)
        rank = {j: r for r, j in enumerate(ranked)}
        if self.buffer and len(self.lst):
            keep = [j for j in self.lst if rank.get(j, 10 ** 9) < n + self.buffer]
            keep = sorted(keep, key=lambda j: rank[j])[:n]
            fill = [j for j in ranked if j not in set(keep)][: n - len(keep)]
            lst = np.array(sorted(keep + fill, key=lambda j: rank[j]), dtype=int)
        else:
            lst = ranked[:n]
        x = pn.dv63[t, lst]
        if self.weight == "ew":
            b = np.full(len(lst), 1.0 / n)
        elif self.weight == "sqrtdv":
            b = np.sqrt(x) / np.sqrt(x).sum() * len(lst) / n
        elif self.weight == "dv":
            b = _cap(x / x.sum(), 3.0 / n) * len(lst) / n
        elif self.weight == "ivol":
            v = pn.ret0[t - 62:t + 1, lst].std(0) + 1e-6
            b = (1 / v) / (1 / v).sum() * len(lst) / n
        else:
            raise ValueError(self.weight)
        self.lst, self.b = lst, b
        self.state = {j: v for j, v in self.state.items() if j in set(lst.tolist())}

    # -- per-stock switch ---------------------------------------------------------------------
    def _ret(self, t, L, cols):
        P = self.pn.P
        return P[t, cols] / P[t - L, cols] - 1

    def _switch(self, t):
        cols, sw = self.lst, self.switch
        kind = sw[0]
        if kind == "none":
            return np.ones(len(cols))
        if kind == "tsmom":
            r = self._ret(t, sw[1], cols)
            thr = self.tb[t] / self.tb[t - sw[1]] - 1 if sw[2] == "tbill" else 0.0
            return (r > thr).astype(float)
        if kind == "13612w":
            s = 12 * self._ret(t, 21, cols) + 4 * self._ret(t, 63, cols) + 2 * self._ret(t, 126, cols) + self._ret(t, 252, cols)
            return (s > 0).astype(float)
        if kind == "vote":
            return np.mean([self._ret(t, L, cols) > 0 for L in (21, 63, 252)], axis=0)
        if kind == "sma10m":
            me = self.me[self.me <= t][-10:]
            return (self.pn.P[t, cols] > self.pn.P[me][:, cols].mean(0)).astype(float)
        if kind == "hyst":
            r = self._ret(t, sw[1], cols)
            h = sw[2]
            m = np.empty(len(cols))
            for i, j in enumerate(cols):
                on = self.state.get(j, r[i] > 0)
                on = (r[i] >= -h) if on else (r[i] > h)
                self.state[j] = on
                m[i] = float(on)
            return m
        raise ValueError(sw)

    def _base(self, t, m):
        w = np.zeros(self.mkt.N)
        risky = self.b * m
        off = float((self.b * (1 - m)).sum())
        if off > 1e-12 and self.dest == "redistribute" and risky.sum() > 0:
            cap = 1.5 * self.b - risky
            add = np.minimum(off * risky / risky.sum(), cap)
            risky = risky + add
        elif off > 1e-12 and self.dest == "spy":
            me = self.me[self.me <= t][-10:]
            P = self.pn.P[:, self.spy]
            if P[t] > P[me].mean():
                w[self.spy] = off
        w[self.lst] = risky
        return w

    # -- risk layer -------------------------------------------------------------------------
    def _scale(self, t, nav):
        s = 1.0
        if self.vt:
            R = self.pn.ret0[t - VT_WIN + 1:t + 1]
            vol = (R @ self.base).std(ddof=1) * np.sqrt(252)
            s = 1.0 if vol <= 0 else min(1.0, self.vt / vol)
        if self.dd and nav < (1 - DD_LIMIT) * max(self.navs[-DD_WIN:]):
            s *= DD_SCALE
        return s

    def on_close(self, ctx):
        out = self._decide(ctx)
        if not self.delay:
            return out
        self.queue.append(out)
        return self.queue.pop(0) if len(self.queue) > self.delay else None

    def _decide(self, ctx):
        t = ctx.t
        self.navs.append(ctx.nav)
        full = (not self.started) or self.rebal[t]
        check = full or (self.recheck == "2W" and self.biweekly[t])
        changed = False
        if full:
            self._rebuild(t)
        if check:
            m = self._switch(t)
            if full or self.m is None or len(m) != len(self.m) or np.any(m != self.m):
                self.base = self._base(t, m)
                changed = True
            self.m = m
        self.started = True
        s = self._scale(t, ctx.nav)
        if changed or abs(s - self.scale) > BAND:
            self.scale = s
            return self.base * s
        return None


def _cap(w, cap):
    w = w.copy()
    for _ in range(50):
        over = w > cap + 1e-12
        if not over.any():
            break
        excess = (w[over] - cap).sum()
        w[over] = cap
        free = ~over & (w < cap)
        if not free.any():
            break
        w[free] += excess * w[free] / w[free].sum()
    return w
