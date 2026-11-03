"""Strategy library. Every class documents its source and how faithfully it is reproduced.

All stock strategies trade the point-in-time S&P 500 (members on the signal day, with a
price that day and at least `min_hist` days of history). Scores use adjusted closes up to and
including the signal day; the engine fills at the next close.
"""
import warnings

import numpy as np
import pandas as pd

from engine import Strategy

warnings.filterwarnings("ignore", category=RuntimeWarning)

D = 21  # trading days per month


class Panel:
    """Cached derived arrays shared by strategies (built once per Market)."""
    _cache = {}

    @classmethod
    def of(cls, mkt):
        key = id(mkt)
        if key not in cls._cache:
            cls._cache[key] = cls(mkt)
        return cls._cache[key]

    def __init__(self, mkt):
        self.mkt = mkt
        P = mkt.close_ffill
        self.P = P
        valid = mkt.tradable
        first = np.where(valid.any(0), valid.argmax(0), mkt.T)
        self.first_valid = first
        with np.errstate(invalid="ignore", divide="ignore"):
            r = P[1:] / P[:-1] - 1
        r = np.vstack([np.full((1, mkt.N), np.nan), r])
        r[~valid] = np.nan            # no return on days without a print
        self.ret = r
        self.logP = np.log(P)
        self.spy = mkt.idx("SPY")

    def sma(self, j_or_all, t, n):
        return np.nanmean(self.P[t - n + 1:t + 1, j_or_all], axis=0)

    def eligible(self, t, min_hist=252):
        m = self.mkt
        return m.member[t] & m.tradable[t] & ~m.is_etf & (self.first_valid <= t - min_hist)

    def mom(self, t, look, skip=0):
        with np.errstate(invalid="ignore", divide="ignore"):
            return self.P[t - skip] / self.P[t - look] - 1


def top_n(score, mask, n):
    s = np.where(mask & np.isfinite(score), score, -np.inf)
    order = np.argsort(-s, kind="stable")
    k = min(n, int(np.isfinite(s).sum()) if np.isfinite(s).any() else 0)
    k = min(k, int((s > -np.inf).sum()))
    return order[:k], order


class BuyHold(Strategy):
    family = "benchmark"
    reproduction = "benchmark"

    def __init__(self, ticker="SPY", weight=1.0):
        self.ticker, self.weight = ticker, weight
        self.name = f"BH_{ticker}" + ("" if weight == 1 else f"_{int(weight*100)}")
        self.rules = f"Buy {ticker} once and hold" + ("" if weight == 1 else f", {weight:.0%} invested, rest cash, rebalanced monthly")

    def prepare(self, mkt):
        super().prepare(mkt)
        self.j = mkt.idx(self.ticker)
        self.started = False

    def on_close(self, ctx):
        if not self.mkt.tradable[ctx.t, self.j]:
            return None               # not listed yet (e.g. RSP before 2003)
        if not self.started or (self.weight < 1 and self.mkt.month_end[ctx.t]):
            self.started = True
            w = np.zeros(self.mkt.N)
            w[self.j] = self.weight
            return w


