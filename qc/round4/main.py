# region imports
from AlgorithmImports import *
# endregion
import numpy as np

# Round 4 frozen strategy (docs/09_round4_protocol.md, docs/10_round4_results.md).
# Parameters were chosen on 2015-2019 only; the defaults below are the frozen values.
#
# Monthly (first trading day, using closes through the previous month end):
#   1. Rank S&P 500 members (SPY constituents) with >= 252 days of history by 63-day average
#      dollar volume; one slot per issuer (GOOG/GOOGL etc.). Hold the top 15; a held name stays
#      until its rank passes 30 (Novy-Marx & Velikov buffer).
#   2. Base weights proportional to dollar volume, capped at 3/15 = 20% per name.
# Every second week (and monthly):
#   3. Per-stock trend switch with a band: a name turns off when its 252-day return falls below
#      -5% and back on above +5% (time-series momentum, Moskowitz-Ooi-Pedersen / Antonacci).
#   4. Switched-off weight is shared among names still on, each capped at 1.5x its base weight.
# Every day (risk layer):
#   5. Scale all stock positions by min(1, 15% / realized volatility of the portfolio over the
#      last 21 days); trade only when the scale moves by more than 10 points. No leverage.
# Orders are market-on-close: signal at the close of day t, fill at the close of day t+1.
# Idle cash is held in BIL (1-3 month T-bills); fees are a flat 10 bp of traded value.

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


class MostTradedTrendRotation(QCAlgorithm):

    def initialize(self):
        start = self.get_parameter("start", "2015-01-01")
        end = self.get_parameter("end", "2020-01-01")
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)

        self.n = int(self.get_parameter("n", 15))
        self.vol_target = float(self.get_parameter("vol_target", 0.15))
        self.band = 0.10            # risk-layer trade threshold, fraction of NAV
        self.hyst = 0.05            # switch band on the 252-day return
        self.cap = 3.0 / self.n     # max base weight per name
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

        self.schedule.on(self.date_rules.every_day(self.spy), self.time_rules.after_market_open(self.spy, 30), self.daily)

    # ---- universe ---------------------------------------------------------------------------
    def select_members(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members

    # ---- scheduled logic ----------------------------------------------------------------------
    def daily(self):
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
        elif first_of_week and self.check_week():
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
        keep = sorted([s for s in self.lst if rank.get(s, 10 ** 9) < 2 * self.n], key=rank.get)[:self.n]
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
        stocks = sum(w for s, w in weights.items() if s != self.bil)
        self.plot("Risk", "Stock exposure", stocks)
        self.plot("Risk", "Vol scale", self.scale)
        self.plot("Risk", "Names on", sum(self.on.values()))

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
