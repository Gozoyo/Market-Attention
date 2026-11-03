"""Daily close-to-close portfolio simulator shared by every strategy.

Timing: a strategy sees data through the close of day t and returns target weights;
orders fill at the close of day t+1 (the first close after the signal). This maps to a
QuantConnect market-on-close order placed the next morning.

Accounting is in dollars per security. A target weight of NaN means "leave this position
untouched" (no resize), which is how hold-the-winner rules keep drifted weights.
Costs are a flat fraction of traded notional per side (buy and sell both pay).
"""
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd


class Market:
    def __init__(self, path):
        z = np.load(Path(path) / "panel.npz", allow_pickle=True)
        self.dates = pd.DatetimeIndex(pd.to_datetime(z["dates"]))
        self.tickers = pd.Index(z["tickers"].astype(str))
        self.is_etf = z["is_etf"]
        self.member = z["member"]
        self.tradable = z["tradable"]
        self.close = z["close"].astype(np.float64)
        self.dollar_volume = z["dollar_volume"].astype(np.float64)
        self.T, self.N = self.close.shape
        # Last day each name ever has a price: positions still open after it are delisted.
        valid = self.tradable
        rev = valid[::-1].argmax(0)
        self.last_valid = np.where(valid.any(0), self.T - 1 - rev, -1)
        # Carry the last close forward for marking halted names (never for trading).
        self.close_ffill = pd.DataFrame(np.where(valid, self.close, np.nan)).ffill().to_numpy()
        self.exit_factor = {}
        eg = Path(path) / "exit_gaps.csv"
        if eg.exists():
            for r in pd.read_csv(eg).itertuples():
                if r.ticker in self.tickers:
                    self.exit_factor[self.tickers.get_loc(r.ticker)] = 1.0 + r.change
        month = self.dates.month
        self.month_end = np.r_[month[1:] != month[:-1], True]
        q = (month - 1) // 3
        self.quarter_end = np.r_[q[1:] != q[:-1], True]
        week = self.dates.isocalendar().week.to_numpy()
        self.week_end = np.r_[week[1:] != week[:-1], True]

    def idx(self, ticker):
        return self.tickers.get_loc(ticker)

    def date_index(self, date):
        return self.dates.searchsorted(pd.Timestamp(date))


@dataclass
class Context:
    """What a strategy may look at on day t (all values as of the close of t)."""
    t: int
    weights: np.ndarray          # current weights after marking to the close of t
    nav: float
    entry_t: np.ndarray          # day index of the fill that opened each position, -1 if flat
    entry_px: np.ndarray         # adjusted close at that fill
    peak_px: np.ndarray          # highest adjusted close since entry
    state: dict = field(default_factory=dict)


@dataclass
class Result:
    name: str
    cost_bps: float
    daily: pd.DataFrame
    fills: pd.DataFrame
    meta: dict