class RankStrategy(Strategy):
    """Generic cross-sectional selection.

    score(t) -> array of scores (higher = better); hold `n` names.
    schedule: 'M' month end, 'Q' quarter end, 'W' week end.
    hold_n: buffer -- a held name is kept while its rank <= hold_n (Novy-Marx & Velikov style).
    resize: True = reset to equal weight each rebalance; False = keep held positions as they are
            (only new names are bought, with the cash available).
    exposure(t, names) -> fraction of NAV to invest (market filters, vol scaling).
    """
    family = "stock momentum"
    min_hist = 252

    def __init__(self, name, n=50, schedule="M", hold_n=None, resize=True, exposure=None,
                 cohorts=1, ma_filter=None, source="", reproduction="public rules", rules=""):
        self.name, self.n, self.schedule, self.cohorts = name, n, schedule, cohorts
        self.ma_filter = ma_filter
        self.hold_n, self.resize, self.exposure_fn = hold_n, resize, exposure
        self.source, self.reproduction, self.rules = source, reproduction, rules

    def prepare(self, mkt):
        super().prepare(mkt)
        self.pn = Panel.of(mkt)
        qs = mkt.month_end & np.isin(mkt.dates.month, [2, 5, 8, 11])
        self.sched = {"M": mkt.month_end, "Q": mkt.quarter_end, "W": mkt.week_end, "Qs": qs}[self.schedule]
        self.book = []        # overlapping cohorts (Jegadeesh-Titman K-month holding)

    def score(self, t):
        raise NotImplementedError

    def extra_mask(self, t):
        if getattr(self, "ma_filter", None) is None:
            return True
        k = self.ma_filter
        return self.pn.P[t] > np.nanmean(self.pn.P[t - k + 1:t + 1], axis=0)

    def keep_ok(self, t, rank):
        """Conditional buffer: a held name ranked below `n` stays only above its own trend average."""
        k = getattr(self, "trend_keep", None)
        if k is None:
            return np.ones(self.mkt.N, bool)
        ma = np.nanmean(self.pn.P[t - k + 1:t + 1], axis=0)
        return (self.pn.P[t] > ma) | (rank < self.n)

    def on_close(self, ctx):
        t = ctx.t
        if not self.sched[t] or t < 260:
            return None
        mask = self.pn.eligible(t, self.min_hist) & self.extra_mask(t)
        s = self.score(t)
        chosen, order = top_n(s, mask, self.n)
        if len(chosen) == 0:
            return None               # no valid scores (e.g. missing factor data): do nothing
        if self.cohorts > 1:
            # Each month a new equal-weight cohort replaces the oldest; the portfolio is the
            # average of the last K cohorts, so only ~1/K of it changes per rebalance.
            self.book = (self.book + [chosen])[-self.cohorts:]
            w = np.zeros(self.mkt.N)
            for c in self.book:
                w[c] += 1.0 / (len(c) * len(self.book))
            expo = 1.0 if self.exposure_fn is None else self.exposure_fn(self, t, ctx)
            return w * expo
        held = ctx.weights > 0
        if self.hold_n is not None:
            ranked = order[: int((np.where(mask & np.isfinite(s), 1, 0)).sum())]
            rank = np.full(self.mkt.N, np.inf)
            rank[ranked] = np.arange(len(ranked))
            keep = held & (rank < self.hold_n) & self.keep_ok(t, rank)
            slots = max(self.n - int(keep.sum()), 0)
            new = [j for j in chosen if not keep[j]][:slots]
            final = np.flatnonzero(keep).tolist() + new
        else:
            keep = held & np.isin(np.arange(self.mkt.N), chosen)
            final = list(chosen)
            new = [j for j in chosen if not held[j]]
        expo = 1.0 if self.exposure_fn is None else self.exposure_fn(self, t, ctx)
        w = np.zeros(self.mkt.N)
        if not final:
            return w
        if self.resize or expo < 1.0 - 1e-9:
            w[final] = expo / len(final)
            return w
        # Keep held names untouched; buy new names equally with what is left.
        w[:] = 0.0
        kept = np.flatnonzero(keep)
        w[kept] = np.nan
        room = max(expo - ctx.weights[kept].sum(), 0.0)
        if new:
            w[new] = room / len(new)
        return w


class Momentum(RankStrategy):
    """Price momentum: return from t-look to t-skip. `trend_keep` (days) adds the conditional
    buffer tested in round 2: a buffered holding is kept only while its close is above its own
    `trend_keep`-day average; a held name still in the top `n` is always kept."""

    def __init__(self, name, look=252, skip=21, trend_keep=None, **kw):
        super().__init__(name, **kw)
        self.look, self.skip, self.trend_keep = look, skip, trend_keep

    def score(self, t):
        return self.pn.mom(t, self.look, self.skip)




