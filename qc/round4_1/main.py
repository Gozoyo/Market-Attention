# region imports
from AlgorithmImports import *
# endregion
import json
import numpy as np

# Version 4.1 (docs/12_version_4_1_drop_the_switch.md): the round 4 frozen strategy without the per-stock switch.
#
# Monthly (first trading day, using closes through the previous month end):
#   1. Rank S&P 500 members (SPY constituents) with >= 252 days of history by 63-day average
#      dollar volume; one slot per issuer (GOOG/GOOGL etc.). Hold the top 15; with hold=2 a held
#      name stays until its rank passes 30 (Novy-Marx & Velikov buffer), with hold=1 there is no buffer.
#   2. Weights proportional to dollar volume, capped at 3/15 = 20% per name.
# Every day (risk layer):
#   3. Scale all stock positions by min(1, 15% / realized volatility of the portfolio over the
#      last 21 days); trade only when the scale moves by more than 10 points. No leverage.
# Orders are market-on-close: signal at the close of day t, fill at the close of day t+1.
# Idle cash is held in BIL (1-3 month T-bills); fees are a flat 10 bp of traded value.
#
# The "run" parameter is "<config>@<window>", e.g. "off_b2@IS". The "frozen" config is round 4 as
# frozen (12-month +/-5% switch checked every second week, switched-off weight shared out).
# At the end the algorithm logs one line "R41_STATS {...}" computed from its own daily NAV.

CONFIGS = {
    "frozen": {"switch": True, "hold": 2},
    "off_b2": {"switch": False, "hold": 2},
    "off_b1": {"switch": False, "hold": 1},
}
WINDOWS = {                 # inclusive start and end dates
    "IS": ("2015-01-01", "2019-12-31"),
    "A": ("2024-01-01", "2024-06-30"),
    "B": ("2021-03-01", "2021-09-30"),
    "C": ("2026-05-01", "2026-10-31"),
    "covid": ("2020-02-01", "2020-07-31"),
    "liberation": ("2025-04-01", "2025-05-31"),
    "cont": ("2015-01-01", "2026-10-31"),
}
SHARE_CLASSES = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA")]
EPOCH_MONDAY = datetime(1970, 1, 5)


class BpsFeeModel(FeeModel):
    """Flat fee in basis points of traded value (the research engine charges 10 bp per side)."""

    def __init__(self, bps):
        super().__init__()
        self.rate = bps / 1e4

    def get_order_fee(self, parameters):
        value = abs(parameters.order.quantity) * parameters.security.price
        return OrderFee(CashAmount(self.rate * value, "USD"))


class BpsSecurityInitializer(BrokerageModelSecurityInitializer):
    def __init__(self, brokerage_model, seeder, bps):
        super().__init__(brokerage_model, seeder)
        self.bps = bps

    def initialize(self, security):
        super().initialize(security)
        security.set_fee_model(BpsFeeModel(self.bps))


def stats_of(r, rf):
    """Metrics of a daily return series r against daily risk-free returns rf (same definitions as the research engine)."""
    n = len(r)
    w = np.cumprod(1 + r)
    dd = 1 - w / np.maximum.accumulate(np.maximum(w, 1.0))
    longest, cur = 0, 0
    for x in dd:
        cur = cur + 1 if x > 1e-12 else 0
        longest = max(longest, cur)
    ex = r - rf
    sd = r.std(ddof=1)
    return {"total_return": w[-1] - 1, "cagr": w[-1] ** (252 / n) - 1,
            "sharpe": ex.mean() / ex.std(ddof=1) * np.sqrt(252) if ex.std() > 0 else 0.0,
            "ann_vol": sd * np.sqrt(252), "max_dd": dd.max(), "underwater_months": longest / 21,
            "daily_vol": sd, "var95": -np.percentile(r, 5), "worst_day": r.min(), "days": n}