def run(strategy, mkt: Market, start, end=None, cost_bps=10.0, capital=10_000_000.0, cash_yield=None,
        cash_rate=None, borrow_spread=None):
    """cash_yield: optional ticker (e.g. "BIL") whose daily total return is credited to idle cash,
    without trading costs -- an approximation of a broker sweep / money-market balance.
    cash_rate: optional array of length mkt.T with the simple T-bill return earned by cash from the
    close of t-1 to the close of t (a government money-market fund before fees).
    borrow_spread: if set, buys are not scaled down when cash runs out; a negative cash balance is a
    margin loan charged cash_rate + borrow_spread per year (simple, 252 days)."""
    c = cost_bps / 1e4
    jc = mkt.idx(cash_yield) if cash_yield else None
    t0 = mkt.date_index(start)
    t1 = mkt.T - 1 if end is None else min(mkt.T - 1, mkt.date_index(end))
    strategy.prepare(mkt)
    N = mkt.N
    pos = np.zeros(N)
    cash = capital
    entry_t = np.full(N, -1)
    entry_px = np.full(N, np.nan)
    peak_px = np.full(N, np.nan)
    pending = None          # target decided at the previous close
    pending_reason = ""
    state = {}
    rows, fills = [], []
    prev_px = mkt.close_ffill[t0]
    for t in range(t0, t1 + 1):
        px = mkt.close_ffill[t]
        # Mark to market. Names that have not yet printed keep value 0 (they cannot be held).
        with np.errstate(invalid="ignore", divide="ignore"):
            growth = np.where((pos != 0) & np.isfinite(px) & np.isfinite(prev_px), px / prev_px, 1.0)
        pos = pos * growth
        if jc is not None and cash > 0 and t > t0 and mkt.tradable[t, jc] and mkt.tradable[t - 1, jc]:
            cash *= px[jc] / prev_px[jc]
        if cash_rate is not None and t > t0:
            cash *= 1.0 + cash_rate[t] + (borrow_spread / 252 if borrow_spread is not None and cash < 0 else 0.0)
        prev_px = px
        tradable = mkt.tradable[t]
        buy_val = sell_val = cost = 0.0
        # Positions past their last ever price are closed at that price (exit-gap factor if known).
        dead = (pos != 0) & (mkt.last_valid < t)
        for j in np.flatnonzero(dead):
            v = pos[j] * mkt.exit_factor.get(j, 1.0)
            fills.append((mkt.dates[t], mkt.tickers[j], "SELL", v, "close", "delisted"))
            sell_val += v
            cost += v * c
            cash += v
            pos[j] = 0.0
            entry_t[j] = -1
        nav = cash + pos.sum()
        if pending is not None:
            tgt = pending
            keep = np.isnan(tgt)
            want = np.where(keep, pos, np.nan_to_num(tgt) * nav)
            want = np.where(tradable, want, pos)         # untradable today: order fails, keep
            delta = want - pos
            sells = np.minimum(delta, 0.0)
            buys = np.maximum(delta, 0.0)
            # Fund buys from cash after sells, net of costs; scale buys down if short of cash.
            avail = cash - sells.sum() - (-sells.sum()) * c
            need = buys.sum() * (1 + c)
            if need > avail and need > 0 and borrow_spread is None:
                buys *= max(avail, 0.0) / need
            delta = sells + buys
            traded = np.flatnonzero(np.abs(delta) > 1e-6 * nav)
            for j in traded:
                d = delta[j]
                side = "BUY" if d > 0 else "SELL"
                kind = "open" if pos[j] <= 1e-9 else ("close" if pos[j] + d <= 1e-6 * nav else "resize")
                fills.append((mkt.dates[t], mkt.tickers[j], side, abs(d), kind, pending_reason))
                if d > 0 and pos[j] <= 1e-9:
                    entry_t[j], entry_px[j], peak_px[j] = t, px[j], px[j]
                if d < 0 and pos[j] + d <= 1e-6 * nav:
                    entry_t[j] = -1
            buy_val += buys.sum()
            sell_val += -sells.sum()
            cost += (buys.sum() - sells.sum()) * c
            pos = pos + delta
            pos[np.abs(pos) < 1e-6 * nav] = 0.0
            cash = cash - delta.sum()
            pending = None
        cash -= cost
        held = pos > 0
        peak_px = np.where(held, np.fmax(peak_px, px), np.nan)
        nav = cash + pos.sum()
        w = pos / nav
        rows.append((mkt.dates[t], nav, cost, buy_val, sell_val, w.sum(), int(held.sum())))
        if t < t1:
            ctx = Context(t, w, nav, entry_t, entry_px, peak_px, state)
            out = strategy.on_close(ctx)
            if out is not None:
                pending, pending_reason = out if isinstance(out, tuple) else (out, "rebalance")
    daily = pd.DataFrame(rows, columns=["date", "nav", "cost", "buy", "sell", "exposure", "n_hold"]).set_index("date")
    daily["ret"] = daily.nav.pct_change().fillna(daily.nav.iloc[0] / capital - 1)
    fl = pd.DataFrame(fills, columns=["date", "ticker", "side", "value", "kind", "reason"])
    return Result(strategy.name, cost_bps, daily, fl, strategy.describe())


class Strategy:
    """Base class. Subclasses set name/family/source and implement prepare() and on_close()."""
    name = "base"
    family = ""
    source = ""
    reproduction = ""     # "original code", "public rules", or "approximation: ..."
    rules = ""

    def prepare(self, mkt):
        self.mkt = mkt

    def on_close(self, ctx):
        raise NotImplementedError

    def describe(self):
        return {"name": self.name, "family": self.family, "source": self.source,
                "reproduction": self.reproduction, "rules": self.rules}
