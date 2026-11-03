# region imports
from AlgorithmImports import *
# endregion
import json
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf

# Round 5 equity sleeve (docs/16_round5_execution_protocol.md, sections 1 and 2).
#
# Monthly (first trading day, using closes through the previous month end), among S&P 500 members
# (SPY constituents) with >= 252 days of history, ranked by 63-day average dollar volume (one slot per issuer):
#   sel = dv15  top 15, a held name stays until its rank passes 30, weights by dollar volume (version 4.1)
#         dv50  top 50, weights by dollar volume
#         bl    top 50, Black-Litterman weights: prior = dollar-volume weights, views from residual momentum
#               with strength k (Q = Pi + k sd(Pi) z), Ledoit-Wolf covariance, long only
#         rm15  among the top 50, the 15 with the highest residual momentum (a held name stays until its
#               residual-momentum rank passes 30), weights by dollar volume
#   every weight is capped at "cap" (20%).
# Residual momentum (Blitz, Huij & Martens 2011): monthly returns over the last 36 months regressed on
# market = SPY, size = IWM - SPY, value = IWD - IWF; score = sum / std of the residuals of months t-12..t-2;
# at least 24 months; cross-sectional z-score clipped at +-3.
# Daily risk layer (21-day realized vol of the stock portfolio, sigma):
#   hedge = sell  scale = min(1, target / sigma); trade when the scale moves by more than "band"  (version 4.1)
#           none  scale 1
#           es    stocks at scale 1; short N = h beta V / (F x 50) E-mini S&P 500 futures, h = max(0, 1 - target / sigma),
#                 beta = 252-day beta of the stock portfolio on SPY; adjust when h moves by more than "band"
#           put   stocks at scale 1; buy about 3-month SPY put spreads (long ~90%, short ~80% of spot) on
#                 notional h beta V, held until 5 days before expiry; top up at each month start and when h
#                 rises by more than "band"
# uni = etf: SPY constituents (QC data from 2009-08); coarse: the 500 US stocks with the highest daily
# dollar volume that have fundamental data (QC data from 1998).
# Stock orders are market-on-close (signal at the close of day t, fill at the close of day t+1), 10 bp;
# futures 3 bp of notional; options $0.65 per contract. Idle cash is held in BIL.
# At the end the algorithm logs one line "R41_STATS {...}" computed from its own daily NAV.

WINDOWS = {"IS": ("2015-01-01", "2019-12-31"), "pre": ("2009-08-01", "2014-12-31"), "S": ("2000-01-01", "2009-12-31")}
SHARE_CLASSES = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA")]
FACTOR_ETFS = ["IWM", "IWD", "IWF"]


class BpsFeeModel(FeeModel):
    def __init__(self, bps):
        super().__init__()
        self.rate = bps / 1e4

    def get_order_fee(self, parameters):
        value = abs(parameters.order.quantity) * parameters.security.price
        return OrderFee(CashAmount(self.rate * value, "USD"))


class NotionalFeeModel(FeeModel):
    def __init__(self, bps):
        super().__init__()
        self.rate = bps / 1e4

    def get_order_fee(self, parameters):
        sec = parameters.security
        value = abs(parameters.order.quantity) * sec.price * sec.symbol_properties.contract_multiplier
        return OrderFee(CashAmount(self.rate * value, "USD"))


class PerContractFeeModel(FeeModel):
    def __init__(self, usd):
        super().__init__()
        self.usd = usd

    def get_order_fee(self, parameters):
        return OrderFee(CashAmount(self.usd * abs(parameters.order.quantity), "USD"))


class FeeInitializer(BrokerageModelSecurityInitializer):
    def __init__(self, brokerage_model, seeder, bps):
        super().__init__(brokerage_model, seeder)
        self.bps = bps

    def initialize(self, security):
        super().initialize(security)
        if security.type == SecurityType.FUTURE:
            security.set_fee_model(NotionalFeeModel(3))
        elif security.type == SecurityType.OPTION:
            security.set_fee_model(PerContractFeeModel(0.65))
        else:
            security.set_fee_model(BpsFeeModel(self.bps))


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