class MADistance(RankStrategy):
    """Avramov, Kaplanski & Subrahmanyam (2021): moving-average distance MA21 / MA200."""

    def score(self, t):
        P = self.pn.P
        return np.nanmean(P[t - 20:t + 1], axis=0) / np.nanmean(P[t - 199:t + 1], axis=0)


class High52(RankStrategy):
    """George & Hwang (2004): closeness of price to its 52-week high."""

    def score(self, t):
        P = self.pn.P
        hi = np.nanmax(P[t - 251:t + 1], axis=0)
        return P[t] / hi


class FrogInPan(RankStrategy):
    """Gray & Vogel 'Quantitative Momentum' using Da, Gurun & Warachka (2014) information discreteness.

    Take the top `pre_n` names by 12-1 momentum, keep the `n` with the smoothest path
    (lowest ID = sign(PRET) * (%neg days - %pos days) over the same window)."""

    def __init__(self, name, pre_n=50, **kw):
        super().__init__(name, **kw)
        self.pre_n = pre_n

    def score(self, t):
        pn = self.pn
        m = pn.mom(t, 252, 21)
        mask = pn.eligible(t, self.min_hist) & np.isfinite(m)
        pre, _ = top_n(m, mask, self.pre_n)
        r = pn.ret[t - 251:t - 20]
        pos = (r > 0).sum(0) / np.maximum(np.isfinite(r).sum(0), 1)
        neg = (r < 0).sum(0) / np.maximum(np.isfinite(r).sum(0), 1)
        idisc = np.sign(m) * (neg - pos)
        s = np.full(self.mkt.N, -np.inf)
        s[pre] = -idisc[pre]          # smoother (more negative ID) ranks higher
        return s


class Clenow(Strategy):
    """Andreas Clenow, 'Stocks on the Move' (2015): regression momentum with risk-parity sizing.

    Weekly: rank by annualised exponential-regression slope (90d) x R^2. Only names above their
    100-day average and without a >15% one-day move in 90 days qualify. New buys only when SPY is
    above its 200-day average. Sell a holding when it drops out of the top 20% of the ranking,
    falls below its 100-day average, has a >15% gap, or leaves the index. Size = 0.1% of equity
    per daily ATR (here: 20-day mean absolute close-to-close change, because delisted names lack
    highs/lows). Position sizes are reset every other week."""

    family = "stock trend"
    reproduction = "public rules (book); ATR from closes only"

    def __init__(self, name="Clenow_SOTM", risk=0.001, top_frac=0.2, reset_sizes=True):
        self.name, self.risk, self.top_frac, self.reset_sizes = name, risk, top_frac, reset_sizes
        self.source = "Clenow, Stocks on the Move (2015), ch. 'The strategy'; rules as summarised in public Zipline ports"
        self.rules = self.__doc__

    def prepare(self, mkt):
        super().prepare(mkt)
        self.pn = Panel.of(mkt)
        self.week = 0
        x = np.arange(90)
        self.x = x - x.mean()
        self.sxx = (self.x ** 2).sum()

    def on_close(self, ctx):
        t = ctx.t
        if not self.mkt.week_end[t] or t < 260:
            return None
        self.week += 1
        pn = self.pn
        y = pn.logP[t - 89:t + 1]
        ok = np.isfinite(y).all(0)
        y0 = np.where(np.isfinite(y), y, 0)
        ym = y0.mean(0)
        slope = (self.x[:, None] * (y0 - ym)).sum(0) / self.sxx
        fit = ym + slope * self.x[:, None]
        ss_res = ((y0 - fit) ** 2).sum(0)
        ss_tot = ((y0 - ym) ** 2).sum(0)
        r2 = np.where(ss_tot > 0, 1 - ss_res / ss_tot, 0)
        score = (np.exp(slope * 252) - 1) * r2
        r = pn.ret[t - 89:t + 1]
        gap = np.nanmax(np.abs(r), axis=0) > 0.15
        ma100 = np.nanmean(pn.P[t - 99:t + 1], axis=0)
        above = pn.P[t] > ma100
        elig = pn.eligible(t) & ok
        s = np.where(elig, score, -np.inf)
        order = np.argsort(-s)
        n_el = int(elig.sum())
        top = np.zeros(self.mkt.N, bool)
        top[order[: int(n_el * self.top_frac)]] = True
        held = ctx.weights > 0
        stay = held & top & above & ~gap & elig
        P = pn.P[t]
        atr = np.nanmean(np.abs(np.diff(pn.P[t - 20:t + 1], axis=0)), axis=0)
        size = np.where(atr > 0, self.risk * P / atr, 0)
        spy_up = P[pn.spy] > np.nanmean(pn.P[t - 199:t + 1, pn.spy])
        w = np.zeros(self.mkt.N)
        resize = self.reset_sizes and self.week % 2 == 0
        if resize:
            w[stay] = size[stay]
        else:
            w[stay] = np.nan
        used = np.nansum(np.where(stay, size if resize else ctx.weights, 0))
        if spy_up:
            for j in order[: int(n_el * self.top_frac)]:
                if stay[j] or not (above[j] and not gap[j]):
                    continue
                if used + size[j] > 1.0:
                    break
                w[j] = size[j]
                used += size[j]
        return w


