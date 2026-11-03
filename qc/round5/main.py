# region imports
from AlgorithmImports import *
# endregion
import json
import numpy as np

# Round 5 risk-control research (docs/14_round5_risk_research_protocol.md): version 4.1 with alternative risk layers and
# per-stock stops, to confirm the local training-period results on QuantConnect data.
#
# Monthly (first trading day, using closes through the previous month end):
#   1. Rank S&P 500 members (SPY constituents) with >= 252 days of history by 63-day average
#      dollar volume; one slot per issuer (GOOG/GOOGL etc.). Hold the top 15; a held name stays
#      until its rank passes 30 (Novy-Marx & Velikov buffer).
#   2. Weights proportional to dollar volume, capped at "cap" per name (version 4.1: 20%).
# Every day (risk layer, parameter "risk"; trade only when the scale moves by more than "band"):
#   vt   scale = min(1, target / realized vol of the portfolio over the last "win" days)  (version 4.1)
#   dvt  the same with downside vol sqrt(2 mean(min(r, 0)^2))
#   tvt  target while SPY closes above its 200-day mean, target_dn otherwise
#   avt  cut to target / vol only while the vol is above the fixed level "thr"
#   cvt  cut to target / vol only while the vol is above the q-quantile of its own last 252 values
#   none scale 1
# stop = trail: a held name closing more than stop_k below its highest close since entry goes to cash
# until the next monthly rebuild; fixed: the same against the entry price.
# uni = etf: S&P 500 members (SPY constituents, QC data from 2009-08); coarse: the 500 US stocks with the
# highest daily dollar volume that have fundamental data (QC data from 1998), for pre-2009 stress tests.
# Orders are market-on-close: signal at the close of day t, fill at the close of day t+1.
# Idle cash is held in BIL (1-3 month T-bills); fees are a flat 10 bp of traded value.
# At the end the algorithm logs one line "R41_STATS {...}" computed from its own daily NAV.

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


