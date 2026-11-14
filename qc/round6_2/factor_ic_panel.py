from AlgorithmImports import *
from datetime import date, datetime, timedelta
import json
import numpy as np
import pandas as pd

from factor_lib import FACTORS, compute_factors, fundamental_snapshot, rank_scores


WINDOWS = {
    "IS": ("2015-01-01", "2019-12-31", "etf"),
    "pre": ("2009-08-01", "2014-12-31", "etf"),
    "S": ("2000-01-01", "2009-12-31", "coarse"),
}
VARIANTS = {"ic": dict(source="Round 6b protocol, monthly cross-sectional diagnostic, 2000-2019")}
CUTOFF = date(2019, 12, 31)
START_CASH = 10_000_000
FUNDAMENTAL_START = date(1998, 1, 1)
ETF_START = date(2009, 8, 1)
SHARE_CLASSES = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA")]


def parse_run(run):
    parts = run.split("@")
    if len(parts) != 2 or parts[0] != "ic" or parts[1] not in WINDOWS:
        raise ValueError("run must be ic@IS, ic@pre, or ic@S")
    start, end, universe = WINDOWS[parts[1]]
    if date.fromisoformat(end) > CUTOFF or start > end:
        raise ValueError("Invalid research window or end after 2019-12-31")
    return start, end, universe


def dedupe(ranked, issuer_ids=None):
    aliases = {ticker: i for i, pair in enumerate(SHARE_CLASSES) for ticker in pair}
    seen_aliases, seen_issuers, kept = set(), set(), []
    for symbol in ranked:
        alias = aliases.get(symbol.value)
        issuer = (issuer_ids or {}).get(symbol)
        if (alias is not None and alias in seen_aliases) or (issuer and issuer in seen_issuers):
            continue
        kept.append(symbol)
        if alias is not None:
            seen_aliases.add(alias)
        if issuer:
            seen_issuers.add(issuer)
    return kept


def dollar_volume_order(close, volume):
    """Exact r6_mom.py history eligibility, DV mean, sorting and alias dedupe."""
    enough = close.count() >= 252
    dv = (close * volume).iloc[-63:].mean()[enough].dropna().sort_values(ascending=False)
    dv = dv[np.isfinite(dv) & (dv > 0)]
    return dedupe(list(dv.index)), dv


def buffered_names(ranked, old, k):
    rank = {s: i for i, s in enumerate(ranked)}
    keep = sorted([s for s in old if rank.get(s, 10**9) < 2 * k], key=rank.get)[:k]
    fill = [s for s in ranked if s not in keep][:k - len(keep)]
    return sorted(keep + fill, key=rank.get)


