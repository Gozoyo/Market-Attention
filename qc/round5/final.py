# region imports
from AlgorithmImports import *
# endregion
import json
import numpy as np

# Round 5 final version (docs/16_round5_execution_protocol.md, sections 4 and 5): version 4.1 plus a total-volatility target
# with a leverage cap.
#
# Monthly (first trading day, using closes through the previous month end):
#   rank S&P 500 members (SPY constituents) with >= 252 days of history by 63-day average dollar volume, one slot
#   per issuer; hold the top 15, a held name stays until its rank passes 30; weights by dollar volume, <= 20% each.
# Every day:
#   version 4.1 sleeve    s = min(1, 15% / 21-day vol of the stock portfolio at those weights), changed only when it
#                         moves by more than "band" (10%) or at the monthly rebuild; sleeve weights = s x base weights.
#   round 5 scale         k = min(L, target / 21-day vol of the sleeve's own daily returns), where the sleeve's
#                         return is what its weights earned since the previous close (idle part in BIL), so the
#                         rule is the one the portfolio layer of docs/16_round5_execution_protocol.md section 4 was tested with.
#                         k is traded when it moves by more than "band"; the sleeve's own changes are traded at
#                         the current k. Holdings = k x sleeve weights.
# Stock exposure above 99% of NAV is financed in the margin account at the BIL return + "spread" (1%) a year,
# charged daily on the negative cash balance. Idle cash is held in BIL.
# Orders are market-on-close: signal at the close of day t, fill at the close of day t+1; fees 10 bp.
# At the end the algorithm logs "R41_STATS {...}" computed from its own daily NAV.

SHARE_CLASSES = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA")]


class BpsFeeModel(FeeModel):
    def __init__(self, bps):
        super().__init__()
        self.rate = bps / 1e4

    def get_order_fee(self, parameters):
        value = abs(parameters.order.quantity) * parameters.security.price
        return OrderFee(CashAmount(self.rate * value, "USD"))


class FeeInitializer(BrokerageModelSecurityInitializer):
    def __init__(self, brokerage_model, seeder, bps):
        super().__init__(brokerage_model, seeder)
        self.bps = bps

    def initialize(self, security):
        super().initialize(security)
        security.set_fee_model(BpsFeeModel(self.bps))
        if security.type == SecurityType.EQUITY:
            security.set_leverage(2.0)                 # Reg T margin account


def stats_of(r, rf):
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