class MarketFilter:
    """Exposure rules applied on top of a RankStrategy."""

    @staticmethod
    def spy_sma(months=10):
        def f(strat, t, ctx):
            pn = strat.pn
            spy = pn.P[:, pn.spy]
            me = np.flatnonzero(strat.mkt.month_end[: t + 1])[-months:]
            return 1.0 if spy[t] >= spy[me].mean() else 0.0
        return f

    @staticmethod
    def market_state(months=36):
        """Cooper, Gutierrez & Hameed (2004): invest only if the lagged market return is >= 0."""
        def f(strat, t, ctx):
            pn = strat.pn
            spy = pn.P[:, pn.spy]
            return 1.0 if spy[t] >= spy[t - months * D] else 0.0
        return f

    @staticmethod
    def vol_target(target=0.15, look=126):
        """Barroso & Santa-Clara (2015) style: scale by target / realised vol of the chosen basket."""
        def f(strat, t, ctx):
            pn = strat.pn
            mask = pn.eligible(t, strat.min_hist) & strat.extra_mask(t)
            chosen, _ = top_n(strat.score(t), mask, strat.n)
            r = np.nan_to_num(pn.ret[t - look + 1:t + 1][:, chosen])
            port = r.mean(1)
            vol = port.std(ddof=1) * np.sqrt(252)
            return float(min(1.0, target / vol)) if vol > 0 else 1.0
        return f


class ResidualMomentum(RankStrategy):
    """Blitz, Huij & Martens (2011): momentum in Fama-French 3-factor residuals.

    Monthly returns; betas from 36 months ending t-1; score = sum of residuals over months
    t-12..t-2 divided by their standard deviation. Factors: Ken French data library."""

    def __init__(self, name, ff=None, **kw):
        super().__init__(name, **kw)
        self.ff = ff

    def prepare(self, mkt):
        super().prepare(mkt)
        me = np.flatnonzero(mkt.month_end)
        self.me = me
        Pm = self.pn.P[me]
        with np.errstate(invalid="ignore", divide="ignore"):
            rm = Pm[1:] / Pm[:-1] - 1
        self.rm = np.vstack([np.full((1, mkt.N), np.nan), rm])
        months = mkt.dates[me].to_period("M")
        ff = self.ff.reindex(months)
        self.F = ff[["Mkt-RF", "SMB", "HML"]].to_numpy() / 100
        self.rf = ff["RF"].to_numpy() / 100
        self.pos = {t: i for i, t in enumerate(me)}

    def score(self, t):
        i = self.pos.get(t)
        if i is None or i < 37:
            return np.full(self.mkt.N, np.nan)
        # Signal at the end of month i for holding month i+1. Factor data are published with
        # about a month's lag, so only months <= i-1 are used: betas over months i-36..i-1 and
        # the score over months i-11..i-1 (= t-12..t-2 relative to the holding month).
        y = self.rm[i - 36:i] - self.rf[i - 36:i, None]
        X = np.c_[np.ones(36), self.F[i - 36:i]]
        if not np.isfinite(X).all():
            return np.full(self.mkt.N, np.nan)
        ok = np.isfinite(y).all(0)
        beta, *_ = np.linalg.lstsq(X, np.where(np.isfinite(y), y, 0), rcond=None)
        resid = y - X @ beta
        e = resid[25:36]
        s = e.sum(0) / e.std(0, ddof=1)
        return np.where(ok, s, np.nan)