def spearman(first, second):
    pair = pd.concat([first, second], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
    if len(pair) < 3 or (pair.nunique() < 2).any():
        return np.nan
    return float(pair.rank(method="average").iloc[:, 0].corr(pair.rank(method="average").iloc[:, 1]))


def ic_summary(series):
    """HAC t for the mean, Bartlett weights and three calendar-month lags.

    Missing months stay in place. The sandwich uses observed-pair cross products
    divided by n**2, so missing months never become adjacent observations.
    """
    values = np.asarray(series, dtype=float)
    observed = np.isfinite(values)
    n = int(observed.sum())
    if not n:
        return dict(n=0, mean=None, sd=None, t=None, hit=None)
    mean = float(values[observed].mean())
    residual = np.where(observed, values - mean, 0.0)
    meat = float(residual @ residual)
    for lag in range(1, min(3, len(values) - 1) + 1):
        meat += 2.0 * (1.0 - lag / 4.0) * float(residual[lag:] @ residual[:-lag])
    standard_error = np.sqrt(max(0.0, meat)) / n
    return dict(n=n, mean=mean, sd=float(values[observed].std(ddof=1)) if n > 1 else None,
                t=mean / standard_error if n > 1 and standard_error > 1e-15 else None,
                hit=float((values[observed] > 0).mean()))


def forward_returns(close, signal_day, evaluation_day, names, delistings=None, raw_close=None, *, audit_flags=None):
    """Same-request adjusted endpoints; delistings use a last-trade proxy.

    close must contain actual trades, with fill-forward bars removed. Event prices
    are ignored. raw_close is retained for compatibility. Per-name audit flags
    replace the contents of the caller's plain Python audit_flags dictionary.
    """
    if not signal_day < evaluation_day <= CUTOFF:
        raise ValueError("Forward-return dates violate the research window")
    result = pd.Series(np.nan, index=names, dtype=float)
    flags = {} if audit_flags is None else audit_flags
    flags.clear()
    prices = close.copy()
    prices.index = pd.Index(pd.DatetimeIndex(prices.index).date)
    prices = prices.groupby(level=0).last()
    for symbol in names:
        terminal = (delistings or {}).get(symbol)
        # A warning arrives on the last trading date; DELISTED arrives later.
        # Tuple input remains supported: (delisted_date, ignored_event_price).
        terminal_day = terminal.get("day") if isinstance(terminal, dict) else (terminal[0] if terminal else None)
        warning = bool(terminal.get("warning_only")) if isinstance(terminal, dict) else False
        affected = terminal_day is not None and signal_day < terminal_day <= evaluation_day
        series = prices[symbol] if symbol in prices else pd.Series(dtype=float)
        series = series[np.isfinite(series) & (series > 0)]
        before = series.loc[series.index <= signal_day]
        if affected:
            available = series.loc[series.index <= terminal_day] if warning else series.loc[series.index < terminal_day]
            post = available.loc[available.index > signal_day]
            flags[symbol] = dict(event_day=terminal_day.isoformat(), warning_only=warning,
                                 no_post_signal_trade=post.empty,
                                 last_trade=available.index[-1].isoformat() if len(available) else None,
                                 stale_signal=bool(len(before) and before.index[-1] < signal_day),
                                 missing_signal=before.empty, method="last_trade_proxy")
            if len(before) and len(available):
                result[symbol] = available.iloc[-1] / before.iloc[-1] - 1.0
        elif signal_day in series.index and evaluation_day in series.index:
            result[symbol] = series.loc[evaluation_day] / series.loc[signal_day] - 1.0
    return result


def metrics(r, rf):
    r, rf = np.asarray(r, dtype=float), np.asarray(rf, dtype=float)
    if not len(r) or len(r) != len(rf) or not np.isfinite(r).all() or not np.isfinite(rf).all():
        raise ValueError("Metrics require aligned, finite daily returns")
    wealth = np.cumprod(1 + r)
    drawdown = 1 - wealth / np.maximum.accumulate(np.maximum(wealth, 1.0))
    longest = current = 0
    for x in drawdown:
        current = current + 1 if x > 1e-12 else 0
        longest = max(longest, current)
    excess = r - rf
    sd = float(r.std(ddof=1)) if len(r) > 1 else 0.0
    esd = float(excess.std(ddof=1)) if len(r) > 1 else 0.0
    return dict(cagr=float(wealth[-1] ** (252 / len(r)) - 1),
                vol=sd * np.sqrt(252),
                sharpe=float(excess.mean() / esd * np.sqrt(252)) if esd > 0 else 0.0,
                max_dd=float(drawdown.max()), longest_underwater_months=longest / 21,
                daily_vol=sd, var95_daily=float(-np.percentile(r, 5)), worst_day=float(r.min()))


def rounded(value, digits=6):
    if isinstance(value, dict):
        return {k: rounded(v, digits) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v, digits) for v in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), digits) if np.isfinite(value) else None
    if isinstance(value, np.integer):
        return int(value)
    return value


