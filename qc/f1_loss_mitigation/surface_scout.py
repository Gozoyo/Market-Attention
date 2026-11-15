from AlgorithmImports import *
from datetime import timedelta
from option_surface import constant_maturity


class F1SurfaceScout(QCAlgorithm):
    """Read a narrow synchronized quote snapshot once per session; no trades."""
    def initialize(self):
        start = self.get_parameter("start", "2012-01-01")
        end = self.get_parameter("end", "2026-11-01")
        self.set_start_date(*map(int, start.split("-")))
        self.set_end_date(*map(int, end.split("-")))
        self.set_cash(10_000_000)
        self.set_time_zone("America/Chicago")
        self.spx = self.add_index("SPX", Resolution.MINUTE, fill_forward=False).symbol
        option = self.add_index_option(self.spx, "SPXW", Resolution.MINUTE, fill_forward=False)
        option.set_filter(lambda u: u.expiration(0, 0).strikes(0, 0))
        self.canonical = option.symbol
        chart = Chart("F1 Options")
        for name in ("O2", "O3", "Contracts", "Quotes"):
            chart.add_series(Series(name, SeriesType.LINE, 0))
        self.add_chart(chart)
        self.count = {"Sessions": 0, "IndexBars": 0, "Expiries": 0, "O2": 0, "O3": 0}
        self.last_spot = None
        self.schedule.on(self.date_rules.every_day(self.spx),
                         self.time_rules.before_market_close(self.spx, 20), self.snapshot)

    def on_data(self, data):
        if data.bars.contains_key(self.spx):
            bar = data.bars[self.spx]
            if not bar.is_fill_forward:
                self.last_spot = (bar.end_time, float(bar.close))

    def snapshot(self):
        d = self.time.date()
        self.count["Sessions"] += 1
        if self.last_spot is None:
            return
        quote_time, spot = self.last_spot
        if not self.time - timedelta(minutes=2) <= quote_time <= self.time:
            return
        if spot <= 0:
            return
        self.count["IndexBars"] += 1
        # Request expiring series and their strikes as published on this date.
        contracts = [c.symbol for c in self.option_chain(self.canonical)]
        periods = sorted({(s.id.date.date()-d).days for s in contracts
                          if 14 <= (s.id.date.date()-d).days <= 50})
        lo, hi = [v for v in periods if v <= 30], [v for v in periods if v >= 30]
        if not lo or not hi:
            return
        self.count["Expiries"] += 1
        selected = []
        for n in sorted({lo[-1], hi[0]}):
            groups = {}
            for s in contracts:
                if (s.id.date.date()-d).days != n:
                    continue
                k = float(s.id.strike_price)
                # Use a bounded, deterministic grid to limit history requests.
                if ((s.id.option_right == OptionRight.PUT and .82 <= k/spot <= 1.02)
                        or (s.id.option_right == OptionRight.CALL and .97 <= k/spot <= 1.04)):
                    bin_key = (s.id.option_right, round(220 * k / spot))
                    ideal = bin_key[1] * spot / 220
                    incumbent = groups.get(bin_key)
                    if incumbent is None or abs(k-ideal) < abs(float(incumbent.id.strike_price)-ideal):
                        groups[bin_key] = s
            # Shared same-strike call and put pairs close to spot for parity.
            by_key = {(s.id.option_right, float(s.id.strike_price)): s for s in contracts
                      if (s.id.date.date()-d).days == n and .98 <= float(s.id.strike_price)/spot <= 1.02}
            pairs = sorted(
                (k for right, k in by_key if right == OptionRight.CALL and (OptionRight.PUT, k) in by_key),
                key=lambda k: abs(k-spot))[:10]
            selected.extend(set(groups.values()) | {by_key[(right,k)] for k in pairs
                                                   for right in (OptionRight.CALL, OptionRight.PUT)})
        self.plot("F1 Options", "Contracts", len(selected))
        if not selected:
            return
        by_days, quotes = {}, 0
        for symbol in selected:
            self.add_index_option_contract(symbol, Resolution.MINUTE, fill_forward=False)
        slices = self.history[QuoteBar](selected, quote_time - timedelta(minutes=2),
                                        quote_time, Resolution.MINUTE, fill_forward=False)
        for bars in slices:
            for item in bars:
                symbol, bar = item.key, item.value
                if bar.end_time != quote_time or bar.bid is None or bar.ask is None or bar.is_fill_forward:
                    continue
                tenor = (symbol.id.date.date()-d).days
                strike = float(symbol.id.strike_price)
                key = "P" if symbol.id.option_right == OptionRight.PUT else "C"
                row = by_days.setdefault(tenor, {}).setdefault(strike, {})
                row[key] = (float(bar.bid.close), float(bar.ask.close))
                quotes += 1
        for symbol in selected:
            self.remove_security(symbol)
        self.plot("F1 Options", "Quotes", quotes)
        for name, value in constant_maturity(spot, by_days).items():
            self.plot("F1 Options", name, value)
            self.count[name] += 1

    def on_end_of_algorithm(self):
        for label, count in self.count.items():
            self.set_runtime_statistic(label, str(count))