class MostTradedRiskResearch(QCAlgorithm):

    def initialize(self):
        gp = self.get_parameter
        self.risk = gp("risk", "vt")
        self.target, self.target_dn = float(gp("target", 0.15)), float(gp("target_dn", 0.12))
        self.thr, self.q, self.win = float(gp("thr", 0.25)), float(gp("q", 0.80)), int(gp("win", 21))
        self.band, self.cap_w = float(gp("band", 0.10)), float(gp("cap", 0.20))
        self.stop, self.stop_k = gp("stop", "none"), float(gp("stop_k", 0.15))
        self.uni = gp("uni", "etf")
        win_name = gp("window", "IS")
        self.run_name = gp("label", f"{self.risk}@{win_name}")
        start, end = self.window = (gp("start", WINDOWS.get(win_name, ("", ""))[0]), gp("end", WINDOWS.get(win_name, ("", ""))[1]))
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)
        self.n = 15
        fee_bps = float(gp("fee_bps", 10))

        self.set_security_initializer(BpsSecurityInitializer(
            self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices), fee_bps))
        self.universe_settings.resolution = Resolution.DAILY
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        if self.uni == "coarse":
            self.add_universe(self.select_coarse)
        else:
            self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_members))
        self.set_benchmark(self.spy)

        self.members = []
        self.lst = []               # current list, best rank first
        self.base = {}              # symbol -> base weight
        self.target_w = {}          # symbol -> weight before the risk scale
        self.blocked, self.entry, self.peak = set(), {}, {}
        self.scale = 1.0
        self.need_rebuild = True
        self.last_trade_day = None
        self.rec = {"nav": [], "expo": [], "spy": [], "bil": []}
        self.trade_days = set()
        self.traded = 0.0

        self.schedule.on(self.date_rules.every_day(self.spy), self.time_rules.after_market_open(self.spy, 30), self.daily)

    # ---- universe ---------------------------------------------------------------------------
    def select_members(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members

    def select_coarse(self, coarse):
        top = sorted([c for c in coarse if c.has_fundamental_data and c.price > 5], key=lambda c: c.dollar_volume, reverse=True)[:500]
        self.members = [c.symbol for c in top]
        return self.members

    # ---- scheduled logic ----------------------------------------------------------------------
    def daily(self):
        self.record()
        today = self.time.date()
        first_of_month = self.last_trade_day is None or today.month != self.last_trade_day.month
        self.last_trade_day = today
        changed = False
        if (first_of_month or self.need_rebuild) and self.members:
            changed = self.rebuild()
        elif first_of_month:
            self.need_rebuild = True
        else:
            changed = self.check_stops()
        if not self.target_w:
            return
        s = self.risk_scale()
        if changed or abs(s - self.scale) > self.band:
            self.scale = s
            self.rebalance()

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
        keep = sorted([s for s in self.lst if rank.get(s, 10 ** 9) < 2 * self.n], key=rank.get)[:self.n]
        fill = [s for s in ranked if s not in keep][: self.n - len(keep)]
        self.lst = sorted(keep + fill, key=rank.get)
        x = np.array([dv[s] for s in self.lst])
        self.base = dict(zip(self.lst, self.capped(x / x.sum())))
        self.need_rebuild = False
        self.blocked = set()
        self.set_targets()
        return True

    def set_targets(self):
        self.target_w = {s: (0.0 if s in self.blocked else w) for s, w in self.base.items()}

    def check_stops(self):
        """Track entry and peak prices of held names; return True if a stop fires today."""
        if self.stop == "none":
            return False
        fired = False
        for s in self.lst:
            if self.portfolio[s].quantity <= 0:
                self.entry.pop(s, None)
                self.peak.pop(s, None)
                continue
            price = self.securities[s].price
            if s not in self.entry:
                self.entry[s] = self.portfolio[s].average_price
                self.peak[s] = max(self.entry[s], price)
            self.peak[s] = max(self.peak[s], price)
            if s in self.blocked:
                continue
            if (self.stop == "trail" and price < (1 - self.stop_k) * self.peak[s]) or \
               (self.stop == "fixed" and price < (1 - self.stop_k) * self.entry[s]):
                self.blocked.add(s)
                fired = True
        if fired:
            self.set_targets()
        return fired

    def portfolio_returns(self, days):
        syms = [s for s, w in self.target_w.items() if w > 0]
        px = self.history(syms, days + 1, Resolution.DAILY)["close"].unstack(0)
        rets = px.pct_change().iloc[1:].fillna(0.0)
        w = np.array([self.target_w[s] for s in rets.columns])
        return rets.values @ w

    def risk_scale(self):
        if self.risk == "none" or not any(w > 0 for w in self.target_w.values()):
            return 1.0
        if self.risk == "cvt":
            r = self.portfolio_returns(252 + self.win)
            vols = np.array([r[i - self.win:i].std(ddof=1) for i in range(self.win, len(r) + 1)]) * np.sqrt(252)
            vol = vols[-1]
            return 1.0 if vol <= np.quantile(vols[:-1], self.q) else min(1.0, self.target / vol)
        r = self.portfolio_returns(self.win)
        if self.risk == "dvt":
            vol = float(np.sqrt(2 * np.mean(np.minimum(r, 0.0) ** 2)) * np.sqrt(252))
        else:
            vol = float(r.std(ddof=1) * np.sqrt(252))
        if vol <= 0:
            return 1.0
        if self.risk == "avt":
            return 1.0 if vol <= self.thr else min(1.0, self.target / vol)
        target = self.target
        if self.risk == "tvt":
            spy = self.history(self.spy, 200, Resolution.DAILY)["close"]
            target = self.target if self.securities[self.spy].price > spy.mean() else self.target_dn
        return min(1.0, target / vol)

    # ---- orders -------------------------------------------------------------------------------
    def rebalance(self):
        tpv = self.portfolio.total_portfolio_value
        weights = {s: w * self.scale for s, w in self.target_w.items()}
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
            over = w > self.cap_w + 1e-12
            if not over.any():
                break
            excess = (w[over] - self.cap_w).sum()
            w[over] = self.cap_w
            free = ~over & (w < self.cap_w)
            if not free.any():
                break
            w[free] += excess * w[free] / w[free].sum()
        return w