class Round5Final(QCAlgorithm):

    def initialize(self):
        gp = self.get_parameter
        self.target, self.lev = float(gp("target", 0.15)), float(gp("lev", 1.0))
        self.cap15, self.win, self.band = 0.15, 21, float(gp("band", 0.10))
        self.cap_w, self.spread = 0.20, float(gp("spread", 0.01))
        self.uni = gp("uni", "etf")
        start, end = gp("start", "2015-01-01"), gp("end", "2019-12-31")
        self.window = (start, end)
        self.run_name = gp("label", f"t{self.target}_L{self.lev}")
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)
        self.n = 15
        self.set_security_initializer(FeeInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices),
                                                     float(gp("fee_bps", 10))))
        self.universe_settings.resolution = Resolution.DAILY
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        if self.uni == "coarse":
            self.add_universe(self.select_coarse)
        else:
            self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_members))
        self.set_benchmark(self.spy)
        self.members, self.lst, self.base = [], [], {}
        self.s, self.k, self.scale = 1.0, 0.0, 0.0
        self.w_calls, self.p_last, self.sleeve_r = [], {}, []
        self.need_rebuild = True
        self.last_trade_day = None
        self.last_bil = None
        self.borrow_paid = 0.0
        self.rec = {"nav": [], "expo": [], "spy": [], "bil": []}
        self.trade_days = set()
        self.traded = 0.0
        self.schedule.on(self.date_rules.every_day(self.spy), self.time_rules.after_market_open(self.spy, 30), self.daily)

    def select_members(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members

    def select_coarse(self, coarse):
        top = sorted([c for c in coarse if c.has_fundamental_data and c.price > 5], key=lambda c: c.dollar_volume, reverse=True)[:500]
        self.members = [c.symbol for c in top]
        return self.members

    def daily(self):
        self.charge_borrowing()
        self.record()
        today = self.time.date()
        first_of_month = self.last_trade_day is None or today.month != self.last_trade_day.month
        self.last_trade_day = today
        changed = False
        if (first_of_month or self.need_rebuild) and self.members:
            changed = self.rebuild()
        elif first_of_month:
            self.need_rebuild = True
        self.track_sleeve()
        if not self.base:
            return
        vol = self.base_vol()
        s_new = 1.0 if vol <= 0 else min(1.0, self.cap15 / vol)
        sleeve_changed = changed or abs(s_new - self.s) > self.band
        if sleeve_changed:
            self.s = s_new
        w_now = {sym: self.s * w for sym, w in self.base.items()}
        self.w_calls = (self.w_calls + [w_now])[-3:]
        if len(self.sleeve_r) >= self.win:
            rv = float(np.std(self.sleeve_r[-self.win:], ddof=1) * np.sqrt(252))
        else:
            rv = self.s * vol                                   # until the sleeve has 21 returns: its ex-ante vol
        k_new = self.lev if rv <= 0 else min(self.lev, self.target / rv)
        k_changed = self.k == 0.0 or abs(k_new - self.k) > self.band
        if k_changed:
            self.k = k_new
        if sleeve_changed or k_changed:
            self.scale = self.k * self.s
            self.rebalance()
        self.plot("Risk", "Stock exposure", float(sum(self.base.values()) * self.scale))
        self.plot("Risk", "k", self.k)

    def track_sleeve(self):
        """Return of the version-4.1 sleeve over the last session: the weights decided two calls ago were filled at
        the previous-but-one close and earned the move to the last close (prices seen now)."""
        bil = self.securities[self.bil].price
        names = set().union(*self.w_calls[-2:]) if self.w_calls else set()
        now = {s: self.securities[s].price for s in names}
        if len(self.w_calls) >= 2 and self.p_last:
            w = self.w_calls[-2]
            r, tot = 0.0, 0.0
            for s, wt in w.items():
                p0, p1 = self.p_last.get(s, 0.0), now.get(s, 0.0)
                if p0 > 0 and p1 > 0:
                    r += wt * (p1 / p0 - 1)
                    tot += wt
            b0 = self.p_last.get(self.bil, 0.0)
            r += (1 - tot) * (bil / b0 - 1 if b0 > 0 and bil > 0 else 0.0)
            self.sleeve_r.append(r)
        self.p_last = dict(now)
        self.p_last[self.bil] = bil

    def charge_borrowing(self):
        price = self.securities[self.bil].price
        rate = 0.0
        if self.last_bil and price > 0:
            rate = price / self.last_bil - 1
        if price > 0:
            self.last_bil = price
        cash = self.portfolio.cash
        if cash < 0:
            cost = -cash * (max(rate, 0.0) + self.spread / 252)
            self.portfolio.set_cash(cash - cost)
            self.borrow_paid += cost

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
        return True

    def base_vol(self):
        syms = [s for s, w in self.base.items() if w > 0]
        px = self.history(syms, self.win + 1, Resolution.DAILY)["close"].unstack(0)
        rets = px.pct_change().iloc[1:].fillna(0.0)
        w = np.array([self.base[s] for s in rets.columns])
        return float((rets.values @ w).std(ddof=1) * np.sqrt(252))

    def rebalance(self):
        tpv = self.portfolio.total_portfolio_value
        weights = {s: w * self.scale for s, w in self.base.items()}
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
        self.plot("Risk", "Scale", self.scale)

    def record(self):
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
        expo = np.array(self.rec["expo"][1:])
        out = {"run": self.run_name, "start": self.window[0], "end": self.window[1], **stats_of(r, rf),
               "avg_exposure": float(expo.mean()), "max_exposure": float(expo.max()), "levered_days": float((expo > 1.0).mean()),
               "borrow_cost_x_nav": self.borrow_paid / float(np.mean(nav)) / years,
               "trade_days_per_year": len(self.trade_days) / years,
               "annual_traded_x_nav": self.traded / float(np.mean(nav)) / years,
               "spy": {k: v for k, v in stats_of(rs, rf).items() if k in ("total_return", "cagr", "sharpe", "max_dd")}}
        out = {k: (round(float(v), 6) if isinstance(v, (float, np.floating)) else v) for k, v in out.items()}
        out["spy"] = {k: round(float(v), 6) for k, v in out["spy"].items()}
        self.log("R41_STATS " + json.dumps(out))
        for k in ("total_return", "cagr", "sharpe", "ann_vol", "max_dd", "underwater_months", "avg_exposure", "max_exposure",
                  "levered_days", "borrow_cost_x_nav", "trade_days_per_year", "annual_traded_x_nav"):
            self.set_runtime_statistic(f"R41 {k}", f"{out[k]:.4f}")
        for k, v in out["spy"].items():
            self.set_runtime_statistic(f"SPY {k}", f"{v:.4f}")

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
        w = np.array(w, dtype=float).copy()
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