class ETFRotation(Strategy):
    """Monthly ETF relative/absolute momentum. Generic engine for the ETF group.

    score: 'ret12' (12-month total return), 'avg1_3_6_12', 'avg1_3_6_9_12', or '13612w' (Keller: 12*r1+4*r3+2*r6+r12)/4.
    Holds the top `k` risky assets equally. Absolute filter options:
      'none'        -- always hold the top k;
      'tbill'       -- an asset is held only if its score beats the T-bill proxy, else that slot goes to `cash`;
      'tbill_first' -- (GEM) the first risky asset must beat the T-bill proxy, else all goes to `cash`;
      'breadth_all' -- (VAA) if any risky asset has score <= 0, hold the single best of `cash` instead;
      'sma10'       -- each held asset must be above its 10-month SMA, else its slot goes to `cash`.
    """
    family = "ETF rotation"

    def __init__(self, name, risky, cash=("SHY",), k=1, score="ret12", absolute="none",
                 tbill=("BIL", "SHY"), source="", reproduction="public rules", rules=""):
        self.name, self.risky, self.cash, self.k = name, list(risky), list(cash), k
        self.score_kind, self.absolute, self.tbill = score, absolute, list(tbill)
        self.source, self.reproduction, self.rules = source, reproduction, rules or self.__doc__

    def prepare(self, mkt):
        super().prepare(mkt)
        self.pn = Panel.of(mkt)

    def _score(self, t, cols):
        P = self.pn.P
        def r(m):
            with np.errstate(invalid="ignore", divide="ignore"):
                return P[t, cols] / P[t - m * D, cols] - 1
        if self.score_kind == "ret12":
            return r(12)
        if self.score_kind == "avg1_3_6_12":
            return (r(1) + r(3) + r(6) + r(12)) / 4
        if self.score_kind == "avg1_3_6_9_12":
            return (r(1) + r(3) + r(6) + r(9) + r(12)) / 5
        if self.score_kind == "13612w":
            return (12 * r(1) + 4 * r(3) + 2 * r(6) + r(12)) / 4
        raise ValueError(self.score_kind)

    def on_close(self, ctx):
        t = ctx.t
        if not self.mkt.month_end[t] or t < 12 * D + 5:
            return None
        m = self.mkt
        avail = lambda names: [n for n in names if n in m.tickers and m.tradable[t, m.idx(n)]
                               and self.pn.first_valid[m.idx(n)] <= t - 12 * D]
        risky = avail(self.risky)
        cash = avail(self.cash)
        if not risky:
            return None
        cols = [m.idx(n) for n in risky]
        sc = self._score(t, cols)
        order = np.argsort(-sc)
        w = np.zeros(m.N)
        k = min(self.k, len(risky))
        picks = [cols[i] for i in order[:k]]
        to_cash = 0.0
        if self.absolute == "breadth_all":
            if (sc <= 0).any():
                if cash:
                    cc = [m.idx(n) for n in cash]
                    w[cc[int(np.argmax(self._score(t, cc)))]] = 1.0
                return w
        elif self.absolute == "tbill":
            tb = avail(self.tbill)
            hurdle = self._score(t, [m.idx(tb[0])])[0] if tb else 0.0
            keep = [j for j, i in zip(picks, order[:k]) if sc[i] > hurdle]
            to_cash = (len(picks) - len(keep)) / k
            picks = keep
        elif self.absolute == "tbill_first":
            # Antonacci GEM flowchart: the first risky asset (US stocks) must beat T-bills,
            # otherwise everything goes to the cash asset (bonds).
            tb = avail(self.tbill)
            hurdle = self._score(t, [m.idx(tb[0])])[0] if tb else 0.0
            if sc[0] <= hurdle:
                picks, to_cash = [], 1.0
        elif self.absolute == "sma10":
            me = np.flatnonzero(m.month_end[: t + 1])[-10:]
            keep = [j for j in picks if self.pn.P[t, j] >= self.pn.P[me, j].mean()]
            to_cash = (len(picks) - len(keep)) / k
            picks = keep
        for j in picks:
            w[j] = 1.0 / k
        if to_cash > 0 and cash:
            w[m.idx(cash[0])] += to_cash
        return w