class EquitySleeve(QCAlgorithm):

    def initialize(self):
        gp = self.get_parameter
        self.sel, self.k = gp("sel", "dv15"), float(gp("k", 1.0))
        self.hedge = gp("hedge", "sell")
        self.target, self.win = float(gp("target", 0.15)), int(gp("win", 21))
        self.band, self.cap_w = float(gp("band", 0.10)), float(gp("cap", 0.20))
        self.uni = gp("uni", "etf")
        win_name = gp("window", "IS")
        self.run_name = gp("label", f"{self.sel}_{self.hedge}@{win_name}")
        start, end = self.window = (gp("start", WINDOWS.get(win_name, ("", ""))[0]), gp("end", WINDOWS.get(win_name, ("", ""))[1]))
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)
        self.n, self.n_wide = 15, 50

        self.set_security_initializer(FeeInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices),
                                                     float(gp("fee_bps", 10))))
        self.universe_settings.resolution = Resolution.DAILY
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.factor_syms = [self.add_equity(t, Resolution.DAILY).symbol for t in FACTOR_ETFS]
        self.aux = {self.spy, self.bil, *self.factor_syms}
        if self.uni == "coarse":
            self.add_universe(self.select_coarse)
        else:
            self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_members))
        self.set_benchmark(self.spy)
        self.es = None
        if self.hedge == "es":
            self.es = self.add_future(Futures.Indices.SP_500_E_MINI, Resolution.HOUR,
                                      data_normalization_mode=DataNormalizationMode.BACKWARDS_RATIO,
                                      data_mapping_mode=DataMappingMode.OPEN_INTEREST, contract_depth_offset=0)
        self.opt, self.chain = None, None
        if self.hedge == "put":
            opt = self.add_option("SPY", Resolution.DAILY)
            opt.set_filter(lambda u: u.puts_only().strikes(-120, 0).expiration(45, 130))
            self.opt = opt.symbol

        self.members = []
        self.lst = []
        self.rm_lst = []
        self.base = {}
        self.target_w = {}
        self.scale = 1.0
        self.h = 0.0
        self.h_topped = 0.0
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

    def on_data(self, slice):
        for sym, ev in slice.symbol_changed_events.items():
            if sym.security_type != SecurityType.FUTURE:          # ticker changes of stocks need no action
                continue
            old = ev.old_symbol
            qty = self.portfolio[old].quantity
            if qty == 0:
                continue
            new = self.add_future_contract(ev.new_symbol).symbol
            self.liquidate(old, tag="roll")
            self.market_order(new, qty, tag="roll")
        if self.opt is not None:
            chain = slice.option_chains.get(self.opt)
            if chain is not None:
                self.chain = chain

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
        if not self.target_w:
            return
        if self.hedge == "sell":
            s = self.vol_scale()
            if changed or abs(s - self.scale) > self.band:
                self.scale = s
                self.rebalance()
        else:
            if changed:
                self.scale = 1.0
                self.rebalance()
            if self.hedge in ("es", "put"):
                self.overlay(first_of_month)
        self.plot("Risk", "Stock exposure", float(sum(self.target_w.values()) * self.scale))

    def rebuild(self):
        syms = [s for s in self.members if s not in self.aux]
        hist = self.history(syms, 253, Resolution.DAILY)
        if hist.empty:
            return False
        close = hist["close"].unstack(0)
        volume = hist["volume"].unstack(0)
        enough = close.count() >= 252
        dv = (close * volume).iloc[-63:].mean()[enough].dropna().sort_values(ascending=False)
        ranked = self.dedupe(list(dv.index))
        if self.sel == "dv15":
            rank = {s: i for i, s in enumerate(ranked)}
            keep = sorted([s for s in self.lst if rank.get(s, 10 ** 9) < 2 * self.n], key=rank.get)[:self.n]
            fill = [s for s in ranked if s not in keep][: self.n - len(keep)]
            self.lst = sorted(keep + fill, key=rank.get)
            x = np.array([dv[s] for s in self.lst])
            self.base = dict(zip(self.lst, self.capped(x / x.sum())))
        else:
            wide = ranked[:self.n_wide]
            x = np.array([dv[s] for s in wide])
            w_dv = self.capped(x / x.sum())
            if self.sel == "dv50":
                self.base = dict(zip(wide, w_dv))
            else:
                z, px = self.residual_momentum(wide)
                if self.sel == "rm15":
                    order = list(z.sort_values(ascending=False).index)
                    order += [s for s in wide if s not in z.index]      # names without a score go last, by dollar volume
                    rk = {s: i for i, s in enumerate(order)}
                    keep = sorted([s for s in self.rm_lst if rk.get(s, 10 ** 9) < 2 * self.n], key=rk.get)[:self.n]
                    fill = [s for s in order if s not in keep][: self.n - len(keep)]
                    self.rm_lst = sorted(keep + fill, key=rk.get)
                    xs = np.array([dv[s] for s in self.rm_lst])
                    self.base = dict(zip(self.rm_lst, self.capped(xs / xs.sum())))
                else:
                    self.base = self.black_litterman(wide, w_dv, z, px)
        self.need_rebuild = False
        self.target_w = dict(self.base)
        return True

    # ---- signals and weights ------------------------------------------------------------------
    def residual_momentum(self, names):
        px = self.history(names + [self.spy] + self.factor_syms, 800, Resolution.DAILY)["close"].unstack(0)
        me = px.groupby([px.index.year, px.index.month]).last()
        mr = me.pct_change(fill_method=None).iloc[1:].iloc[-36:]
        col = lambda s: mr[s].values if s in mr.columns else np.full(len(mr), np.nan)
        iwm, iwd, iwf = self.factor_syms
        f = np.column_stack([col(self.spy), col(iwm) - col(self.spy), col(iwd) - col(iwf)])
        X = np.column_stack([np.ones(len(mr)), f])
        fx = np.isfinite(X).all(axis=1)
        scores = {}
        for s in names:
            if s not in mr.columns:
                continue
            y = mr[s].values
            ok = np.isfinite(y) & fx
            if ok.sum() < 24:
                continue
            b = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
            e = y - X @ b
            e = e[-12:-1]
            e = e[np.isfinite(e)]
            if len(e) < 8 or e.std(ddof=1) <= 0:
                continue
            scores[s] = e.sum() / e.std(ddof=1)
        v = pd.Series(scores, dtype=float)
        z = ((v - v.mean()) / v.std(ddof=1)).clip(-3, 3) if len(v) > 2 else v * 0.0
        return z, px

    def black_litterman(self, names, w_dv, z, px):
        r = px.reindex(columns=names).pct_change().iloc[-252:].fillna(0.0)
        S = LedoitWolf().fit(r.values).covariance_ * 252
        delta, tau = 2.5, 0.05
        pi = delta * S @ w_dv
        zz = np.array([float(z.get(s, 0.0)) for s in names])
        Q = pi + self.k * pi.std() * zz
        tS = tau * S
        inv_tS = np.linalg.inv(tS)
        inv_om = np.diag(1.0 / np.diag(tS))
        M = np.linalg.inv(inv_tS + inv_om)
        mu = M @ (inv_tS @ pi + inv_om @ Q)
        Sp = S + M
        n = len(names)
        res = minimize(lambda w: -(w @ mu - 0.5 * delta * w @ Sp @ w), w_dv,
                       jac=lambda w: -(mu - delta * Sp @ w), method="SLSQP",
                       bounds=[(0.0, self.cap_w)] * n,
                       constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1.0, "jac": lambda w: np.ones(n)}],
                       options={"maxiter": 500, "ftol": 1e-12})
        w = np.clip(res.x if res.success else w_dv, 0.0, self.cap_w)
        w[w < 0.0025] = 0.0
        w = self.capped(w / w.sum())
        self.plot("BL", "Names held", float((w > 0).sum()))
        self.plot("BL", "Active share", float(0.5 * np.abs(w - w_dv).sum()))
        return {s: float(x) for s, x in zip(names, w) if x > 0}

    # ---- risk layer ---------------------------------------------------------------------------
    def stock_returns(self, days):
        syms = [s for s, w in self.target_w.items() if w > 0]
        px = self.history(syms + [self.spy], days + 1, Resolution.DAILY)["close"].unstack(0)
        rets = px.pct_change().iloc[1:].fillna(0.0)
        w = np.array([self.target_w.get(s, 0.0) for s in rets.columns if s != self.spy])
        cols = [s for s in rets.columns if s != self.spy]
        return rets[cols].values @ w, rets[self.spy].values if self.spy in rets.columns else None

    def vol_now(self):
        r, _ = self.stock_returns(self.win)
        return float(r.std(ddof=1) * np.sqrt(252))

    def vol_scale(self):
        vol = self.vol_now()
        return 1.0 if vol <= 0 else min(1.0, self.target / vol)

    def beta_now(self):
        r, m = self.stock_returns(252)
        if m is None or m.std() <= 0:
            return 1.0
        return float(np.cov(r, m, ddof=1)[0, 1] / m.var(ddof=1))

    def overlay(self, first_of_month):
        vol = self.vol_now()
        h = max(0.0, 1.0 - self.target / vol) if vol > 0 else 0.0
        V = self.portfolio.total_portfolio_value * sum(self.target_w.values())
        if self.hedge == "es":
            if abs(h - self.h) <= self.band and not first_of_month:
                return
            self.h = h
            mapped = self.es.mapped
            if mapped is None:
                return
            if not self.securities.contains_key(mapped):        # the mapped contract is not a security until added
                self.add_future_contract(mapped, Resolution.HOUR)
            F = self.securities[mapped].price
            if F <= 0:
                F = self.securities[self.es.symbol].price
            if F <= 0:
                return
            n = -int(round(h * self.beta_now() * V / (F * 50))) if h > 0 else 0
            delta = n - self.portfolio[mapped].quantity
            if delta != 0:
                self.market_order(mapped, delta, tag="hedge")
            self.plot("Hedge", "h", h)
            self.plot("Hedge", "ES contracts", float(n))
            return
        # put spreads
        today = self.time.date()
        for kv in self.portfolio:
            hd = kv.value
            if hd.invested and hd.symbol.security_type == SecurityType.OPTION and (hd.symbol.id.date.date() - today).days <= 5:
                self.liquidate(hd.symbol, tag="close before expiry")
        if self.portfolio[self.spy].quantity != 0:                    # shares from an exercise or assignment
            self.liquidate(self.spy, tag="exercise cleanup")
        self.h = h
        self.plot("Hedge", "h", h)
        if not (first_of_month or h > self.h_topped + self.band) or h <= 0 or self.chain is None:
            if h <= 0:
                self.h_topped = 0.0
            return
        spot = self.securities[self.spy].price
        held = sum(hd.quantity for hd in (kv.value for kv in self.portfolio)
                   if hd.invested and hd.symbol.security_type == SecurityType.OPTION and hd.quantity > 0)
        need = h * self.beta_now() * V / (100 * spot) - held
        if need < 1:
            self.h_topped = max(self.h_topped, h)
            return
        puts = [c for c in self.chain if c.right == OptionRight.PUT]
        if not puts:
            return
        expiry = min({c.expiry for c in puts}, key=lambda e: abs((e.date() - today).days - 90))
        strikes = sorted({c.strike for c in puts if c.expiry == expiry})
        hi = min(strikes, key=lambda k: abs(k - 0.90 * spot))
        lo = min(strikes, key=lambda k: abs(k - 0.80 * spot))
        if lo >= hi:
            return
        self.buy(OptionStrategies.bear_put_spread(self.opt, hi, lo, expiry), int(need))
        self.h_topped = h
        self.plot("Hedge", "Spreads bought", float(int(need)))

    # ---- orders -------------------------------------------------------------------------------
    def rebalance(self):
        tpv = self.portfolio.total_portfolio_value
        weights = {s: w * self.scale for s, w in self.target_w.items()}
        weights[self.bil] = max(0.0, 0.99 - sum(weights.values()))
        held = [kv.key for kv in self.portfolio if kv.value.invested and kv.key.security_type == SecurityType.EQUITY]
        orders = []
        for s in set(held) | set(weights):
            if s == self.spy:
                continue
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
        self.plot("Risk", "Vol scale", self.scale)

    # ---- statistics ---------------------------------------------------------------------------
    def record(self):
        tpv = self.portfolio.total_portfolio_value
        stocks = sum(kv.value.holdings_value for kv in self.portfolio
                     if kv.value.invested and kv.key.security_type == SecurityType.EQUITY and kv.key != self.bil)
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