class Round6bIC(QCAlgorithm):
    def initialize(self):
        self.run_name = self.get_parameter("run", "ic@IS")
        self.verbose = str(self.get_parameter("verbose", "0")).lower() in ("1", "true", "yes")
        start, end, self.uni = parse_run(self.run_name)
        if date.fromisoformat(end) > CUTOFF:
            raise ValueError("End date must not exceed 2019-12-31")
        self.window = (start, end)
        self.eval_start, self.eval_end = date.fromisoformat(start), date.fromisoformat(end)
        warm_start = max(FUNDAMENTAL_START, (pd.Timestamp(start) - pd.DateOffset(months=48)).date())
        # An explicit collection phase lets monthly scheduled events run normally.
        self.set_start_date(warm_start.year, warm_start.month, warm_start.day)
        self.set_end_date(self.eval_end.year, self.eval_end.month, self.eval_end.day)
        self.set_cash(START_CASH)
        self.settings.daily_precise_end_time = True
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED
        self.universe_settings.asynchronous = False
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.qqq = self.add_equity("QQQ", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.aux = {self.spy, self.qqq, self.bil}
        self.etf_members, self.coarse_members = [], []
        self.member_snapshots = {"etf": {}, "coarse": {}}
        self.snapshots, self.delistings = {}, {}
        self.delisting_warnings, self.delisting_audit = {}, {}
        self.pending, self.last_month = None, None
        self.v41_names, self.v41_observations = [], []
        self.v41_month, self.reference_rebuilds = None, 0
        self.coverage, self.ic_records, self.return_coverage = {}, {}, {}
        self.ic_without_delistings, self.coverage_modes = {}, {}
        self.price_cache = None
        self.history_requests = self.history_symbol_bars = self.reference_cache_hits = 0
        self.corr_sum = pd.DataFrame(0.0, index=list(FACTORS), columns=list(FACTORS))
        self.corr_count = self.corr_sum.copy()
        self.sessions = set()
        self.snapshot_months = self.empty_pool_months = self.issuer_extra_drops = 0
        self.last_session = None
        self.stats_written = False
        if self.uni == "coarse" or warm_start < ETF_START:
            self.add_universe(self.select_coarse)
        if self.uni == "etf":
            self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_members))
        self.set_benchmark(self.spy)
        self.schedule.on(self.date_rules.month_end(self.spy),
                         self.time_rules.after_market_close(self.spy, 20), self.month_end)
        self.schedule.on(self.date_rules.every_day(self.spy),
                         self.time_rules.after_market_open(self.spy, 30), self.reference_daily)

    def select_members(self, constituents):
        self.etf_members = [c.symbol for c in constituents]
        self.save_members("etf", self.etf_members)
        retained = list(self.pending[1].index) if self.pending is not None else []
        return list(dict.fromkeys(self.etf_members + retained))

    def select_coarse(self, coarse):
        if self.uni == "etf" and self.time.date() >= ETF_START:
            self.coarse_members = []
            return []
        top = sorted([c for c in coarse if c.has_fundamental_data and c.price > 5],
                     key=lambda c: c.dollar_volume, reverse=True)[:500]
        self.coarse_members = [c.symbol for c in top]
        self.save_members("coarse", self.coarse_members)
        retained = list(self.pending[1].index) if self.pending is not None else []
        return list(dict.fromkeys(self.coarse_members + retained))

    def save_members(self, mode, members):
        # A delayed scheduled callback must not see a later selection callback.
        snapshots = self.member_snapshots[mode]
        snapshots[self.time] = list(members)
        for stamp in list(snapshots):
            if self.time - stamp > timedelta(days=20):
                del snapshots[stamp]

    def members_at(self, signal_time):
        mode = "coarse" if self.uni == "coarse" or signal_time.date() < ETF_START else "etf"
        snapshots = self.member_snapshots[mode]
        available = [stamp for stamp in snapshots if stamp <= signal_time]
        return snapshots[max(available)] if available else []

    def on_data(self, data):
        if data.bars.contains_key(self.spy):
            session = data.bars[self.spy].end_time.date()
            if session > CUTOFF:
                raise ValueError("Market data exceeds 2019-12-31")
            self.last_session = session
            if self.eval_start <= session <= self.eval_end:
                self.sessions.add(session)
        for symbol, event in data.delistings.items():
            event_day = event.end_time.date()
            if event_day > self.time.date() or event_day > CUTOFF:
                raise ValueError("Unavailable delisting event")
            if event.type == DelistingType.DELISTED:
                self.delistings[symbol] = (event_day, None)
            elif event.type == DelistingType.WARNING:
                self.delisting_warnings[symbol] = event_day

    def reference_daily(self):
        """Reproduce the reference's first-session selection, including its start.

        This maintains its buffered name book only. The account places no orders.
        Using first-session membership also handles pre's August 2009 inception.
        """
        today = self.time.date()
        if today > CUTOFF:
            raise ValueError("Reference signal exceeds 2019-12-31")
        if today < self.eval_start or today > self.eval_end:
            return
        month = today.strftime("%Y-%m")
        if self.v41_month == month:
            return
        self.v41_month = month
        members = self.members_at(self.time)
        members = [s for s in members if s not in self.aux]
        if not members:
            return
        close, volume = self.reference_history(members)
        if close.empty:
            return
        if any(stamp.date() >= today for stamp in close.index):
            raise ValueError("Reference history includes its execution session")
        order, _ = dollar_volume_order(close, volume)
        if order:
            self.v41_names = buffered_names(order[:50], self.v41_names, 15)
            self.reference_rebuilds += 1

    def reference_history(self, members):
        """Reuse month-end history, checking the current normalization with 2 bars.

        New members, stale endpoints or inconsistent anchors get a full refresh.
        Corporate actions overnight rebase all cached earlier prices uniformly;
        volume has its own scale. Neither anchor may include today's trading.
        """
        cache = self.price_cache
        if cache is None or cache[0] != self.last_session:
            return self.history_frames(members, 253, DataNormalizationMode.ADJUSTED, fill_forward=True)
        session, cached_close, cached_volume = cache
        anchor, anchor_volume = self.history_frames(list(dict.fromkeys(members + [self.spy])), 2,
                                                    DataNormalizationMode.ADJUSTED, fill_forward=True)
        if anchor.empty or self.spy not in anchor or anchor[self.spy].dropna().empty:
            return self.history_frames(members, 253, DataNormalizationMode.ADJUSTED, fill_forward=True)
        if any(stamp.date() >= self.time.date() for stamp in anchor.index):
            raise ValueError("Reference anchors include the execution session")
        if anchor[self.spy].dropna().index[-1].date() != session:
            return self.history_frames(members, 253, DataNormalizationMode.ADJUSTED, fill_forward=True)
        close, volume, refresh = {}, {}, []
        for symbol in members:
            if symbol not in cached_close or symbol not in anchor:
                refresh.append(symbol)
                continue
            common = cached_close.index.intersection(anchor.index)
            a, b = cached_close.loc[common, symbol], anchor.loc[common, symbol]
            av, bv = cached_volume.loc[common, symbol], anchor_volume.loc[common, symbol]
            good = (a > 0) & (b > 0) & (av > 0) & (bv > 0)
            if good.sum() != 2:
                refresh.append(symbol)
                continue
            price_scale, volume_scale = (b / a).iloc[-1], (bv / av).iloc[-1]
            if not (np.isfinite([price_scale, volume_scale]).all() and
                    np.allclose(a * price_scale, b, rtol=1e-8, atol=1e-8) and
                    np.allclose(av * volume_scale, bv, rtol=1e-8, atol=1.0)):
                refresh.append(symbol)
                continue
            close[symbol], volume[symbol] = cached_close[symbol] * price_scale, cached_volume[symbol] * volume_scale
        self.reference_cache_hits += len(close)
        prices, volumes = pd.DataFrame(close), pd.DataFrame(volume)
        if refresh:
            fresh, fresh_volume = self.history_frames(refresh, 253, DataNormalizationMode.ADJUSTED, fill_forward=True)
            prices, volumes = pd.concat([prices, fresh], axis=1), pd.concat([volumes, fresh_volume], axis=1)
        return prices.reindex(columns=members).sort_index(), volumes.reindex(columns=members).sort_index()

    def history_frames(self, symbols, bars, normalization, fill_forward=False):
        if self.time.date() > CUTOFF:
            raise ValueError("History request exceeds 2019-12-31")
        symbols = list(dict.fromkeys(symbols))
        self.history_requests += 1
        self.history_symbol_bars += len(symbols) * bars
        history = self.history(symbols, bars, Resolution.DAILY,
                               data_normalization_mode=normalization, fill_forward=fill_forward)
        if history.empty:
            return pd.DataFrame(), pd.DataFrame()
        close = history["close"].unstack(0).sort_index()
        stamps = pd.DatetimeIndex(close.index)
        if any(stamp.date() > CUTOFF or stamp.to_pydatetime().replace(tzinfo=None) > self.time for stamp in stamps):
            raise ValueError("History contains an unavailable bar")
        return close, history["volume"].unstack(0).reindex_like(close)

    def collect_fundamentals(self, symbols, signal_time):
        # EndTime controls availability of each daily fundamental file.
        end = signal_time
        start = end - timedelta(days=7)
        latest = {}
        for daily in self.history[Fundamental](list(symbols), start, end):
            for symbol, fundamental in daily.items():
                if fundamental.end_time > signal_time or fundamental.time.date() > CUTOFF:
                    continue
                if symbol in latest and fundamental.end_time <= latest[symbol].end_time:
                    continue
                latest[symbol] = fundamental
        # Parent history objects carry their own Time. Read nested properties only
        # for the latest record, and persist scalar copies before this call ends.
        snapshots = {symbol: fundamental_snapshot(record, signal_time) for symbol, record in latest.items()}
        snapshots = {symbol: record for symbol, record in snapshots.items() if record}
        cutoff = pd.Timestamp(signal_time) - pd.DateOffset(months=52)
        for symbol, snapshot in snapshots.items():
            stored = self.snapshots.setdefault(symbol, [])
            stored.append(snapshot)
        # Retain only the rolling history needed by the quarterly factors.
        for symbol in list(self.snapshots):
            self.snapshots[symbol] = [r for r in self.snapshots[symbol] if r["as_of"] >= cutoff]
            if not self.snapshots[symbol]:
                del self.snapshots[symbol]
        self.snapshot_months += 1
        return snapshots

    def evaluate_pending(self, close, raw, session):
        if self.pending is None:
            return
        previous, factors = self.pending
        if pd.Period(session, freq="M") != pd.Period(previous, freq="M") + 1:
            self.pending = None
            return
        events = dict(self.delistings)
        # Include a last-session warning even when confirmation arrives next month.
        for symbol, day in self.delisting_warnings.items():
            if symbol not in events or events[symbol][0] > session:
                events[symbol] = dict(day=day, warning_only=True)
        flags = {}
        outcomes = forward_returns(close, previous, session, list(factors.index), events, raw, audit_flags=flags)
        month = previous.strftime("%Y-%m")
        without = outcomes.loc[~outcomes.index.isin(list(flags))]
        self.ic_records[month] = {name: spearman(factors[name], outcomes) for name in FACTORS}
        self.ic_without_delistings[month] = {name: spearman(factors[name], without) for name in FACTORS}
        self.delisting_audit[month] = flags
        self.return_coverage[month] = dict(n=len(outcomes), observed=int(outcomes.notna().sum()))
        self.emit_panel(month, factors, outcomes)
        # Sparse event lines remain visible without verbose holdings diagnostics.
        for symbol, flag in flags.items():
            self.emit("R6B_COV", dict(run=self.run_name, kind="delisting_label", month=month,
                                      symbol=str(symbol), value=outcomes[symbol], **flag))
        self.pending = None

    def emit_panel(self, month, factors, outcomes):
        enc = lambda s, k: ",".join("x" if not np.isfinite(v) else str(int(round(k * v))) for v in s)
        ranks = factors[["dv", "gpa", "accr"]].rank(method="average")
        self.emit("R62P", dict(m=month, n=len(factors), ic=[self.ic_records[month][c] for c in ("dv", "gpa", "accr")],
                               d=enc(ranks["dv"], 2), g=enc(ranks["gpa"], 2), a=enc(ranks["accr"], 2),
                               r=enc(outcomes.reindex(factors.index), 100000)))

    def month_end(self):
        session = self.last_session
        if session is None or session != self.time.date() or session > self.eval_end:
            return
        month = session.strftime("%Y-%m")
        if month == self.last_month:
            return
        self.last_month = month
        members = self.members_at(self.time)
        members = [s for s in members if s not in self.aux]
        # Snapshot collection occurs throughout the explicit 48-month warm-up.
        current = self.collect_fundamentals(members, self.time) if members else {}
        if session < self.eval_start:
            return
        old_pool = list(self.pending[1].index) if self.pending is not None else []
        names = list(dict.fromkeys(members + old_pool + [self.spy]))
        close, volume = self.history_frames(names, 253, DataNormalizationMode.ADJUSTED, fill_forward=True)
        if close.empty:
            self.empty_pool_months += int(session >= self.eval_start)
            return
        # Use one common trading-session grid. Missing observations remain missing.
        grid = close[self.spy].dropna().index if self.spy in close else close.index
        close, volume = close.reindex(grid), volume.reindex(grid)
        self.price_cache = (session, close, volume)
        eligible_close = close.reindex(columns=members)
        base_order, dv = dollar_volume_order(eligible_close, volume.reindex_like(eligible_close))
        issuers = {s: current.get(s, {}).get("issuer_id") for s in dv.index}
        pool = dedupe(list(dv.index), issuers)[:50]
        # The separate reference pool reproduces r6_mom.py's four alias groups.
        reference_pool = base_order[:50]
        self.issuer_extra_drops += len(set(reference_pool) - set(pool))
        factor_names = list(dict.fromkeys(pool + reference_pool))
        raw, _ = self.history_frames(factor_names, 1, DataNormalizationMode.RAW) if factor_names else (pd.DataFrame(), pd.DataFrame())
        # LEAN TradeBar.Clone(fillForward=True) sets Volume=0. Remove those bars
        # from evaluation, reusing the adjusted request and its common basis.
        target_close = close.reindex(columns=old_pool).where(volume.reindex(columns=old_pool) > 0)
        self.evaluate_pending(target_close, raw, session)
        if not pool:
            self.empty_pool_months += int(session >= self.eval_start)
            return
        fundamentals = {}
        for symbol in factor_names:
            snapshot = dict(current.get(symbol, dict(as_of=self.time, available_at=self.time)))
            if snapshot and symbol in raw:
                same_day = raw.loc[[stamp.date() == session for stamp in raw.index], symbol]
                snapshot["raw_price"] = float(same_day.iloc[-1]) if len(same_day) else np.nan
            fundamentals[symbol] = dict(current=snapshot, history=self.snapshots.get(symbol, []))
        factors = compute_factors(factor_names, close, volume, fundamentals,
                                  close[self.spy] if self.spy in close else pd.Series(dtype=float), self.time)
        held = [s for s in self.v41_names if s not in self.delistings or self.delistings[s][0] > session]
        next_names = buffered_names(reference_pool, self.v41_names, 15)
        self.log_holdings(month, factors.reindex(reference_pool), held, next_names)
        selected = factors.reindex(pool).copy(deep=True)
        self.coverage[month] = selected.notna().mean().to_dict()
        correlation = selected.corr(method="spearman", min_periods=3)
        self.corr_sum += correlation.fillna(0.0)
        self.corr_count += correlation.notna().astype(float)
        self.pending = (session, selected)
        modes = {"op_operating_income": 0, "shy_dividend_only": 0, "missing_issuer": 0}
        for symbol in pool:
            snapshot = current.get(symbol, {})
            modes["op_operating_income"] += int(bool(snapshot.get("op_fallback")) and pd.notna(selected.at[symbol, "op"]))
            modes["shy_dividend_only"] += int(bool(snapshot.get("shy_dividend_only")) and pd.notna(selected.at[symbol, "shy"]))
            modes["missing_issuer"] += int(not snapshot.get("issuer_id"))
        self.coverage_modes[month] = modes
        if self.verbose:
            self.emit("R6B_COV", dict(run=self.run_name, month=month, pool=len(pool), factors=self.coverage[month], **modes))

    def log_holdings(self, month, factors, held, next_names):
        scores = rank_scores(factors, factors.index)
        present = [s for s in held if s in scores.index]
        observed_ranks = factors.rank(method="average", pct=True)
        record = scores.reindex(present).mean().to_dict()
        self.v41_observations.append(record)
        if not getattr(self, "verbose", False):
            return
        self.emit("R6B_ICH", dict(run=self.run_name, kind="v41_holdings", month=month,
                                 names=[s.value for s in held], in_pool=len(present),
                                 mean_rank=record,
                                 observed_mean_rank=observed_ranks.reindex(present).mean().to_dict(),
                                 coverage=factors.reindex(held).notna().mean().to_dict()))
        self.emit("R6B_ICH", dict(run=self.run_name, kind="v41_next_signal", month=month,
                                 names=[s.value for s in next_names],
                                 mean_rank=scores.reindex(next_names).mean().to_dict()))

    def emit(self, tag, payload, digits=6):
        line = tag + " " + json.dumps(rounded(payload, digits), separators=(",", ":"), allow_nan=False)
        if len(line) >= 3000:
            raise ValueError("Diagnostic log line exceeds 3000 characters")
        self.log(line)

    def benchmark_returns(self, dates):
        start = datetime.combine(self.eval_start, datetime.min.time()) - timedelta(days=10)
        end = min(self.time, datetime.combine(self.eval_end, datetime.max.time()))
        history = self.history([self.spy, self.qqq, self.bil], start, end, Resolution.DAILY,
                               data_normalization_mode=DataNormalizationMode.ADJUSTED, fill_forward=False)
        if history.empty:
            raise RuntimeError("Missing benchmark history")
        close = history["close"].unstack(0).sort_index()
        close.index = pd.Index(pd.DatetimeIndex(close.index).date)
        close = close.groupby(level=0).last()
        if any(d > CUTOFF for d in close.index):
            raise ValueError("Benchmark history exceeds 2019-12-31")
        result = {}
        for symbol in (self.spy, self.qqq, self.bil):
            prices = close[symbol].where(lambda x: x > 0).dropna() if symbol in close else pd.Series(dtype=float)
            returns = prices.pct_change(fill_method=None).reindex(dates)
            if symbol == self.bil:
                # Before inception, idle cash earns zero, matching the reference.
                if len(prices) and any(d > prices.index[0] and d not in prices.index for d in dates):
                    raise RuntimeError("Missing BIL observations after inception")
                if not len(prices) and dates[-1] >= date(2007, 5, 30):
                    raise RuntimeError("Missing BIL history")
                returns = returns.fillna(0.0)
            if returns.isna().any():
                raise RuntimeError("Missing benchmark observations for " + symbol.value)
            result[symbol] = returns.to_numpy(dtype=float)
        return result

    def on_end_of_algorithm(self):
        if self.stats_written:
            return
        # Include the final December close without advancing into a forbidden year.
        if self.last_session == self.eval_end:
            self.month_end()
        dates = sorted(self.sessions)
        if not dates:
            raise RuntimeError("No evaluation sessions")
        bench = self.benchmark_returns(dates)
        returns = np.zeros(len(dates))
        stats = dict(run=self.run_name, start=self.window[0], end=self.window[1], uni=self.uni,
                     **metrics(returns, bench[self.bil]), avg_exposure=dict(gross=0.0, net=0.0),
                     trade_days_per_year=0.0, annual_traded_x_nav=0.0, fees=0.0,
                     days=len(dates), signal_months=len(self.coverage), evaluated_months=len(self.ic_records),
                     snapshot_months=self.snapshot_months, empty_pool_months=self.empty_pool_months,
                     issuer_reference_differences=self.issuer_extra_drops,
                     reference_rebuilds=self.reference_rebuilds, diagnostic_cash=True)
        for symbol, label in ((self.spy, "spy"), (self.qqq, "qqq")):
            comparison = metrics(bench[symbol], bench[self.bil])
            stats[label] = {key: comparison[key] for key in ("cagr", "sharpe", "max_dd")}
        self.emit("R6_STATS", stats)
        self.emit("R6_MONTHLY", {d.strftime("%Y-%m"): 0.0 for d in dates})
        calendar = pd.period_range(self.eval_start, self.eval_end, freq="M")
        # The last signal has no complete forward month inside the research window.
        evaluable = [str(month) for month in calendar[:-1]]
        table = pd.DataFrame.from_dict(self.ic_records, orient="index").reindex(index=evaluable, columns=list(FACTORS))
        excluded = pd.DataFrame.from_dict(self.ic_without_delistings, orient="index").reindex(index=evaluable, columns=list(FACTORS))
        midpoint = calendar[len(calendar) // 2]
        summary = {}
        for name in FACTORS:
            result = ic_summary(table[name].to_numpy())
            coverage = [row[name] for row in self.coverage.values()]
            result["coverage"] = float(np.mean(coverage)) if coverage else None
            summary[name] = result
            self.emit("R6B_IC", dict(run=self.run_name, factor=name, **result,
                                     without_delistings=ic_summary(excluded[name].to_numpy())))
            first = table.loc[[pd.Period(month, freq="M") < midpoint for month in table.index], name].dropna()
            second = table.loc[[pd.Period(month, freq="M") >= midpoint for month in table.index], name].dropna()
            self.emit("R6B_ICH", dict(run=self.run_name, factor=name, split_month=str(midpoint),
                                     first_n=len(first), first_mean=float(first.mean()),
                                     second_n=len(second), second_mean=float(second.mean())))
        correlation = self.corr_sum / self.corr_count.replace(0, np.nan)
        for name in FACTORS:
            self.emit("R6B_CORR", dict(run=self.run_name, row=name, columns=list(FACTORS),
                                      values=correlation.loc[name].tolist(), months=self.corr_count.loc[name].astype(int).tolist()), 2)
        # Annual coverage retains the time profile with far fewer log lines.
        for year in sorted({month[:4] for month in self.coverage}):
            months = [m for m in self.coverage if m.startswith(year)]
            self.emit("R6B_COV", dict(run=self.run_name, kind="annual", year=year, months=len(months),
                                     factors=pd.DataFrame([self.coverage[m] for m in months]).mean().to_dict(),
                                     modes=pd.DataFrame([self.coverage_modes[m] for m in months]).sum().to_dict()))
        affected = [(symbol, flag) for flags in self.delisting_audit.values() for symbol, flag in flags.items()]
        self.emit("R6B_COV", dict(run=self.run_name, kind="delisting_summary",
                                 names=len({symbol for symbol, flag in affected}),
                                 name_months=len(affected), months=sum(bool(v) for v in self.delisting_audit.values()),
                                 no_post_signal_trade=sum(f["no_post_signal_trade"] for s, f in affected),
                                 missing_signal=sum(f["missing_signal"] for s, f in affected),
                                 stale_signal=sum(f["stale_signal"] for s, f in affected),
                                 warning_only=sum(f["warning_only"] for s, f in affected),
                                 label="last_trade_proxy", sensitivity="R6B_IC.without_delistings"))
        self.emit("R6B_COV", dict(run=self.run_name, kind="summary", signal_months=len(self.coverage),
                                 evaluated_months=len(self.ic_records),
                                 terminal_signal=self.pending[0].isoformat() if self.pending else None,
                                 target_observed=sum(row["observed"] for row in self.return_coverage.values()),
                                 target_expected=sum(row["n"] for row in self.return_coverage.values()),
                                 history_requests=self.history_requests,
                                 history_symbol_bars_requested=self.history_symbol_bars,
                                 reference_cache_name_hits=self.reference_cache_hits,
                                 average_v41_rank=pd.DataFrame(self.v41_observations).mean().to_dict()))
        for name, result in summary.items():
            mean = result["mean"]
            self.set_runtime_statistic(name + " IC", f"{mean:.4f}" if mean is not None else "NA")
        self.set_runtime_statistic("IC months", str(len(self.ic_records)))
        self.set_runtime_statistic("Snapshot months", str(self.snapshot_months))
        self.set_runtime_statistic("Cash USD", f"{float(self.portfolio.cash):.0f}")
        self.stats_written = True