def sector_map(pn, t, sec_cols):
    """Point-in-time sector of every column: the sector ETF whose daily excess-over-SPY returns
    over the last 252 days correlate most with the stock's own excess returns."""
    r = pn.ret[t - 251:t + 1]
    spy = r[:, pn.spy:pn.spy + 1]
    live = [j for j in sec_cols if pn.first_valid[j] <= t - 252]
    ex = np.nan_to_num(r - spy)
    E = ex[:, live]
    E = (E - E.mean(0)) / (E.std(0) + 1e-12)
    X = (ex - ex.mean(0)) / (ex.std(0) + 1e-12)
    corr = X.T @ E / len(E)
    return np.array(live), corr.argmax(1)


class SectorLeaders(RankStrategy):
    """Strong stocks inside strong sectors (industry momentum + within-industry momentum).

    Sector membership is not in the dataset, so each stock is mapped point-in-time to the SPDR
    sector ETF whose excess-over-SPY daily returns it tracks most closely over the past 252 days.
    Sectors are ranked by the mean of their 3, 6 and 12-month returns; in the top `k_sec`
    sectors the `per_sec` names with the best 12-1 momentum are held equally."""

    family = "sector strength + stock momentum"

    def __init__(self, name, k_sec=3, per_sec=10, sectors=None, **kw):
        super().__init__(name, n=k_sec * per_sec, **kw)
        self.k_sec, self.per_sec = k_sec, per_sec
        self.sectors = sectors

    def prepare(self, mkt):
        super().prepare(mkt)
        self.sec_cols = [mkt.idx(x) for x in self.sectors if x in mkt.tickers]

    def sector_map(self, t):
        return sector_map(self.pn, t, self.sec_cols)

    def score(self, t):
        pn = self.pn
        if not any(pn.first_valid[j] <= t - 252 for j in self.sec_cols):
            return np.full(self.mkt.N, np.nan)       # sector ETFs not yet trading
        live, assign = self.sector_map(t)
        P = pn.P
        sec_score = np.mean([P[t, live] / P[t - m * D, live] - 1 for m in (3, 6, 12)], axis=0)
        top_secs = set(np.argsort(-sec_score)[: self.k_sec])
        mom = pn.mom(t, 252, 21)
        mask = pn.eligible(t, self.min_hist) & np.isfinite(mom)
        s = np.full(self.mkt.N, -np.inf)
        for k in top_secs:
            idx = np.flatnonzero(mask & (assign == k))
            best = idx[np.argsort(-mom[idx])[: self.per_sec]]
            s[best] = mom[best]
        return s


