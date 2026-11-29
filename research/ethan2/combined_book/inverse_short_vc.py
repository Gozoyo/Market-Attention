"""Short the lowest earnings yields and gross profitability in two 15-slot sleeves.

The portfolio rules were fixed before viewing portfolio results. Monthly ranks use
the preceding month-end information. The pre-cost target is at most 100% gross,
one thirtieth per issuer, and is scaled by F1's 21-session volatility estimate.
"""

from AlgorithmImports import *
from collections import Counter
from datetime import date, datetime, time, timedelta
import json
import math
from typing import NamedTuple

import numpy as np
from factor_lib import fundamental_snapshot
from short_weights import COUNTS, GROSS, NAME_CAP, VOL_WEIGHTINGS, WEIGHTINGS, context_ranking, target_weights


US_EXCHANGES = {"NYS", "NYSE", "NAS", "NASDAQ", "ASE", "AMEX", "BTS", "BATS", "IEX", "ARC", "ARCA"}
START = "2018-01-02"
END = "2026-10-30"
CAPITAL = 1_000_000
SLEEVE_SIZE = 15
SLOT = 1 / (2 * SLEEVE_SIZE)
VOL_TARGET = .07
VOL_BAND = .10
ADV_FRACTION = .01
VOL_STOPS = {"vol": (2, .02), "wide": (3, .05)}
WINDOWS = {
    "full": (START, END),
    "2018-2019": ("2018-01-02", "2019-12-31"),
    "2020-onward": ("2020-01-02", END),
    "2020-crash": ("2020-02-20", "2020-03-23"),
    "2020-rebound": ("2020-03-24", "2020-12-31"),
    "2022": ("2022-01-03", "2022-12-30"),
}


class Candidate(NamedTuple):
    symbol: object
    issuer: str
    price: float
    earnings_yield: float
    profitability: float
    market_cap: float = math.nan


class TradeFee(FeeModel):
    def get_order_fee(self, parameters):
        fee = abs(parameters.order.quantity) * parameters.security.price * .001
        return OrderFee(CashAmount(fee, "USD"))


class StopFirstFillModel(EquityFillModel):
    """Prioritize a resting stop when it and a close rebalance share a bar."""

    def __init__(self, algorithm):
        super().__init__()
        self.algorithm = algorithm

    def market_on_close_fill(self, asset, order):
        fill = super().market_on_close_fill(asset, order)
        if fill.fill_quantity == 0:
            return fill
        algorithm = self.algorithm
        symbol = order.symbol
        ticket = algorithm.stops.get(symbol)
        if symbol in algorithm.stopped:
            return OrderEvent(order, algorithm.utc_time, OrderFee.ZERO)
        if ticket is not None:
            stop = algorithm.transactions.get_order_by_id(ticket.order_id)
            bar = asset.cache.get_data[TradeBar]()
            if (stop is not None and stop.status in (OrderStatus.SUBMITTED, OrderStatus.UPDATE_SUBMITTED)
                    and bar is not None and bar.end_time == algorithm.time
                    and bar.high >= stop.stop_price):
                return OrderEvent(order, algorithm.utc_time, OrderFee.ZERO)
        return fill


