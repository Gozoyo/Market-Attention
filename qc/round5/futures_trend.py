# region imports
from AlgorithmImports import *
# endregion
import json
import numpy as np
import pandas as pd

# Round 5 trend sleeve on futures (docs/16_round5_execution_protocol.md, section 3): time-series momentum with the
# literature's default rules and no tuning.
#
# Monthly (first trading day, 10:00 New York), for each of 28 continuous futures (mapped by open interest,
# backwards-ratio adjusted, so the series has no roll jumps):
#   signal "mop": sign of the 12-month return (Moskowitz, Ooi & Pedersen 2012)
#   signal "hop": mean of the signs of the 1-, 3- and 12-month returns (Hurst, Ooi & Pedersen 2017)
#   notional weight = signal x 40% / (60-day realized vol) / 28, gross notional capped at "gross" x NAV.
# Futures returns are already excess returns, so no cash rate is subtracted from the signal.
# Positions are held in the mapped contract and rolled when the mapping changes. Idle cash is in BIL.
# Signals use daily closes through the previous day; orders are market orders at 10:00 that fill on the
# next hourly bar. Fees: 3 bp of notional per side, rolls included.
# At the end the algorithm logs "R41_STATS {...}" and sets the same numbers as runtime statistics.

FUTURES = {
    "ES": Futures.Indices.SP_500_E_MINI, "NQ": Futures.Indices.NASDAQ_100_E_MINI,
    "YM": Futures.Indices.DOW_30_E_MINI, "NKD": Futures.Indices.NIKKEI_225_DOLLAR,
    "ZF": Futures.Financials.Y_5_TREASURY_NOTE, "ZN": Futures.Financials.Y_10_TREASURY_NOTE,
    "ZB": Futures.Financials.Y_30_TREASURY_BOND,
    "6E": Futures.Currencies.EUR, "6J": Futures.Currencies.JPY, "6B": Futures.Currencies.GBP,
    "6A": Futures.Currencies.AUD, "6C": Futures.Currencies.CAD, "6S": Futures.Currencies.CHF,
    "CL": Futures.Energy.CRUDE_OIL_WTI, "NG": Futures.Energy.NATURAL_GAS, "HO": Futures.Energy.HEATING_OIL,
    "RB": Futures.Energy.GASOLINE,
    "GC": Futures.Metals.GOLD, "SI": Futures.Metals.SILVER, "HG": Futures.Metals.COPPER, "PL": Futures.Metals.PLATINUM,
    "ZC": Futures.Grains.CORN, "ZW": Futures.Grains.WHEAT, "ZS": Futures.Grains.SOYBEANS,
    "ZL": Futures.Grains.SOYBEAN_OIL, "LE": Futures.Meats.LIVE_CATTLE, "HE": Futures.Meats.LEAN_HOGS,
    "SB": Futures.Softs.SUGAR_11,
}
CLASSES = {"equity": ["ES", "NQ", "YM", "NKD"], "rates": ["ZF", "ZN", "ZB"],
           "fx": ["6E", "6J", "6B", "6A", "6C", "6S"], "energy": ["CL", "NG", "HO", "RB"],
           "metals": ["GC", "SI", "HG", "PL"], "ags": ["ZC", "ZW", "ZS", "ZL", "LE", "HE", "SB"]}


class BpsFeeModel(FeeModel):
    """Flat fee in basis points of traded value."""

    def __init__(self, bps):
        super().__init__()
        self.rate = bps / 1e4

    def get_order_fee(self, parameters):
        value = abs(parameters.order.quantity) * parameters.security.price
        return OrderFee(CashAmount(self.rate * value, "USD"))


class NotionalFeeModel(FeeModel):
    """Flat fee in basis points of the traded notional of a futures order."""

    def __init__(self, bps):
        super().__init__()
        self.rate = bps / 1e4

    def get_order_fee(self, parameters):
        sec = parameters.security
        value = abs(parameters.order.quantity) * sec.price * sec.symbol_properties.contract_multiplier
        return OrderFee(CashAmount(self.rate * value, "USD"))


class FeeInitializer(BrokerageModelSecurityInitializer):
    def __init__(self, brokerage_model, seeder, bil_ticker):
        super().__init__(brokerage_model, seeder)
        self.bil_ticker = bil_ticker

    def initialize(self, security):
        super().initialize(security)
        if security.type == SecurityType.FUTURE:
            security.set_fee_model(NotionalFeeModel(3))
        else:
            security.set_fee_model(BpsFeeModel(10))
            if security.symbol.value == self.bil_ticker:
                security.set_leverage(4)        # T-bill ETF accepted as collateral for futures margin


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