class Breakout(Strategy):
    """Stock trend following with breakouts and ATR trailing stops (Wilcox & Crittenden style).

    Daily: a stock that closes at its highest close of `entry_look` days (None = all history,
    at least 252 days) is bought with weight 1/max_pos if a slot is free (strongest 6-month
    return first). Exit when the close falls below peak-since-entry - `atr_mult` x ATR(`atr_n`),
    with ATR from closes; leaving the index also exits at the next close."""

    family = "stock trend"

    def __init__(self, name, entry_look=None, atr_mult=10.0, atr_n=40, max_pos=30, source="",
                 reproduction="public rules", rules="", index_filter=False):
        self.name, self.entry_look, self.atr_mult, self.atr_n = name, entry_look, atr_mult, atr_n
        self.max_pos, self.source, self.reproduction = max_pos, source, reproduction
        self.rules = rules or self.__doc__
        self.index_filter = index_filter

    def prepare(self, mkt):
        super().prepare(mkt)
        self.pn = Panel.of(mkt)
        P = np.where(mkt.tradable, self.pn.P, np.nan)
        if self.entry_look is None:
            self.hi = np.fmax.accumulate(np.nan_to_num(P, nan=-np.inf), axis=0)
        else:
            self.hi = pd.DataFrame(P).rolling(self.entry_look, min_periods=int(self.entry_look * 0.9)).max().to_numpy()
        d = np.abs(np.diff(self.pn.P, axis=0, prepend=np.nan))
        self.atr = pd.DataFrame(d).rolling(self.atr_n, min_periods=self.atr_n // 2).mean().to_numpy()

    def on_close(self, ctx):
        t = ctx.t
        if t < 260:
            return None
        pn, m = self.pn, self.mkt
        P = pn.P[t]
        held = ctx.weights > 0
        stop = ctx.peak_px - self.atr_mult * self.atr[t]
        exit_ = held & ((P < stop) | ~m.member[t])
        el = pn.eligible(t)
        brk = el & ~held & np.isfinite(self.hi[t]) & (P >= self.hi[t]) & m.tradable[t]
        if self.index_filter:
            spy_up = P[pn.spy] > np.nanmean(pn.P[t - 199:t + 1, pn.spy])
            brk &= spy_up
        free = self.max_pos - int((held & ~exit_).sum())
        if not exit_.any() and (free <= 0 or not brk.any()):
            return None
        w = np.where(held, np.nan, 0.0)
        w[exit_] = 0.0
        if free > 0 and brk.any():
            cand = np.flatnonzero(brk)
            mom6 = pn.mom(t, 126)[cand]
            for j in cand[np.argsort(-np.nan_to_num(mom6, nan=-9))][:free]:
                w[j] = 1.0 / self.max_pos
        return w, "signal"


class MLRank(RankStrategy):
    """Cross-sectional return forecasting with price features (Gu, Kelly & Xiu 2020 style, small).

    Month-end features, each rank-scaled to [-0.5, 0.5] across eligible names: 1-month return,
    6-1 and 12-1 momentum, 36-13 reversal, 52-week-high ratio, 63-day volatility, 252-day beta,
    21-day max daily return, 63-day dollar volume, information discreteness. Label: rank of the
    return from the next close to the close after the next month end (the holding period the
    engine actually trades). Every January the model is refit on all labelled months that ended
    before the signal day (expanding window); top `n` predictions held equally. Until 60 months
    of training data exist it falls back to plain 12-1 momentum."""

    family = "machine learning"
    FEATS = ["r1", "m6_1", "m12_1", "m36_13", "hi52", "vol63", "beta", "max21", "dvol", "id"]

    def __init__(self, name, model="ridge", **kw):
        super().__init__(name, **kw)
        self.model_kind = model

    def prepare(self, mkt):
        super().prepare(mkt)
        pn = self.pn
        self.me = [t for t in range(800, mkt.T) if mkt.month_end[t]]
        self.feat, self.mask_at, self.label = {}, {}, {}
        dv = pd.DataFrame(np.where(mkt.tradable, mkt.dollar_volume, np.nan)).rolling(63, min_periods=40).mean().to_numpy()
        for i, t in enumerate(self.me):
            mask = pn.eligible(t, 252)
            r = pn.ret
            spy = r[t - 251:t + 1, pn.spy]
            R = r[t - 251:t + 1]
            Rz = np.nan_to_num(R)
            cov = ((Rz - Rz.mean(0)) * (spy - spy.mean())[:, None]).mean(0)
            beta = cov / spy.var()
            win = r[t - 251:t - 20]
            fin = np.maximum(np.isfinite(win).sum(0), 1)
            m12 = pn.mom(t, 252, 21)
            f = {
                "r1": pn.mom(t, 21), "m6_1": pn.mom(t, 126, 21), "m12_1": m12,
                "m36_13": pn.mom(t, 756, 252), "hi52": pn.P[t] / np.nanmax(pn.P[t - 251:t + 1], axis=0),
                "vol63": np.nanstd(r[t - 62:t + 1], axis=0), "beta": beta,
                "max21": np.nanmax(r[t - 20:t + 1], axis=0), "dvol": np.log(dv[t]),
                "id": np.sign(m12) * ((win < 0).sum(0) - (win > 0).sum(0)) / fin,
            }
            X = np.column_stack([self._rank(f[k], mask) for k in self.FEATS])
            self.feat[t], self.mask_at[t] = X, mask
            if i + 1 < len(self.me) and self.me[i + 1] + 1 < mkt.T:
                a, b = t + 1, self.me[i + 1] + 1
                end = np.where(mkt.last_valid < b, pn.P[np.clip(mkt.last_valid, 0, None), np.arange(mkt.N)], pn.P[b])
                y = end / pn.P[a] - 1
                self.label[t] = (b, self._rank(y, mask))
        self.model, self.fit_year = None, None

    @staticmethod
    def _rank(x, mask):
        out = np.zeros(len(x))
        ok = mask & np.isfinite(x)
        if ok.sum() > 1:
            out[ok] = pd.Series(x[ok]).rank(pct=True).to_numpy() - 0.5
        return out

    def _fit(self, t):
        rows = [(self.feat[s][self.mask_at[s]], self.label[s][1][self.mask_at[s]])
                for s in self.me if s in self.label and self.label[s][0] <= t]
        if len(rows) < 60:
            return None
        X = np.vstack([r[0] for r in rows])
        y = np.concatenate([r[1] for r in rows])
        if self.model_kind == "ridge":
            from sklearn.linear_model import Ridge
            return Ridge(alpha=1.0).fit(X, y)
        from sklearn.ensemble import HistGradientBoostingRegressor
        return HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                             min_samples_leaf=500, random_state=0).fit(X, y)

    def score(self, t):
        if t not in self.feat:
            return self.pn.mom(t, 252, 21)
        year = self.mkt.dates[t].year
        if self.model is None or (self.mkt.dates[t].month == 1 and self.fit_year != year):
            m = self._fit(t)
            if m is not None:
                self.model, self.fit_year = m, year
        if self.model is None:
            return self.pn.mom(t, 252, 21)
        return np.where(self.mask_at[t], self.model.predict(self.feat[t]), -np.inf)


def load_ff3(path):
    """Ken French monthly 3-factor CSV (F-F_Research_Data_Factors.CSV)."""
    lines = open(path, encoding="latin-1").read().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip().startswith(",Mkt-RF"))
    rows = []
    for l in lines[start + 1:]:
        parts = [p.strip() for p in l.split(",")]
        if len(parts) < 5 or not parts[0].isdigit() or len(parts[0]) != 6:
            break
        rows.append(parts)
    df = pd.DataFrame(rows, columns=["ym", "Mkt-RF", "SMB", "HML", "RF"])
    df.index = pd.PeriodIndex(pd.to_datetime(df.ym, format="%Y%m"), freq="M")
    return df.drop(columns="ym").astype(float)