class MostTradedVolCap(QCAlgorithm):

    def initialize(self):
        self.run_name = self.get_parameter("run", "off_b2@IS")
        cfg_name, win_name = self.run_name.split("@")
        cfg = CONFIGS[cfg_name]
        start, end = self.window = WINDOWS[win_name]
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)

        self.use_switch = cfg["switch"]
        self.hold = cfg["hold"]
        self.n = int(self.get_parameter("n", 15))
        self.vol_target = float(self.get_parameter("vol_target", 0.15))
        self.band = 0.10            # risk-layer trade threshold, fraction of NAV
        self.hyst = 0.05            # switch band on the 252-day return (frozen config only)
        self.cap = 3.0 / self.n     # max weight per name
        fee_bps = float(self.get_parameter("fee_bps", 10))

        self.set_security_initializer(BpsSecurityInitializer(
            self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices), fee_bps))
        self.universe_settings.resolution = Resolution.DAILY
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_members))
        self.set_benchmark(self.spy)

        self.members = []
        self.lst = []               # current list, best rank first
        self.base = {}              # symbol -> base weight
        self.on = {}                # symbol -> switch state
        self.target = {}            # symbol -> risky weight before the risk scale
        self.scale = 1.0
        self.need_rebuild = True
        self.last_trade_day = None
        self.week = None
        self.rec = {"nav": [], "expo": [], "spy": [], "bil": []}
        self.trade_days = set()
        self.traded = 0.0

        self.schedule.on(self.date_rules.every_day(self.spy), self.time_rules.after_market_open(self.spy, 30), self.daily)

    # ---- universe ---------------------------------------------------------------------------
    def select_members(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members

    # ---- scheduled logic ----------------------------------------------------------------------
    def daily(self):
        self.record()
        today = self.time.date()
        first_of_month = self.last_trade_day is None or today.month != self.last_trade_day.month
        week = today.isocalendar()[1]
        first_of_week = week != self.week
        self.last_trade_day, self.week = today, week
        changed = False
        if (first_of_month or self.need_rebuild) and self.members:
            changed = self.rebuild()
        elif first_of_month:
            self.need_rebuild = True
        elif self.use_switch and first_of_week and self.check_week():
            changed = self.update_switch()
        if not self.target:
            return
        s = self.risk_scale()
        if changed or abs(s - self.scale) > self.band:
            self.scale = s
            self.rebalance()

    def check_week(self):
        # Two-week check after weeks whose index from 1970-01-05 is even (same weeks as the engine).
        last_week = (self.time - EPOCH_MONDAY).days // 7 - 1
        return last_week % 2 == 0

    def rebuild(self):
        syms = [s for s in self.members if s not in (self.spy, self.bil)]
        hist = self.history(syms, 253, Resolution.DAILY)
        if hist.empty:
            return False
        close = hist["close"].unstack(0)
        volume = hist["volume"].unstack(0)
        enough = close.count() >= 252
        dv = (close * volume).iloc[-63:].mean()[enough].dropna().sort_values(ascending=False)
        ranked = self.dedupe(list(dv.index))
        rank = {s: i for i, s in enumerate(ranked)}
        keep = sorted([s for s in self.lst if rank.get(s, 10 ** 9) < self.hold * self.n], key=rank.get)[:self.n]
        fill = [s for s in ranked if s not in keep][: self.n - len(keep)]
        self.lst = sorted(keep + fill, key=rank.get)
        x = np.array([dv[s] for s in self.lst])
        self.base = dict(zip(self.lst, self.capped(x / x.sum())))
        self.on = {s: v for s, v in self.on.items() if s in self.base}
        self.close = close[self.lst]
        self.need_rebuild = False
        self.apply_switch()
        return True

    def update_switch(self):
        if not self.lst:
            return False
        self.close = self.history(self.lst, 253, Resolution.DAILY)["close"].unstack(0)
        before = dict(self.on)
        self.apply_switch()
        return self.on != before

    def apply_switch(self):
        if not self.use_switch:
            self.on = {s: True for s in self.lst}
            self.target = dict(self.base)
            return
        r = (self.close.iloc[-1] / self.close.iloc[0] - 1).fillna(0.0)    # 252-day return
        for s in self.lst:
            ret = float(r.get(s, 0.0))
            on = self.on.get(s, ret > 0)
            self.on[s] = ret >= -self.hyst if on else ret > self.hyst
        b = np.array([self.base[s] for s in self.lst])
        m = np.array([1.0 if self.on[s] else 0.0 for s in self.lst])
        risky = b * m
        off = float((b * (1 - m)).sum())
        if off > 1e-12 and risky.sum() > 0:
            risky = risky + np.minimum(off * risky / risky.sum(), 1.5 * b - risky)
        self.target = dict(zip(self.lst, risky))

    def risk_scale(self):
        syms = [s for s, w in self.target.items() if w > 0]
        if not syms:
            return 1.0
        px = self.history(syms, 22, Resolution.DAILY)["close"].unstack(0)
        rets = px.pct_change().iloc[1:].fillna(0.0)
        w = np.array([self.target[s] for s in rets.columns])
        vol = float((rets.values @ w).std(ddof=1) * np.sqrt(252))
        return 1.0 if vol <= 0 else min(1.0, self.vol_target / vol)

    # ---- orders -------------------------------------------------------------------------------
    def rebalance(self):
        tpv = self.portfolio.total_portfolio_value
        weights = {s: w * self.scale for s, w in self.target.items()}
        weights[self.bil] = max(0.0, 0.99 - sum(weights.values()))
        held = [kv.key for kv in self.portfolio if kv.value.invested]
        orders = []
        for s in set(held) | set(weights):
            price = self.securities[s].price
            if price <= 0:
                continue
            delta = int(weights.get(s, 0.0) * tpv / price) - self.portfolio[s].quantity
            if delta != 0 and abs(delta) * price > 1e-4 * tpv:
                orders.append((delta, s))
        for delta, s in sorted(orders, key=lambda o: o[0]):      # sells first
            self.market_on_close_order(s, delta)
            if s != self.bil:
                self.traded += abs(delta) * self.securities[s].price
        if any(s != self.bil for _, s in orders):
            self.trade_days.add(self.time.date())
        stocks = sum(w for s, w in weights.items() if s != self.bil)
        self.plot("Risk", "Stock exposure", stocks)
        self.plot("Risk", "Vol scale", self.scale)
        self.plot("Risk", "Names on", sum(self.on.values()))

    # ---- statistics ---------------------------------------------------------------------------
    def record(self):
        # Runs before the day's orders, so it records the previous close.
        tpv = self.portfolio.total_portfolio_value
        stocks = self.portfolio.total_holdings_value - self.portfolio[self.bil].holdings_value
        self.rec["nav"].append(float(tpv))
        self.rec["expo"].append(float(stocks / tpv) if tpv > 0 else 0.0)
        self.rec["spy"].append(float(self.securities[self.spy].price))
        self.rec["bil"].append(float(self.securities[self.bil].price))

    def on_end_of_algorithm(self):
        last = (float(self.portfolio.total_portfolio_value), float(self.securities[self.spy].price))
        if (last[0], last[1]) != (self.rec["nav"][-1], self.rec["spy"][-1]):
            self.record()
        nav, spy, bil = (np.array(self.rec[k]) for k in ("nav", "spy", "bil"))
        ok = (bil[:-1] > 0) & (spy[:-1] > 0)
        r = (nav[1:] / nav[:-1] - 1)[ok]
        rf = (bil[1:] / np.where(bil[:-1] > 0, bil[:-1], 1) - 1)[ok]
        rs = (spy[1:] / np.where(spy[:-1] > 0, spy[:-1], 1) - 1)[ok]
        years = len(r) / 252
        out = {"run": self.run_name, "start": self.window[0], "end": self.window[1],
               **stats_of(r, rf),
               "avg_exposure": float(np.mean(self.rec["expo"][1:])),
               "trade_days_per_year": len(self.trade_days) / years,
               "annual_traded_x_nav": self.traded / float(np.mean(nav)) / years,
               "spy": {k: v for k, v in stats_of(rs, rf).items() if k in ("total_return", "cagr", "sharpe", "max_dd")}}
        out = {k: (round(float(v), 6) if isinstance(v, (float, np.floating)) else v) for k, v in out.items()}
        out["spy"] = {k: round(float(v), 6) for k, v in out["spy"].items()}
        self.log("R41_STATS " + json.dumps(out))
        # The same numbers as runtime statistics, so they show at the top of the result page.
        for k in ("total_return", "cagr", "sharpe", "ann_vol", "max_dd", "underwater_months", "daily_vol", "var95",
                  "worst_day", "avg_exposure", "trade_days_per_year", "annual_traded_x_nav"):
            self.set_runtime_statistic(f"R41 {k}", f"{out[k]:.4f}")
        for k, v in out["spy"].items():
            self.set_runtime_statistic(f"SPY {k}", f"{v:.4f}")

    # ---- helpers ------------------------------------------------------------------------------
    def dedupe(self, ranked):
        group = {t: k for k, pair in enumerate(SHARE_CLASSES) for t in pair}
        seen, out = set(), []
        for s in ranked:
            g = group.get(s.value)
            if g is not None:
                if g in seen:
                    continue
                seen.add(g)
            out.append(s)
        return out

    def capped(self, w):
        w = w.copy()
        for _ in range(50):
            over = w > self.cap + 1e-12
            if not over.any():
                break
            excess = (w[over] - self.cap).sum()
            w[over] = self.cap
            free = ~over & (w < self.cap)
            if not free.any():
                break
            w[free] += excess * w[free] / w[free].sum()
        return w
