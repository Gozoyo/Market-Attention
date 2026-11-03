"""Round 3 strategies (docs/06_round3_protocol_megacap_momentum.md): mega-cap momentum with sector strength."""
import numpy as np
import pandas as pd

from engine import Strategy
from strategies import D, Panel, sector_map
from universe import dedupe, share_class_group

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def dollar_volume_63(pn):
    if not hasattr(pn, "dv63"):
        m = pn.mkt
        pn.dv63 = pd.DataFrame(np.where(m.tradable, m.dollar_volume, np.nan)).rolling(63, min_periods=40).mean().to_numpy()
    return pn.dv63


def rank_desc(x):
    """0 = largest; ties broken by column order."""
    r = np.empty(len(x))
    r[np.argsort(-x, kind="stable")] = np.arange(len(x))
    return r


class MegaMomentum(Strategy):
    """Momentum among the most-traded S&P 500 names, inside strong sectors, checked every two
    weeks or monthly, with a buy line / hold line buffer.

    Pool: top `pool_n` members by 63-day average dollar volume. Buy: pool names in a "buyable"
    sector (top 5 of 9 SPDRs by mean 3/6-month return and above its 10-month SMA) closing above
    their 50- and 200-day SMAs, ranked by return t-L..t-5, filled up to `k` names. Keep a holding
    while it is still a member, within the top 2*pool_n by dollar volume, within the top 2*k by
    momentum inside the pool, above its 50-day SMA, and its sector is above its 10-month SMA.
    New buys get risk/k; holdings are not resized (winners grow) except a 15% cap and a full reset
    when the SPY 200-day risk switch (risk = 1 above, 0.5 below) flips."""

    family = "mega-cap momentum + sector strength"
    reproduction = "own design (round 3)"

    def __init__(self, name, pool_n=50, k=10, look=126, schedule="2W", top_sectors=5, cap=0.15):
        self.name, self.pool_n, self.k, self.look, self.schedule = name, pool_n, k, look, schedule
        self.top_sectors, self.cap = top_sectors, cap
        self.source = ("own design; components: Jegadeesh-Titman momentum, Moskowitz-Grinblatt "
                       "industry momentum, Faber 10-month SMA")
        self.rules = self.__doc__

    def prepare(self, mkt):
        super().prepare(mkt)
        self.pn = Panel.of(mkt)
        dollar_volume_63(self.pn)
        we = np.flatnonzero(mkt.week_end)
        biweekly = np.zeros(mkt.T, bool)
        biweekly[we[::2]] = True          # fixed calendar from the panel start, so windows align
        self.sched = {"2W": biweekly, "M": mkt.month_end}[self.schedule]
        self.sec_cols = [mkt.idx(x) for x in SECTORS]
        self.me = np.flatnonzero(mkt.month_end)
        self.started = False
        self.last_risk = None

    def sma(self, t, n):
        return np.nanmean(self.pn.P[t - n + 1:t + 1], axis=0)

    def on_close(self, ctx):
        t = ctx.t
        if self.started and not self.sched[t]:
            return None
        self.started = True                # the first day of a run always builds the book
        pn, m, P = self.pn, self.mkt, self.pn.P
        el = pn.eligible(t, 252)
        dv_rank = rank_desc(np.where(el, pn.dv63[t], -np.inf))
        pool = el & (dv_rank < self.pool_n)
        with np.errstate(invalid="ignore", divide="ignore"):
            mom = P[t - 5] / P[t - self.look] - 1
        above50 = P[t] > self.sma(t, 50)
        above200 = P[t] > self.sma(t, 200)

        live, assign = sector_map(pn, t, self.sec_cols)
        me = self.me[self.me <= t][-10:]
        sec_px = P[t, live]
        sec_alive = sec_px > P[me][:, live].mean(0)
        sec_score = np.mean([sec_px / P[t - mm * D, live] - 1 for mm in (3, 6)], axis=0)
        sec_buy = sec_alive & (rank_desc(sec_score) < self.top_sectors)

        mp = np.where(pool & np.isfinite(mom), mom, -np.inf)
        n_valid = int((mp > -np.inf).sum())
        mrank = np.full(m.N, np.inf)
        mrank[np.argsort(-mp, kind="stable")[:n_valid]] = np.arange(n_valid)

        held = ctx.weights > 0
        keep = (held & m.member[t] & (dv_rank < 2 * self.pool_n) & (mrank < 2 * self.k)
                & above50 & sec_alive[assign])
        cand = pool & sec_buy[assign] & above50 & above200 & np.isfinite(mom) & ~keep
        cidx = np.flatnonzero(cand)
        new = cidx[np.argsort(-mom[cidx], kind="stable")][:max(self.k - int(keep.sum()), 0)]

        spy = P[:, pn.spy]
        risk = 1.0 if spy[t] >= np.nanmean(spy[t - 199:t + 1]) else 0.5
        reset = self.last_risk is not None and risk != self.last_risk
        self.last_risk = risk

        w = np.zeros(m.N)
        kept = np.flatnonzero(keep)
        if reset:
            w[kept] = risk / self.k
        else:
            w[kept] = np.where(ctx.weights[kept] > self.cap, self.cap, np.nan)
        w[new] = risk / self.k
        return w