class FuturesTrendSleeve(QCAlgorithm):

    def initialize(self):
        gp = self.get_parameter
        self.signal = gp("signal", "mop")
        self.gross = float(gp("gross", 3.0))
        start, end = gp("start", "2010-07-01"), gp("end", "2019-12-31")
        self.run_name = gp("label", f"fut_{self.signal}")
        self.set_start_date(*[int(x) for x in start.split("-")])
        self.set_end_date(*[int(x) for x in end.split("-")])
        self.set_cash(10_000_000)
        self.set_security_initializer(FeeInitializer(self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices), "BIL"))
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.futs = {}
        for tk, t in FUTURES.items():
            self.futs[tk] = self.add_future(t, Resolution.HOUR,
                                            data_normalization_mode=DataNormalizationMode.BACKWARDS_RATIO,
                                            data_mapping_mode=DataMappingMode.OPEN_INTEREST,
                                            contract_depth_offset=0)
        self.tk_of = {f.symbol.value: tk for tk, f in self.futs.items()}
        self.set_benchmark(self.spy)
        self.last_month = None
        self.rec = {"nav": [], "spy": [], "bil": []}
        self.schedule.on(self.date_rules.every_day(self.spy), self.time_rules.after_market_open(self.spy, 30), self.daily)

    def on_data(self, slice):
        for _, ev in slice.symbol_changed_events.items():
            old = ev.old_symbol
            qty = self.portfolio[old].quantity
            if qty == 0:
                continue
            new = self.add_future_contract(ev.new_symbol).symbol
            self.liquidate(old, tag="roll")
            self.market_order(new, qty, tag="roll")

    def closes(self):
        # one request per future: the rows of a continuous history carry the symbol of the contract mapped at
        # the time, so they are re-indexed by time only to get one adjusted series per root
        cols = {}
        for f in self.futs.values():
            df = self.history(f.symbol, 300, Resolution.DAILY)
            if df.empty or "close" not in df.columns:
                continue
            s = df["close"].copy()
            s.index = pd.to_datetime(s.index.get_level_values("time")).normalize()     # exchanges differ in bar times
            cols[f.symbol.value] = s[~s.index.duplicated(keep="last")].sort_index()
        if not cols:
            return None
        return pd.DataFrame(cols).ffill()

    def daily(self):
        self.record()
        m = self.time.month
        if m == self.last_month:
            return
        self.last_month = m
        px = self.closes()
        if px is None or len(px) < 253:
            return
        rets = px.pct_change().iloc[1:]
        vol = rets.iloc[-60:].std() * np.sqrt(252)

        def ret(days):
            return px.iloc[-1] / px.iloc[-1 - days] - 1
        if self.signal == "hop":
            sig = (np.sign(ret(21)) + np.sign(ret(63)) + np.sign(ret(252))) / 3
        else:
            sig = np.sign(ret(252))
        w = sig * (0.40 / vol) / len(FUTURES)
        w = w[np.isfinite(w)]
        g = w.abs().sum()
        if g > self.gross:
            w = w * self.gross / g
        tpv = self.portfolio.total_portfolio_value
        mapped_now = set()
        orders = []
        for csym, wt in w.items():
            if csym not in self.tk_of:
                continue
            f = self.futs[self.tk_of[csym]]
            mapped = f.mapped
            if mapped is None:
                continue
            if not self.securities.contains_key(mapped):        # the mapped contract is not a security until added
                self.add_future_contract(mapped, Resolution.HOUR)
            mapped_now.add(mapped)
            sec = self.securities[mapped]
            price = sec.price if sec.price > 0 else self.securities[f.symbol].price
            unit = price * sec.symbol_properties.contract_multiplier
            if unit <= 0:
                continue
            delta = int(round(wt * tpv / unit)) - self.portfolio[mapped].quantity
            if delta != 0:
                orders.append((mapped, delta))
        # a contract still held but no longer mapped (missed roll) is closed
        for kv in self.portfolio:
            h = kv.value
            if h.invested and h.symbol.security_type == SecurityType.FUTURE and h.symbol not in mapped_now:
                self.liquidate(h.symbol, tag="stale contract")
        for mapped, delta in orders:
            self.market_order(mapped, delta, tag="rebalance")
        self.log(f"rebalance: {len(w)} signals, {len(orders)} orders, gross {w.abs().sum():.2f}")
        # BIL: everything except a small cash buffer (futures need margin, not cash)
        price = self.securities[self.bil].price
        if price > 0:
            delta = int(0.95 * tpv / price) - self.portfolio[self.bil].quantity
            if abs(delta) * price > 1e-3 * tpv:
                self.market_on_close_order(self.bil, delta)
        self.plot("Sleeve", "Gross", float(w.abs().sum()))
        self.plot("Sleeve", "Net", float(w.sum()))
        for cls, tks in CLASSES.items():
            keys = [self.futs[t].symbol.value for t in tks]
            self.plot("Class net", cls, float(sum(w.get(k, 0.0) for k in keys)))

    def record(self):
        self.rec["nav"].append(float(self.portfolio.total_portfolio_value))
        self.rec["spy"].append(float(self.securities[self.spy].price))
        self.rec["bil"].append(float(self.securities[self.bil].price))

    def on_end_of_algorithm(self):
        self.record()
        nav, spy, bil = (np.array(self.rec[k]) for k in ("nav", "spy", "bil"))
        ok = (bil[:-1] > 0) & (spy[:-1] > 0)
        r = (nav[1:] / nav[:-1] - 1)[ok]
        rf = (bil[1:] / np.where(bil[:-1] > 0, bil[:-1], 1) - 1)[ok]
        rs = (spy[1:] / np.where(spy[:-1] > 0, spy[:-1], 1) - 1)[ok]
        out = {"run": self.run_name, **stats_of(r, rf),
               "spy": {k: v for k, v in stats_of(rs, rf).items() if k in ("total_return", "cagr", "sharpe", "max_dd")}}
        out = {k: (round(float(v), 6) if isinstance(v, (float, np.floating)) else v) for k, v in out.items()}
        out["spy"] = {k: round(float(v), 6) for k, v in out["spy"].items()}
        self.log("R41_STATS " + json.dumps(out))
        for k in ("total_return", "cagr", "sharpe", "ann_vol", "max_dd", "underwater_months", "daily_vol", "var95", "worst_day"):
            self.set_runtime_statistic(f"R41 {k}", f"{out[k]:.4f}")
        for k, v in out["spy"].items():
            self.set_runtime_statistic(f"SPY {k}", f"{v:.4f}")
