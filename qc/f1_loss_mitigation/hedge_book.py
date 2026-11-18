"""Quote-checked SPY option execution for the fixed F1 equity sleeve."""
from AlgorithmImports import *
from datetime import timedelta
from math import exp, log, pi, sqrt
from collections import defaultdict
from hedge_rules import ANNUAL_GROSS_BUDGET, CONTRACT_SIZE, FEE, stock_delta_cut, target_count
from option_surface import implied_vol


class HedgeBook:
    def __init__(self, algo, spec, annual_budget=None):
        self.a = algo
        self.kind, self.schedule, self.delta_only = spec
        self.annual_budget = ANNUAL_GROSS_BUDGET if annual_budget is None else float(annual_budget)
        if not 0 < self.annual_budget <= 0.10:
            raise ValueError("Annual option budget must be between zero and ten percent")
        option = algo.add_option("SPY", Resolution.MINUTE, fill_forward=False)
        # Catalog-only selection. Subscribe to the chosen legs on a roll day.
        option.set_filter(lambda u: u.expiration(0, 0).strikes(0, 0).puts_only())
        self.canonical = option.symbol
        self.plan = None
        self.open_months = set()
        self.premium_by_year = defaultdict(float)
        self.virtual = []
        self.stats = defaultdict(float)
        self.stress, self.high_water = 0., 0.
        self.delta_cut = 0.
        self.as_of = None
        self.active = {}
        algo.schedule.on(algo.date_rules.every_day(algo.spy),
                         algo.time_rules.before_market_close(algo.spy, 25), self.trade)

    def prepare(self, first, flag, cap_scale):
        algo = self.a
        self.as_of = algo.time.date()
        self.plan = None
        self.stress = max(0., 1-cap_scale)
        today = algo.time.date()
        self.virtual = [entry for entry in self.virtual if (entry[0]-today).days > 5]
        self.delta_cut = sum(row[2] for row in self.virtual)
        if self.schedule == "volatility":
            if self.stress <= 0:
                self.high_water = 0.
                return
            eligible = first or self.stress > self.high_water + .10
        elif self.schedule == "quarterly":
            eligible = first and today.month in (1,4,7,10)
        elif self.schedule == "monthly":
            eligible = first
        else:
            eligible = flag is True
        if not eligible:
            return
        month = (today.year, today.month)
        if self.schedule != "volatility" and month in self.open_months:
            return
        self.stats["attempts"] += 1
        self.beta = algo.f1_spy_beta()
        if self.beta is None or self.beta <= 0:
            self.stats["beta_gaps"] += 1
            return
        spot = float(algo.securities[algo.spy].price)
        if spot <= 0:
            return
        puts = [c.symbol for c in algo.option_chain(self.canonical)
                if c.symbol.id.option_right == OptionRight.PUT and
                55 <= (c.symbol.id.date.date() - today).days <= 125]
        if not puts:
            self.stats["catalog_gaps"] += 1
            return
        expiry = min({s.id.date.date() for s in puts}, key=lambda d: (abs((d-today).days-90), d))
        choices = [s for s in puts if s.id.date.date() == expiry]
        ratios = (.90,.80) if self.kind == "spread" else (.95,)
        legs = [min(choices, key=lambda s: (abs(float(s.id.strike_price)/spot-ratio), s.id.strike_price))
                for ratio in ratios]
        if len(set(legs)) != len(legs) or any(abs(float(s.id.strike_price)/spot-r) > .02 for s,r in zip(legs,ratios)):
            self.stats["strike_gaps"] += 1
            return
        for symbol in legs:
            algo.add_option_contract(symbol, Resolution.MINUTE, fill_forward=False)
        self.plan = (expiry, month, legs)

    def quotes(self, symbols):
        algo = self.a
        result = {}
        for qs in algo.history[QuoteBar](symbols, algo.time-timedelta(minutes=2), algo.time,
                                         Resolution.MINUTE, fill_forward=False):
            for item in qs:
                symbol, quote = item.key, item.value
                if quote.end_time != algo.time or quote.is_fill_forward or not quote.bid or not quote.ask:
                    continue
                bid, ask = float(quote.bid.close), float(quote.ask.close)
                if 0 < bid <= ask and float(quote.last_bid_size) > 0 and float(quote.last_ask_size) > 0:
                    result[symbol] = (bid, ask)
        return result

    def trade(self):
        algo = self.a
        today = algo.time.date()
        # Replicate Round 5's implemented pre-expiry handling, including
        # flattening shares delivered on any exercise or early assignment.
        for expiry, symbols in list(self.active):
            quantities = [int(algo.portfolio[s].quantity) for s in symbols]
            if not any(quantities):
                del self.active[(expiry,symbols)]
                continue
            if (expiry-today).days > 5:
                continue
            quotes = self.quotes(list(symbols))
            if not all(s in quotes for s in symbols):
                self.stats["exit_quote_gaps"] += 1
                continue
            if len(symbols) == 2 and quantities[0] == -quantities[1] and quantities[0] > 0:
                algo.combo_market_order([Leg.create(symbols[0],-1), Leg.create(symbols[1],1)],
                                         quantities[0], tag="F1 option exit")
            else:
                for s,q in zip(symbols,quantities):
                    if q:
                        algo.market_order(s,-q,tag="F1 option exit")
        qty = int(algo.portfolio[algo.spy].quantity)
        if qty:
            self.stats["stock_delivery_cleanups"] += 1
            algo.market_order(algo.spy, -qty, tag="F1 hedge delivery cleanup")
        if self.plan is None or self.as_of != today:
            return
        expiry, month, legs = self.plan
        self.plan = None
        dq = self.quotes(legs)
        if any(s not in dq for s in legs):
            self.stats["entry_quote_gaps"] += 1
            return
        spot = float(algo.securities[algo.spy].price)
        nav = float(algo.portfolio.total_portfolio_value)
        if spot <= 0 or nav <= 0:
            return
        long_ask = dq[legs[0]][1]
        if len(legs) == 2 and long_ask <= dq[legs[1]][0]:
            self.stats["invalid_spread_quotes"] += 1
            return
        outstanding = (sum(x[1] for x in self.virtual) if self.delta_only else
                       sum(max(0, algo.portfolio[syms[0]].quantity) for _,syms in self.active))
        remaining = self.annual_budget * nav - self.premium_by_year[today.year]
        equity = 1. if self.schedule == "volatility" else algo.raw_scale
        size = target_count(self.kind, self.schedule, nav, spot, long_ask, self.beta,
                            equity, outstanding, remaining, self.stress, self.annual_budget)
        if size <= 0:
            return
        strike = float(legs[0].id.strike_price)
        tau = (expiry-today).days / 365
        long_mid = sum(dq[legs[0]]) / 2
        # Transparent Black approximation for the SPY American option delta
        # diagnostic; it is not used to fill or mark an option trade.
        iv_delta = implied_vol(long_mid, spot, strike, 1., tau)
        cut = stock_delta_cut(-iv_delta[1], size, nav, spot, self.beta) if iv_delta else None
        if cut is None and self.delta_only:
            self.stats["delta_model_gaps"] += 1
            return
        if cut is not None:
            self.stats["sum_initial_delta_cut"] += cut
            self.stats["delta_observed"] += 1
        for i, leg in enumerate(legs):
            k = float(leg.id.strike_price)
            diag = implied_vol(sum(dq[leg])/2, spot, k, 1., tau)
            if not diag:
                continue
            vol, abs_delta = diag
            unit_sign = 1 if i == 0 else -1
            d1 = log(spot/k)/(vol*sqrt(tau)) + .5*vol*sqrt(tau)
            pdf = exp(-d1*d1/2)/sqrt(2*pi)
            gamma = pdf/(spot*vol*sqrt(tau))
            theta_per_day = -(spot*pdf*vol/(2*sqrt(tau)))/365
            shares = unit_sign*size*CONTRACT_SIZE
            self.stats["entry_signed_dollar_delta_sum"] -= shares*spot*abs_delta
            self.stats["entry_dollar_gamma_1pct_sum"] += .5*shares*gamma*(.01*spot)**2
            self.stats["entry_theta_dollars_per_day_sum"] += shares*theta_per_day
        planned = size * (long_ask * CONTRACT_SIZE + FEE)
        if not self.delta_only and planned > float(algo.portfolio.cash):
            self.stats["insufficient_cash"] += 1
            return
        self.premium_by_year[today.year] += planned
        self.stats["planned_gross_debit"] += planned
        self.stats["opened"] += 1
        self.open_months.add(month)
        if self.schedule == "volatility":
            self.high_water = max(self.high_water, self.stress)
        if self.delta_only:
            self.virtual.append((expiry,size,cut))
            self.delta_cut = sum(row[2] for row in self.virtual)
            # A delta inferred at 15:35 is applied on the next trading close.
        elif len(legs) == 1:
            algo.market_order(legs[0], size, tag="F1 option entry")
        else:
            algo.combo_market_order([Leg.create(legs[0],1), Leg.create(legs[1],-1)],
                                     size, tag="F1 option entry")
        if not self.delta_only:
            self.active[(expiry,tuple(legs))] = True

    def daily_delta_dollars(self):
        """Mark active option delta against SPY using the latest available mid."""
        algo = self.a
        spot = float(algo.securities[algo.spy].price)
        today = algo.time.date()
        if spot <= 0:
            return None
        total = 0.0
        expected = observed = 0
        for expiry, symbols in self.active:
            tau = (expiry-today).days / 365.0
            if tau <= 0:
                continue
            for symbol in symbols:
                quantity = float(algo.portfolio[symbol].quantity)
                if not quantity:
                    continue
                expected += 1
                security = algo.securities[symbol]
                bid, ask = float(security.bid_price), float(security.ask_price)
                mid = (bid+ask)/2 if 0 < bid <= ask else float(security.price)
                if mid <= 0:
                    continue
                strike = float(symbol.id.strike_price)
                diagnostic = implied_vol(mid, spot, strike, 1.0, tau)
                if diagnostic is None:
                    continue
                abs_delta = diagnostic[1]
                signed_delta = -abs_delta if symbol.id.option_right == OptionRight.PUT else abs_delta
                total += quantity * CONTRACT_SIZE * spot * signed_delta
                observed += 1
        if observed < expected:
            self.stats["daily_delta_mark_gaps"] += expected-observed
            return None
        return total

    def on_fill(self, event, order):
        qty = float(event.fill_quantity)
        if not qty or order is None:
            return
        if event.symbol.security_type == SecurityType.OPTION:
            debit = qty * float(event.fill_price) * CONTRACT_SIZE
            self.stats["net_option_fill_debit"] += debit
            self.stats["contract_fees"] += float(event.order_fee.value.amount)
            if order.tag == "F1 option entry" and qty > 0:
                self.stats["actual_gross_long_premium"] += debit
            if order.tag == "F1 option exit":
                self.stats["net_exit_proceeds"] -= debit
        elif event.symbol == self.a.spy:
            self.stats["net_spy_fill_debit"] += qty * float(event.fill_price)