class TopDollarVolume(Strategy):
    """Naive control: the `n` S&P 500 members with the highest 63-day average dollar volume,
    equal weight, rebalanced at month end."""

    family = "mega-cap control"
    reproduction = "own control"

    def __init__(self, name, n=10):
        self.name, self.n = name, n
        self.source = "control for round 3"
        self.rules = self.__doc__

    def prepare(self, mkt):
        super().prepare(mkt)
        self.pn = Panel.of(mkt)
        dollar_volume_63(self.pn)
        self.started = False

    def on_close(self, ctx):
        t = ctx.t
        if self.started and not self.mkt.month_end[t]:
            return None
        self.started = True
        el = self.pn.eligible(t, 252)
        idx = np.argsort(-np.where(el, self.pn.dv63[t], -np.inf), kind="stable")[: self.n]
        w = np.zeros(self.mkt.N)
        w[idx] = 1.0 / self.n
        return w


class MegaCapRotation(Strategy):
    """Round 3, amendment 1: hold the `n` S&P 500 members with the largest 63-day average dollar
    volume, equal weight (1/n each), rebalanced at month end; idle cash earns BIL.

    switch="none"   A: always hold all n.
    switch="mom126" B: a name whose return over the last 126 trading days is <= 0 has its 1/n in cash.
    switch="sector" C: a name whose sector ETF (point-in-time mapping, 9 SPDRs) is below its
                       10-month SMA has its 1/n in cash."""

    family = "mega-cap rotation"
    reproduction = "own design (round 3, amendment 1)"

    def __init__(self, name, n=10, switch="none", dedupe=False):
        """dedupe=True (round 4 fix): one slot per issuer across share classes such as GOOG/GOOGL."""
        self.name, self.n, self.switch, self.dedupe = name, n, switch, dedupe
        self.source = "own design; size/attention proxy = dollar volume; switches from Antonacci absolute momentum and Faber 10-month SMA"
        self.rules = self.__doc__

    def prepare(self, mkt):
        super().prepare(mkt)
        self.pn = Panel.of(mkt)
        dollar_volume_63(self.pn)
        self.sec_cols = [mkt.idx(x) for x in SECTORS]
        self.me = np.flatnonzero(mkt.month_end)
        self.group = share_class_group(mkt) if self.dedupe else None
        self.started = False

    def on_close(self, ctx):
        t = ctx.t
        if self.started and not self.mkt.month_end[t]:
            return None
        self.started = True
        pn, P = self.pn, self.pn.P
        el = pn.eligible(t, 252)
        order = np.argsort(-np.where(el, pn.dv63[t], -np.inf), kind="stable")
        top = (dedupe(order[: 2 * self.n], self.group) if self.dedupe else order)[: self.n]
        ok = np.ones(len(top), bool)
        if self.switch == "mom126":
            ok = P[t, top] / P[t - 126, top] - 1 > 0
        elif self.switch == "sector":
            live, assign = sector_map(pn, t, self.sec_cols)
            me = self.me[self.me <= t][-10:]
            alive = P[t, live] > P[me][:, live].mean(0)
            ok = alive[assign[top]]
        w = np.zeros(self.mkt.N)
        w[top] = np.where(ok, 1.0 / self.n, 0.0)
        return w