class DownsideFactorShortBook(QCAlgorithm):
    def initialize(self):
        start, end = (self.get_parameter("start", START), self.get_parameter("end", END))
        self.set_start_date(*map(int, start.split("-")))
        self.set_end_date(*map(int, end.split("-")))
        self.set_cash(CAPITAL)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.MARGIN)
        self.settings.daily_precise_end_time = True
        self.settings.seed_initial_prices = True
        self.stop_mode = self.get_parameter("stops", "daily")
        if self.stop_mode not in ("daily", "control", "tight", *VOL_STOPS):
            raise ValueError("stops must be daily, control, tight, vol, or wide")
        self.intraday = self.stop_mode != "daily"
        self.weighting = self.get_parameter("weighting", "")
        self.selection_mode = self.get_parameter("selection", "sma")
        self.name_count = int(self.get_parameter("names", str(2 * SLEEVE_SIZE)))
        if self.weighting and (self.weighting not in WEIGHTINGS or self.name_count not in COUNTS
                               or self.selection_mode not in ("sma", "profit") or self.intraday):
            raise ValueError("Invalid weighting study parameters")
        self.target_weights = {}
        self.use_stops = self.stop_mode in ("tight", *VOL_STOPS)
        self.stops = {}
        self.rearm_stops = {}
        self.stopped = set()
        self.stop_distance = {}
        self.add_security_initializer(self.configure_stock)
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.set_benchmark(self.bil)
        self.universe_id = FundamentalUniverse().universe_symbol()
        self.sleeves = [{}, {}]
        self.subscriptions = set()
        self.adv = {}
        self.scale = 0.0
        self.month = None
        self.last_close = None
        self.rows = []
        self.audit = Counter()
        self.retry = False
        if self.intraday:
            self.schedule.on(self.date_rules.every_day(self.spy),
                             self.time_rules.before_market_open(self.spy, 1), self.record_close)
        self.schedule.on(self.date_rules.every_day(self.spy),
                         self.time_rules.after_market_open(self.spy, 30), self.daily)

    def configure_stock(self, security):
        security.set_shortable_provider(InteractiveBrokersShortableProvider())
        security.margin_interest_rate_model = ShortMarginInterestRateModel()
        security.set_fee_model(TradeFee())
        security.set_slippage_model(ConstantSlippageModel(.0005))
        if self.use_stops:
            security.set_fill_model(StopFirstFillModel(self))

    def candidates(self, prior_close, nav):
        signal = prior_close.date()
        midnight = datetime.combine(signal, time.min)
        by_issuer = {}
        seen = 0
        min_dollar_volume = (CAPITAL * NAME_CAP if self.weighting else nav * SLOT) / ADV_FRACTION
        for daily in self.history[FundamentalUniverse](
                [self.universe_id], midnight - timedelta(days=2), self.time):
            collection = daily[self.universe_id]
            for item in collection.data:
                if item.time.date() != signal:
                    continue
                seen += 1
                price = float(item.price)
                if price < 5 or float(item.dollar_volume) < min_dollar_volume:
                    continue
                company, security = item.company_reference, item.security_reference
                if (company.country_id != "USA" or security.exchange_id not in US_EXCHANGES
                        or security.security_type != "ST00000001" or security.is_depositary_receipt
                        or security.common_share_sub_type == "Closed End Fund"):
                    continue
                symbol = item.symbol
                record = fundamental_snapshot(Fundamental.for_date(prior_close, symbol), prior_close)
                eps, gp, assets = (record.get(k, math.nan)
                                   for k in ("eps_ttm", "gross_profit_ttm", "assets"))
                cap = record.get("market_cap", math.nan)
                required = (gp, assets, cap) if self.weighting else (eps, gp, assets)
                if not np.isfinite(required).all() or assets <= 0 or (self.weighting and cap <= 0):
                    self.audit["incomplete_fundamentals"] += 1
                    continue
                issuer = record["issuer_id"] or str(symbol.id)
                candidate = Candidate(symbol, issuer, price, eps / price, gp / assets, cap)
                liquidity = float(item.dollar_volume)
                previous = by_issuer.get(issuer)
                if previous is None or (liquidity, str(symbol.id)) > (previous[0], str(previous[1].symbol.id)):
                    by_issuer[issuer] = liquidity, candidate
        if seen == 0:
            raise RuntimeError(f"No point-in-time universe rows for {signal}")
        return [candidate for _, candidate in by_issuer.values()], seen

    def past(self, symbols, bars, mode):
        if not symbols:
            return None
        return self.history(list(symbols), bars, Resolution.DAILY, fill_forward=False,
                            data_normalization_mode=mode)

    def load_adv(self, candidates, prior_date):
        frame = self.past([c.symbol for c in candidates], 20, DataNormalizationMode.RAW)
        missing = {c.symbol: 0.0 for c in candidates}
        if frame is not None and not frame.empty:
            for symbol, group in frame.groupby(level=0):
                if len(group) == 20 and group.index[-1][1].date() == prior_date:
                    missing[symbol] = float((group["close"] * group["volume"]).mean())
        self.adv.update(missing)

    def select(self, prior_close, nav):
        candidates, universe_rows = self.candidates(prior_close, nav)
        if self.weighting:
            self.select_context(candidates, prior_close, universe_rows)
            return
        ranks = [
            sorted(candidates, key=lambda c: (c.earnings_yield, str(c.symbol.id))),
            sorted(candidates, key=lambda c: (c.profitability, str(c.symbol.id))),
        ]
        chosen = [{}, {}]
        used_issuers = set()
        self.adv.clear()
        borrow = InteractiveBrokersShortableProvider()
        locate = {}
        min_adv = nav * SLOT / ADV_FRACTION

        def add(sleeve, candidate, retention):
            symbol = candidate.symbol
            if len(chosen[sleeve]) >= SLEEVE_SIZE or candidate.issuer in used_issuers:
                return
            if self.adv[symbol] < min_adv:
                return
            if not retention:
                if symbol not in locate:
                    locate[symbol] = borrow.shortable_quantity(symbol, self.time)
                available = locate[symbol]
                if available is None or available < int(nav * SLOT / candidate.price):
                    self.audit["rejected_locates"] += 1
                    return
            chosen[sleeve][symbol] = candidate
            used_issuers.add(candidate.issuer)

        # Give actual incumbents the first pass through their own 2x entry rank.
        incumbents = [
            [c for c in ranking[:2 * SLEEVE_SIZE]
             if c.symbol in previous and self.portfolio[c.symbol].quantity < 0]
            for ranking, previous in zip(ranks, self.sleeves)
        ]
        self.load_adv([c for group in incumbents for c in group], prior_close.date())
        for sleeve, group in enumerate(incumbents):
            for candidate in group:
                add(sleeve, candidate, retention=True)

        # Search the weak decile only. Interleave ranks so neither sleeve owns every overlap.
        stop = math.ceil(len(candidates) / 10)
        for start in range(0, stop, 30):
            if all(len(group) >= SLEEVE_SIZE for group in chosen):
                break
            batches = [r[start:min(start + 30, stop)] for r in ranks]
            needed = {c.symbol: c for group in batches for c in group if c.symbol not in self.adv}
            self.load_adv(list(needed.values()), prior_close.date())
            for pair in zip(*batches):
                for sleeve, candidate in enumerate(pair):
                    add(sleeve, candidate, retention=False)
        self.sleeves = chosen
        self.audit["selection_months"] += 1
        self.audit["slots_at_selection"] += sum(map(len, chosen))
        self.log("SHORT_SELECT " + json.dumps({
            "signal": str(prior_close.date()), "universe": universe_rows, "ranked": len(candidates),
            "earnings_yield": list(map(str, chosen[0])), "profitability": list(map(str, chosen[1])),
        }, separators=(",", ":")))

    def price_signals(self, candidates, prior_date):
        key = f"{self.project_id}/short_weighting/v1/{prior_date}.json"
        if self.object_store.contains_key(key):
            return json.loads(self.object_store.read(key))
        calendar = self.past([self.spy], 253, DataNormalizationMode.ADJUSTED)
        sessions = calendar.index.get_level_values(1)
        if len(sessions) != 253 or sessions[-1].date() != prior_date:
            raise RuntimeError(f"Incomplete signal calendar on {prior_date}")
        scores = {}
        for offset in range(0, len(candidates), 125):
            batch = [row.symbol for row in candidates[offset:offset + 125]]
            frame = self.past(batch, 253, DataNormalizationMode.ADJUSTED)
            if frame is None or frame.empty:
                continue
            closes = frame["close"].unstack(0).reindex(sessions)
            valid = np.isfinite(closes).all() & closes.gt(0).all()
            values = closes.loc[:, valid]
            momentum = values.iloc[-22] / values.iloc[0] - 1
            sma = values.iloc[-1] / values.iloc[-200:].mean() - 1
            scores.update({str(symbol.id): [float(momentum[symbol]), float(sma[symbol])] for symbol in values})
        if scores:
            self.object_store.save_string(key, json.dumps(scores, separators=(",", ":")))
        return scores

    def select_context(self, candidates, prior_close, universe_rows):
        prices = self.price_signals(candidates, prior_close.date())
        ranking, scores, matched = context_ranking(candidates, prices, self.selection_mode)
        self.adv.clear()
        borrow = InteractiveBrokersShortableProvider()
        chosen = {}
        target_dollars = CAPITAL * GROSS / self.name_count
        for offset in range(0, len(ranking), 30):
            batch = ranking[offset:offset + 30]
            self.load_adv(batch, prior_close.date())
            for row in batch:
                if self.adv[row.symbol] < target_dollars / ADV_FRACTION:
                    continue
                available = borrow.shortable_quantity(row.symbol, self.time)
                if available is None or available < math.ceil(target_dollars / row.price):
                    self.audit["rejected_locates"] += 1
                    continue
                chosen[row.symbol] = row
                if len(chosen) == self.name_count:
                    break
            if len(chosen) == self.name_count:
                break
        volatility = {}
        if self.weighting in VOL_WEIGHTINGS:
            returns = self.trailing_returns(chosen, prior_close.date())
            if returns is not None:
                volatility = {symbol: float(value) for symbol, value in returns.std(ddof=1).items()
                              if np.isfinite(value) and value > 0}
            self.audit["missing_name_vol"] += len(chosen) - len(volatility)
        self.target_weights = target_weights(chosen.values(), scores, self.weighting, volatility)
        self.sleeves = [chosen, {}]
        self.audit["selection_months"] += 1
        self.audit["slots_at_selection"] += len(chosen)
        self.log("SHORT_SELECT " + json.dumps({
            "signal": str(prior_close.date()), "universe": universe_rows, "ranked": matched,
            "gate": len(ranking), "chosen": len(chosen), "target_gross": sum(self.target_weights.values()),
            "max_target": max(self.target_weights.values(), default=0),
            "effective_names": (sum(self.target_weights.values()) ** 2 /
                                sum(weight ** 2 for weight in self.target_weights.values())) if chosen else 0,
        }, separators=(",", ":")))

    def trailing_returns(self, symbols, prior_date):
        frame = self.past(symbols, 22, DataNormalizationMode.ADJUSTED)
        if frame is None or frame.empty:
            return None
        closes = frame["close"].unstack(0).sort_index()
        if (len(closes) != 22 or closes.index[-1].date() != prior_date
                or len(closes.columns) != len(symbols) or closes.iloc[0].isna().any()):
            return None
        return closes.ffill().pct_change(fill_method=None).iloc[1:]

    def risk_scale(self, symbols, prior_date):
        returns = self.trailing_returns(symbols, prior_date)
        if returns is None:
            return None
        if self.stop_mode in VOL_STOPS:
            multiple, minimum = VOL_STOPS[self.stop_mode]
            self.stop_distance = (multiple * returns.std(ddof=1)).clip(lower=minimum).to_dict()
        weights = [self.target_weights[symbol] if self.weighting else SLOT for symbol in returns.columns]
        vol = float((returns @ weights).std(ddof=1) * np.sqrt(252))
        return min(1.0, VOL_TARGET / vol) if vol > 0 else 1.0

    def position_values(self):
        return {s: -float(self.portfolio[s].holdings_value) for s in self.subscriptions
                if self.portfolio[s].quantity < 0}

    def record_close(self):
        spy, bil = self.securities[self.spy], self.securities[self.bil]
        close = spy.cache.get_data[TradeBar]()
        if close is None or close.end_time == self.last_close or not bil.has_data:
            return
        self.last_close = close.end_time
        nav = float(self.portfolio.total_portfolio_value)
        positions = self.position_values()
        gross = sum(positions.values()) / nav if nav > 0 else 0
        largest = max(positions.values(), default=0) / nav if nav > 0 else 0
        self.rows.append((close.end_time.date(), nav, float(spy.price), float(bil.price),
                          gross, len(positions), largest))

    def daily(self):
        self.record_close()
        if self.last_close is None:
            # Prior-session benchmark close establishes the first signal clock.
            frame = self.past([self.spy], 1, DataNormalizationMode.ADJUSTED)
            if frame is None or frame.empty:
                return
            self.last_close = frame.index[-1][1].to_pydatetime()
        nav = float(self.portfolio.total_portfolio_value)
        if nav <= 0:
            return
        month = self.time.year, self.time.month
        monthly = month != self.month
        if monthly:
            self.stopped.clear()
            self.select(self.last_close, nav)
            self.month = month
        targets = (self.sleeves[0].keys() | self.sleeves[1].keys()) - self.stopped
        resolution = Resolution.MINUTE if self.intraday else Resolution.DAILY
        for symbol in sorted(targets - self.subscriptions, key=lambda s: str(s.id)):
            self.add_security(symbol, resolution, fill_forward=False,
                              data_normalization_mode=DataNormalizationMode.RAW)
            self.subscriptions.add(symbol)
        for symbol in sorted(self.subscriptions - targets, key=lambda s: str(s.id)):
            if not self.portfolio[symbol].invested and not self.transactions.get_open_orders(symbol):
                self.remove_security(symbol)
                self.subscriptions.remove(symbol)
        if not self.subscriptions:
            self.scale = 0.0
            return

        estimate = self.risk_scale(targets, self.last_close.date()) if targets else 0.0
        if estimate is None:
            self.audit["vol_missing_days"] += 1
        changed = estimate is not None and abs(estimate - self.scale) > VOL_BAND
        if estimate is not None and (monthly or changed):
            self.scale = estimate
        positions = self.position_values()
        gross = sum(positions.values()) / nav
        stranded = positions.keys() - targets
        gross_limit = GROSS if self.weighting else 1
        if monthly or changed or self.retry or stranded or gross > gross_limit:
            self.retry = False
            # Missing risk data blocks adds. A gross-cap breach triggers covers only.
            self.rebalance(targets, nav, allow_adds=estimate is not None and gross <= gross_limit)

    def rebalance(self, targets, nav, allow_adds):
        orders = []
        for symbol in self.subscriptions:
            security = self.securities[symbol]
            price = float(security.price)
            pending = any(o.type != OrderType.STOP_MARKET for o in self.transactions.get_open_orders(symbol))
            if not security.is_tradable or price <= 0 or pending:
                continue
            held = -int(self.portfolio[symbol].quantity)
            weight = self.target_weights.get(symbol, 0) if self.weighting else SLOT
            target = int(nav * weight * self.scale / price) if symbol in targets else 0
            if target > held:
                if not allow_adds:
                    continue
                available = security.shortable_provider.shortable_quantity(symbol, self.time)
                liquid_shares = int(self.adv.get(symbol, 0.0) * ADV_FRACTION / price)
                target = max(held, min(target, int(available or 0), held + liquid_shares))
            delta = held - target
            if delta and (target == 0 or abs(delta) * price > .0001 * nav):
                orders.append((delta, symbol))
        for delta, symbol in sorted(orders, key=lambda p: (-p[0], str(p[1].id))):
            self.market_on_close_order(symbol, delta, tag="Monthly factor book or volatility cap")

    def on_order_event(self, event):
        if self.use_stops and event.status == OrderStatus.CANCELED:
            ticket = self.stops.get(event.symbol)
            if ticket is not None and ticket.order_id == event.order_id:
                order = self.transactions.get_order_by_id(event.order_id)
                self.stops.pop(event.symbol)
                self.rearm_stops[event.symbol] = float(order.stop_price)
        if event.status == OrderStatus.INVALID:
            self.audit["invalid_orders"] += 1
            self.retry = True
            if self.audit["invalid_orders"] <= 10:
                self.log("SHORT_ORDER " + str(event))
        if event.fill_quantity != 0:
            self.audit["fill_events"] += 1
            self.audit["short_fills" if event.fill_quantity < 0 else "cover_fills"] += 1
            if self.use_stops:
                self.update_protection(event)

    def update_protection(self, event):
        symbol = event.symbol
        order = self.transactions.get_order_by_id(event.order_id)
        ticket = self.stops.get(symbol)
        held = -int(self.portfolio[symbol].quantity)
        if held < 0:
            raise RuntimeError(f"Short book bought excess shares of {symbol}")
        if event.fill_quantity < 0 and symbol in self.stopped:
            raise RuntimeError(f"Re-entered stopped symbol {symbol} before the monthly rebalance")
        if order.type == OrderType.STOP_MARKET:
            self.stopped.add(symbol)
            for pending in self.transactions.get_open_orders(symbol):
                if pending.type == OrderType.MARKET_ON_CLOSE:
                    self.transactions.get_order_ticket(pending.id).cancel("Stop took priority")
            if event.status == OrderStatus.FILLED:
                self.stops.pop(symbol, None)
                self.audit["stop_exits"] += 1
                self.audit["stop_gap_exits"] += int(float(event.fill_price) > float(order.stop_price) * 1.001)
            return
        if held == 0:
            self.rearm_stops.pop(symbol, None)
            if ticket is not None:
                self.stops.pop(symbol, None)
                ticket.cancel("Short closed")
            return
        if ticket is not None:
            if int(ticket.quantity) != held:
                response = ticket.update_quantity(held)
                if not response.is_success:
                    raise RuntimeError(f"Unable to resize {symbol} stop: {response}")
            return
        stop_price = self.rearm_stops.pop(symbol, None)
        if stop_price is None:
            distance = .01 if self.stop_mode == "tight" else self.stop_distance.get(symbol)
            if distance is None or not np.isfinite(distance):
                raise RuntimeError(f"Missing stop distance for {symbol}")
            stop_price = round(float(event.fill_price) * (1 + distance), 2)
        self.place_stop(symbol, held, stop_price)

    def place_stop(self, symbol, held, stop_price):
        ticket = self.stop_market_order(symbol, held, stop_price, tag="Single-stock stop loss")
        if ticket.status == OrderStatus.INVALID:
            raise RuntimeError(f"Unable to protect {symbol}")
        self.stops[symbol] = ticket

    def on_data(self, data):
        for entry in data.delistings:
            if entry.key in self.subscriptions and self.portfolio[entry.key].invested:
                self.audit["held_delisting_" + str(entry.value.type)] += 1
                if entry.value.type == DelistingType.WARNING:
                    self.rearm_stops.pop(entry.key, None)
                    ticket = self.stops.pop(entry.key, None)
                    if ticket is not None:
                        ticket.cancel("Delisting warning")
                    for sleeve in self.sleeves:
                        sleeve.pop(entry.key, None)
                    self.target_weights.pop(entry.key, None)
                    self.log(f"SHORT_DELISTING {self.time} {entry.key}")
        # LEAN cancels working tickets on a ticker change. Keep the original stop level.
        if self.rearm_stops:
            pending, self.rearm_stops = self.rearm_stops, {}
            for symbol, stop_price in pending.items():
                held = -int(self.portfolio[symbol].quantity)
                if held > 0 and symbol not in self.stopped:
                    self.place_stop(symbol, held, stop_price)
                    self.audit["rearmed_stops"] += 1

    def on_end_of_algorithm(self):
        self.record_close()
        self.log("SHORT_AUDIT " + json.dumps(self.audit, separators=(",", ":")))
        self.set_runtime_statistic("Short fills", str(self.audit["short_fills"]))
        self.set_runtime_statistic("Invalid orders", str(self.audit["invalid_orders"]))
        if self.use_stops:
            self.set_runtime_statistic("Stop exits", str(self.audit["stop_exits"]))
        for label, (start, end) in WINDOWS.items():
            start, end = date.fromisoformat(start), date.fromisoformat(end)
            indices = [i for i, r in enumerate(self.rows) if start <= r[0] <= end]
            if not indices:
                continue
            previous = self.rows[indices[0] - 1] if indices[0] else None
            marks = [self.rows[i] for i in indices]
            values = np.array([r[1:] for r in ([previous] if previous else []) + marks])
            nav = values[:, 0]
            returns = nav[1:] / nav[:-1] - 1
            base = values[0]
            stats = {
                "window": label, "first": str(marks[0][0]), "last": str(marks[-1][0]),
                "return": float(nav[-1] / (base[0] if previous else CAPITAL) - 1),
                "spy": float(values[-1, 1] / base[1] - 1),
                "bil": float(values[-1, 2] / base[2] - 1),
                "drawdown": float(np.min(nav / np.maximum.accumulate(nav) - 1)),
                "ann_vol": float(np.std(returns, ddof=1) * np.sqrt(252)) if len(returns) > 1 else 0,
                "mean_gross": float(np.mean([r[4] for r in marks])),
                "max_gross": float(np.max(values[:, 3])),
                "mean_names": float(np.mean([r[5] for r in marks])),
                "max_name": float(np.max(values[:, 5])),
            }
            self.log("SHORT_WINDOW " + json.dumps(stats, separators=(",", ":")))
            if label == "full":
                for key in ("mean_gross", "max_gross", "max_name", "mean_names"):
                    self.set_runtime_statistic(key, f"{stats[key]:.4f}")
