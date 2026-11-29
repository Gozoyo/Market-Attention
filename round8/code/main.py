# region imports
from AlgorithmImports import *
from datetime import date, datetime, timedelta
import json
import numpy as np
import pandas as pd
# endregion

"""
F2: liquid quality stocks, a volatility cap and a credit-spread switch          (Math 585 final project)
=========================================================================================================

The strategy is long-only US large caps plus T-bills and has three layers.

  Layer 1  WHAT to hold (once a month)
           Take the 50 most traded S&P 500 stocks (63-day average dollar volume). Rank them on three
           things and average the percentile ranks: dollar volume (weight 0.50), gross profitability =
           gross profit / total assets (0.25) and low accruals = -(net income - operating cash flow) /
           average total assets (0.25). Hold the best 15. A stock already held is kept while it stays in
           the top 30, so the book does not churn on small rank changes. Weights are proportional to
           dollar volume, with no stock above 20%.

  Layer 2  HOW MUCH to hold (checked every day)
           Estimate the book's annualised volatility from its last 21 daily returns. Stock exposure is
           min(1, 15% / volatility). To avoid trading on noise the exposure is only changed when the
           wanted figure is more than 0.10 away from the one in force (or on a monthly rebalance).

  Layer 3  WHEN to step back (once a month)                                    <- this layer makes F1 into F2
           The credit spread is Moody's Baa corporate yield minus the 10-year Treasury yield (FRED series
           BAA10Y). On the last trading day of a month, if the latest spread is above its own average
           over the past 365 days, credit markets are under more stress than usual and the stock
           exposure is halved for the following month. Otherwise it is left alone.
           Parameter switch=off removes this layer; that is version F1.

Entry, exit and re-entry
  Entry     first trading day of a month: a stock enters when it is among the 15 selected.
  Exit      first trading day of a month: a holding leaves when it drops out of the top 30, or out of the
            50-stock pool. Between month starts names never change; only the overall exposure does.
  Scaling   any day: exposure moves down (up) when the volatility cap asks for a change larger than 0.10;
            first trading day of a month: exposure is halved (restored) when the switch turns on (off).
  Cash      whatever is not in stocks sits in BIL (1-3 month T-bill ETF), less a 1% cash buffer.

Timing and costs
  Every decision is taken at 10:00 from data up to the previous close. Orders are market-on-close, so they
  fill at the same day's closing price. Every order, BIL included, pays 10 basis points of traded value.

Parameters of the QuantConnect project (all optional)
  start, end   backtest dates, YYYY-MM-DD                             default 2015-01-01 to 2019-12-31
  switch       on  = F2 (default);  off = F1
  universe     sp500  = S&P 500 members from the SPY holdings list (default; available from mid-2009)
               top500 = the 500 most traded US stocks above $5 with fundamental data, a stand-in for the
                        index before 2009
"""

# ------------------------------------------------------------------------------------------- parameters
DEFAULT_START, DEFAULT_END = "2015-01-01", "2019-12-31"
START_CASH = 10_000_000

# Layer 1: stock selection and weights
POOL_SIZE = 50                    # candidate pool: the most traded index members
DOLLAR_VOLUME_DAYS = 63           # sessions in the average dollar volume
PRICE_BARS = 253                  # daily bars requested per stock ...
MIN_PRICE_BARS = 252              # ... of which at least this many must have a close
SCORE_WEIGHTS = {"dv": 0.50, "gpa": 0.25, "accr": 0.25}
HOLDINGS = 15                     # names held
KEEP_RANK = 30                    # a holding is kept while its rank is better than this
MAX_WEIGHT = 0.20                 # cap on one stock, as a share of the stock book
FUNDAMENTAL_MONTHS = 48           # months of monthly fundamental snapshots kept per stock
SAME_COMPANY = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA")]   # hold one share class

# Layer 2: volatility cap
VOL_TARGET = 0.15                 # annualised
VOL_DAYS = 21                     # daily returns in the estimate
REBALANCE_BAND = 0.10             # smallest exposure change that triggers a trade between month starts

# Layer 3: credit-spread switch
SPREAD_SERIES = "BAA10Y"          # FRED: Moody's Baa yield minus 10-year Treasury yield, daily
SPREAD_LOOKBACK_DAYS = 365        # calendar days in the trailing average
SPREAD_MIN_OBS = 200              # observations needed in that window before the switch may turn on
SWITCH_EXPOSURE = 0.5             # exposure multiplier while the switch is on

# Trading
INVESTED = 0.99                   # stocks + BIL; the last 1% stays in cash
FEE_RATE = 0.001                  # 10 basis points of traded value
MIN_TRADE = 1e-4                  # skip trades smaller than this share of the portfolio


# ============================================================================ Layer 1 helpers: selection
def one_per_company(ranked):
    """Drop the second share class of a company; `ranked` is ordered, so the more traded class stays."""
    group = {ticker: i for i, pair in enumerate(SAME_COMPANY) for ticker in pair}
    seen, out = set(), []
    for symbol in ranked:
        key = group.get(symbol.value, symbol)
        if key not in seen:
            seen.add(key)
            out.append(symbol)
    return out


def keep_with_buffer(order, held, count, keep_rank):
    """The `count` names to hold: current holdings ranked better than `keep_rank` stay, best newcomers fill up."""
    rank = {s: i for i, s in enumerate(order)}
    keep = sorted([s for s in held if rank.get(s, 10**9) < keep_rank], key=rank.get)[:count]
    fill = [s for s in order if s not in keep][:count - len(keep)]
    return sorted(keep + fill, key=rank.get)


def capped_weights(raw, cap):
    """Weights proportional to `raw`, none above `cap`; the excess is spread over the others pro rata."""
    w = np.asarray(raw, dtype=float).copy()
    if not len(w) or not np.isfinite(w).all() or (w < 0).any() or w.sum() <= 0:
        return np.zeros(len(w))
    w /= w.sum()
    for _ in range(50):
        over = w > cap + 1e-12
        if not over.any():
            break
        excess = (w[over] - cap).sum()
        w[over] = cap
        free = ~over & (w < cap)
        if not free.any():
            break
        w[free] += excess * w[free] / w[free].sum()
    return w


def rows_before(frame, day, bars=PRICE_BARS):
    """Catch-up build only: the last `bars` daily rows strictly before `day`, i.e. the month-end signal."""
    if day is None:
        return frame
    return frame.loc[pd.DatetimeIndex(frame.index).date < day].iloc[-bars:]


def catch_up_due(new_month, has_book, was_due):
    """True while the backtest still has no book after a month's first session has passed. This happens when a
    backtest starts on a day the index member list is not yet available; the build is then retried on each
    following session, always from the same month-end signal. Once a book exists it is never used again."""
    return (not has_book) and (new_month or was_due)


# ============================================================= Layer 1 helpers: point-in-time fundamentals
STATEMENTS = {                    # statement -> (path on the Fundamental object, name of its filing-date field)
    "balance": ("financial_statements.balance_sheet", "bs_file_date"),
    "income": ("financial_statements.income_statement", "is_file_date"),
    "cashflow": ("financial_statements.cash_flow_statement", "cf_file_date"),
    "earnings": ("earning_reports", "file_date"),
}
QUARTER, YEAR = "three_months", "twelve_months"
REPORT_DATES = ("balance_filed", "balance_period", "earnings_filed", "earnings_period", "quarter_filed", "quarter_period")


def _get(obj, path):
    try:
        for name in path.split("."):
            obj = getattr(obj, name)
        return obj
    except (AttributeError, KeyError, TypeError, ValueError):
        return None


def _number(value):
    try:
        value = float(value)
        return value if np.isfinite(value) else np.nan
    except (TypeError, ValueError, OverflowError):
        return np.nan


def _stamp(value):
    try:
        stamp = pd.Timestamp(value)
        if pd.isna(stamp) or stamp.year < 1900:
            return None
        return stamp.tz_localize(None) if stamp.tzinfo else stamp
    except (TypeError, ValueError, OverflowError):
        return None


def _period(field, period):
    """Value of a multi-period field for exactly the requested period (3 or 12 months), or None."""
    has_value = _get(field, "has_period_value")
    if callable(has_value):
        try:
            if not has_value({QUARTER: "3M", YEAR: "12M"}[period]):
                return None
        except (ValueError, TypeError, AttributeError):
            return None
    return _get(field, period)


def _ratio(numerator, denominator):
    numerator, denominator = _number(numerator), _number(denominator)
    return numerator / denominator if np.isfinite(numerator) and denominator > 0 else np.nan


def _report_dates(fundamental, statement, period):
    """(period end, filing date) of one statement; both are needed before any of its numbers is used."""
    path, filed_name = STATEMENTS[statement]
    ending = _stamp(_period(_get(fundamental, path + ".period_ending_date"), period))
    filed = _stamp(_period(_get(fundamental, path + "." + filed_name), period))
    if statement != "earnings":
        ending = ending or _stamp(_period(_get(fundamental, "financial_statements.period_ending_date"), period))
        filed = filed or _stamp(_period(_get(fundamental, "financial_statements.file_date"), period))
    return ending, filed


def snapshot(fundamental, as_of):
    """Freeze the few numbers the factors need, as known at `as_of`.

    A number is used only if its statement has a period end and a filing date with
    period end <= filing date <= date the data record became available <= as_of. Anything else stays NaN,
    so no figure enters before it was published."""
    available = _stamp(_get(fundamental, "end_time"))
    if available is None or available > as_of:
        return {}
    record = dict(as_of=as_of, available_at=available)
    if not _get(fundamental, "has_fundamental_data"):
        return record
    dates = {(s, p): _report_dates(fundamental, s, p) for s in STATEMENTS for p in (QUARTER, YEAR)}

    def read(field, statement, period):
        ending, filed = dates[statement, period]
        if ending is None or filed is None or not (ending <= filed <= available <= as_of):
            return np.nan
        return _number(_period(_get(fundamental, STATEMENTS[statement][0] + "." + field), period))

    # Balance sheet: the latest quarter, or the latest annual report when the quarterly figure is missing.
    period = QUARTER
    assets = read("total_assets", "balance", period)
    if not np.isfinite(assets) or assets <= 0:
        period = YEAR
        assets = read("total_assets", "balance", period)
    record["assets"] = assets
    record["balance_period"], record["balance_filed"] = dates["balance", period]
    # Flows: the latest annual report.
    record["gross_profit"] = read("gross_profit", "income", YEAR)
    record["net_income"] = read("net_income", "income", YEAR)
    record["operating_cash_flow"] = read("operating_cash_flow", "cashflow", YEAR)
    # Dates of the latest quarterly reports. They carry no number here; usable_snapshots() checks them.
    record["earnings_period"], record["earnings_filed"] = dates["earnings", QUARTER]
    income_end, income_filed = dates["income", QUARTER]
    balance_filed = dates["balance", QUARTER][1]
    record["quarter_period"] = income_end
    record["quarter_filed"] = max(income_filed, balance_filed) if income_filed and balance_filed else None
    return record


def usable_snapshots(snapshots, signal):
    """Snapshots known by `signal`. One whose report dates run ahead of its own availability is discarded whole."""
    out = []
    for record in snapshots:
        as_of, available = record.get("as_of"), record.get("available_at")
        if as_of is None or available is None or max(as_of, available) > signal:
            continue
        dated = [record.get(key) for key in REPORT_DATES]
        if not any(d is not None and d > min(as_of, available) for d in dated):
            out.append(record)
    return out


def quality_factors(snapshots, signal):
    """(gross profitability, low accruals) of one stock at `signal`, higher = better; NaN when not computable.

    gross profitability = gross profit / total assets                                       (Novy-Marx 2013)
    low accruals        = -(net income - operating cash flow) / average of total assets now and a year ago
                                                                                             (Sloan 1996)"""
    records = usable_snapshots(snapshots, signal)
    if not records:
        return np.nan, np.nan
    current = records[-1]
    assets = _number(current.get("assets"))
    gpa = _ratio(current.get("gross_profit"), assets)
    # Total assets by balance-sheet date, collected from all snapshots; a later snapshot may restate a date.
    by_date = {}
    for record in records:
        period, filed = record.get("balance_period"), record.get("balance_filed")
        if period is not None and filed is not None and period <= filed <= signal:
            by_date[period] = _number(record.get("assets"))
    history = pd.Series(by_date, dtype=float).sort_index()
    assets_year_ago = np.nan
    current_period = current.get("balance_period")
    if current_period is not None and not history.empty:
        distance = abs((history.index - (current_period - pd.DateOffset(years=1))).days)
        candidates = history.loc[(distance <= 35) & (history.index < current_period)]
        if len(candidates) == 1:                      # exactly one balance sheet about a year earlier
            assets_year_ago = candidates.iloc[0]
    accr = np.nan
    if assets > 0 and assets_year_ago > 0:
        accruals = _number(current.get("net_income")) - _number(current.get("operating_cash_flow"))
        accr = -_ratio(accruals, (assets + assets_year_ago) / 2)
    return gpa, accr


# ============================================================================== Layer 3 helper: the switch
def spread_above_average(observations, decision_day):
    """True when the latest credit spread published before `decision_day` is above its own trailing average.

    observations: [(date the value belongs to, value)]. Only days before the decision day are used. The switch
    stays off until SPREAD_MIN_OBS observations fall inside the trailing window."""
    rows = sorted((d, float(v)) for d, v in observations if v is not None and v == v and d < decision_day)
    if not rows:
        return False
    latest_day, latest = rows[-1]
    window = [v for d, v in rows if d > latest_day - timedelta(days=SPREAD_LOOKBACK_DAYS)]
    if len(window) < SPREAD_MIN_OBS:
        return False
    return bool(latest > sum(window) / len(window) + 1e-9)


# ======================================================================================= fees and reports
class TenBasisPoints(FeeModel):
    """Every fill pays FEE_RATE of its traded value."""

    def get_order_fee(self, parameters):
        value = abs(parameters.order.quantity) * parameters.security.price
        return OrderFee(CashAmount(FEE_RATE * value, "USD"))


class FeeInitializer(BrokerageModelSecurityInitializer):
    def __init__(self, brokerage_model, seeder):
        super().__init__(brokerage_model, seeder)

    def initialize(self, security):
        super().initialize(security)
        security.set_fee_model(TenBasisPoints())


def performance(r, rf):
    """Summary of daily returns `r` against the daily T-bill returns `rf` (trading days only)."""
    r, rf = np.asarray(r, dtype=float), np.asarray(rf, dtype=float)
    wealth = np.cumprod(1 + r)
    drawdown = 1 - wealth / np.maximum.accumulate(np.maximum(wealth, 1.0))
    longest = current = 0
    for x in drawdown:
        current = current + 1 if x > 1e-12 else 0
        longest = max(longest, current)
    excess = r - rf
    sd = float(r.std(ddof=1)) if len(r) > 1 else 0.0
    esd = float(excess.std(ddof=1)) if len(r) > 1 else 0.0
    return dict(total_return=float(wealth[-1] - 1),
                cagr=float(wealth[-1] ** (252 / len(r)) - 1),
                vol=sd * np.sqrt(252),
                sharpe=float(excess.mean() / esd * np.sqrt(252)) if esd > 0 else 0.0,
                max_dd=float(drawdown.max()),
                longest_underwater_months=longest / 21,
                daily_vol=sd)


# =========================================================================================== the algorithm
class F2Final(QCAlgorithm):

    def initialize(self):
        start = self.get_parameter("start", DEFAULT_START)
        end = self.get_parameter("end", DEFAULT_END)
        switch = self.get_parameter("switch", "on").lower()
        universe = self.get_parameter("universe", "sp500").lower()
        if switch not in ("on", "off") or universe not in ("sp500", "top500"):
            raise ValueError("switch must be on or off; universe must be sp500 or top500")
        self.use_switch = switch == "on"
        self.spread = self.add_data(Fred, SPREAD_SERIES, Resolution.DAILY).symbol if self.use_switch else None
        self.window = (start, end)
        self.set_start_date(*map(int, start.split("-")))
        self.set_end_date(*map(int, end.split("-")))
        self.set_cash(START_CASH)
        self.settings.daily_precise_end_time = True          # daily bars are stamped at the 16:00 close
        self.set_security_initializer(FeeInitializer(
            self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices)))
        self.universe_settings.resolution = Resolution.DAILY
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        if universe == "top500":
            self.add_universe(self.select_top500)
        else:
            self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_sp500))
        self.set_benchmark(self.spy)
        self.schedule.on(self.date_rules.every_day(self.spy),
                         self.time_rules.after_market_open(self.spy, 30), self.trade_at_10am)

        # State
        self.members = []              # today's index members
        self.book = {}                 # stock -> weight inside the stock book (sums to 1), set monthly
        self.names = []                # the stocks of the book in rank order (the buffer rule needs last month's)
        self.scale = 1.0               # Layer 2: share of the portfolio the volatility cap allows in stocks
        self.switch_on = False         # Layer 3
        self.switch_changed = False
        self.rebalance_due = False
        self.last_session = None
        self.month_first, self.sessions_into_month, self.catch_up = None, 0, False
        self.snapshots = {}            # stock -> {timestamp: fundamental snapshot}
        # Records for the end-of-run report
        self.nav, self.exposure = {}, {}
        self.first_book, self.builds, self.switch_months, self.rejected = None, 0, 0, 0

    # ---------------------------------------------------------------------------------------- universe
    def select_sp500(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members

    def select_top500(self, coarse):
        liquid = sorted([c for c in coarse if c.has_fundamental_data and c.price > 5],
                        key=lambda c: c.dollar_volume, reverse=True)[:500]
        self.members = [c.symbol for c in liquid]
        return self.members

    # ------------------------------------------------------------------------------------ daily driver
    def trade_at_10am(self):
        today = self.time.date()
        if self.last_session is not None:
            self.record_close(self.last_session)                   # yesterday's close, after its orders have filled
        new_month = self.last_session is None or (today.year, today.month) != (
            self.last_session.year, self.last_session.month)
        self.last_session = today

        if new_month:                                        # monthly: switch first, then the new book
            self.month_first, self.sessions_into_month = today, 0
            if self.use_switch:
                self.update_switch()
            if self.members and self.build_book():
                self.rebalance_due = True
            if self.switch_changed and self.book:
                self.rebalance_due, self.switch_changed = True, False
        else:
            self.sessions_into_month += 1
            if self.catch_up and self.members and self.build_book(signal_before=self.month_first):
                self.rebalance_due, self.switch_changed = True, False
        self.catch_up = catch_up_due(new_month, bool(self.book), self.catch_up)
        if not self.book:
            return

        wanted = self.volatility_cap()                       # daily: how much of the book to hold
        if wanted is None:
            return
        if self.rebalance_due or abs(wanted - self.scale) > REBALANCE_BAND:
            self.scale = wanted
            self.place_orders()
            self.rebalance_due = False

    # ------------------------------------------------------------- Layer 1: stock selection and weights
    def build_book(self, signal_before=None):
        """Monthly: pick the stocks and set their weights. Returns False when no book could be formed.

        `signal_before` is only used by the start-up catch-up build: it is the month's first session, and the
        book is then formed from the rows before it, exactly as a build on that session would have been."""
        selected = self.select_stocks(signal_before)
        if selected is None:
            return False
        names, dollar_volume, signal_time = selected
        self.book = self.set_weights(names, dollar_volume)
        self.names = names
        self.builds += 1
        self.first_book = self.first_book or self.time.date()
        self.log("BOOK %s signal %s switch %s | %s" % (
            self.time.date(), signal_time.date(), "ON" if self.switch_on else "off",
            " ".join("%s %.1f%%" % (s.value, 100 * w) for s, w in self.book.items())))
        return True

    def select_stocks(self, signal_before=None):
        """The 15 names to hold, their dollar volumes and the signal time; None when there is no usable data."""
        candidates = [s for s in self.members if s not in (self.spy, self.bil)]
        if not candidates:
            return None
        extra = 0 if signal_before is None else self.sessions_into_month
        history = self.past_history(candidates, PRICE_BARS + extra)
        if history.empty:
            return None
        close = rows_before(history["close"].unstack(0).sort_index(), signal_before)
        volume = history["volume"].unstack(0).reindex_like(close)

        # Pool: the most traded stocks with a full year of prices, one share class per company.
        enough = close.count() >= MIN_PRICE_BARS
        dollar_volume = (close * volume).iloc[-DOLLAR_VOLUME_DAYS:].mean()[enough].dropna().sort_values(ascending=False)
        dollar_volume = dollar_volume[np.isfinite(dollar_volume) & (dollar_volume > 0)]
        pool = one_per_company(list(dollar_volume.index))[:POOL_SIZE]
        if not pool:
            return None

        # Factors, then percentile ranks inside the pool (a missing value gets the neutral 0.5).
        signal_time = pd.Timestamp(close.index[-1]).tz_localize(None)      # the last close the signal uses
        snapshots = self.load_snapshots(pool, signal_time)
        quality = [quality_factors(snapshots[s], signal_time) for s in pool]
        factors = pd.DataFrame({"dv": [float(dollar_volume[s]) for s in pool],
                                "gpa": [q[0] for q in quality],
                                "accr": [q[1] for q in quality]}, index=pool)
        scores = factors.replace([np.inf, -np.inf], np.nan).rank(method="average", pct=True).fillna(0.5)
        composite = pd.Series(0.0, index=pool)
        for factor, weight in SCORE_WEIGHTS.items():
            composite = composite + scores[factor] * weight

        # Best 15, keeping current holdings that are still in the top 30. Ties keep the dollar-volume order.
        order = sorted(pool, key=lambda s: -float(composite[s]))
        names = keep_with_buffer(order, self.names, HOLDINGS, KEEP_RANK)
        return names, dollar_volume, signal_time

    def set_weights(self, names, dollar_volume):
        """Weights proportional to dollar volume, capped at MAX_WEIGHT."""
        return dict(zip(names, capped_weights([float(dollar_volume[s]) for s in names], MAX_WEIGHT)))

    def load_snapshots(self, symbols, signal):
        """Fundamental snapshots per stock: one per month end of the last four years plus one at the signal.
        Snapshots are cached, so each (stock, date) is read from the data set once."""
        month = signal.to_period("M")
        months = pd.period_range(month - FUNDAMENTAL_MONTHS, month, freq="M")
        result = {}
        for symbol in symbols:
            cache = self.snapshots.setdefault(symbol, {})
            for period in months:
                stamp = signal if period == month else period.end_time.normalize() + pd.Timedelta(hours=16)
                key = stamp.to_pydatetime()
                if key not in cache:
                    cache[key] = snapshot(Fundamental.for_date(key, symbol), stamp)
            cache = {t: s for t, s in cache.items() if months[0].start_time <= t <= signal}
            self.snapshots[symbol] = cache
            result[symbol] = [cache[t] for t in sorted(cache)]
        return result

    def past_history(self, symbols, bars):
        """Daily bars ending at the previous close. Refuses to return today's bar (no look-ahead)."""
        history = self.history(symbols, bars, Resolution.DAILY)
        if not history.empty:
            if max(pd.DatetimeIndex(history.index.get_level_values(-1)).date) >= self.time.date():
                raise RuntimeError("Signal history includes the execution session")
        return history

    # -------------------------------------------------------------------------- Layer 2: volatility cap
    def volatility_cap(self):
        """Share of the portfolio the stock book may take: min(1, target / realised volatility of the book)."""
        history = self.past_history(list(self.book), VOL_DAYS + 1)
        if history.empty:
            return None
        prices = history["close"].unstack(0).sort_index()
        if len(prices) < VOL_DAYS + 1 or any(s not in prices.columns for s in self.book):
            return None
        returns = prices.ffill().pct_change(fill_method=None).iloc[1:].fillna(0.0)
        weights = np.array([self.book[s] for s in returns.columns])
        vol = float((returns.to_numpy() @ weights).std(ddof=1) * np.sqrt(252))
        return 1.0 if vol <= 0 else min(1.0, VOL_TARGET / vol)

    # ---------------------------------------------------------------------- Layer 3: credit-spread switch
    def update_switch(self):
        """First session of a month, before the book is rebuilt. Decision day = the previous session."""
        last_bar = self.past_history([self.spy], 1)
        if last_bar.empty:
            return
        decision_day = pd.DatetimeIndex(last_bar.index.get_level_values(-1))[-1].date()
        on = spread_above_average(self.spread_observations(), decision_day)
        if on != self.switch_on:
            self.switch_changed = True
            self.log("SWITCH %s turns %s (decided on %s)" % (self.time.date(), "ON" if on else "off", decision_day))
        self.switch_on = on
        self.switch_months += int(on)

    def spread_observations(self):
        """All credit-spread observations so far, as (date the value belongs to, value)."""
        history = self.history(Fred, self.spread, datetime(1998, 1, 1), self.time, Resolution.DAILY)
        if history is None or len(history) == 0:
            return []
        stamps = pd.DatetimeIndex(history.index.get_level_values(-1))
        # QuantConnect stamps a FRED value one day after the date it belongs to; undo that. Whether a value
        # counts as published is decided in spread_above_average(): only dates before the decision day.
        return [((t - timedelta(days=1)).date(), float(v)) for t, v in zip(stamps, history["value"])]

    # ---------------------------------------------------------------------------------------- orders
    def place_orders(self):
        """Move the portfolio to: book weight x volatility scale x switch multiplier, the rest in BIL."""
        nav = float(self.portfolio.total_portfolio_value)
        exposure = SWITCH_EXPOSURE if self.switch_on else 1.0
        targets = {s: float(w * self.scale * exposure) for s, w in self.book.items()}
        if self.securities[self.bil].price > 0 and self.securities[self.bil].is_tradable:
            targets[self.bil] = max(0.0, INVESTED - sum(targets.values()))
        held = [kv.key for kv in self.portfolio if kv.value.invested]
        orders = []
        for symbol in set(held) | set(targets):
            security = self.securities[symbol]
            price = float(security.price)
            if price <= 0 or not security.is_tradable:
                continue
            shares = int(targets.get(symbol, 0.0) * nav / price) - self.portfolio[symbol].quantity
            if shares != 0 and abs(shares) * price > MIN_TRADE * nav:
                orders.append((shares, symbol))
        for shares, symbol in sorted(orders, key=lambda x: x[0]):       # sells first, they fund the buys
            self.market_on_close_order(symbol, shares)

    def on_order_event(self, event):
        if event.status == OrderStatus.INVALID:
            self.rejected += 1
            self.log("ORDER REJECTED " + str(event))

    # ---------------------------------------------------------------------------------------- report
    def record_close(self, session):
        """Portfolio value and stock exposure at the close of `session`."""
        nav = float(self.portfolio.total_portfolio_value)
        stocks = sum(abs(float(kv.value.holdings_value)) for kv in self.portfolio
                     if kv.value.invested and kv.key != self.bil)
        self.nav[session] = nav
        self.exposure[session] = stocks / nav if nav > 0 else 0.0

    def benchmark_returns(self, symbol, dates):
        """Daily returns of a buy-and-hold position in `symbol` (split- and dividend-adjusted) on `dates`."""
        start = datetime.combine(date.fromisoformat(self.window[0]), datetime.min.time()) - timedelta(days=10)
        end = min(self.time, datetime.combine(date.fromisoformat(self.window[1]), datetime.max.time()))
        history = self.history([symbol], start, end, Resolution.DAILY,
                               data_normalization_mode=DataNormalizationMode.ADJUSTED)
        if history.empty:
            return np.zeros(len(dates))
        prices = history["close"].unstack(0).sort_index()[symbol]
        prices.index = pd.Index(pd.DatetimeIndex(prices.index).date)
        prices = prices.groupby(level=0).last()
        prices = prices.where(prices > 0).dropna()
        return prices.pct_change(fill_method=None).reindex(dates).fillna(0.0).to_numpy(dtype=float)

    def on_end_of_algorithm(self):
        if self.last_session is None:
            return
        self.record_close(self.last_session)
        dates = sorted(self.nav)
        nav = np.array([START_CASH] + [self.nav[d] for d in dates], dtype=float)
        returns = nav[1:] / nav[:-1] - 1.0
        rf = self.benchmark_returns(self.bil, dates)         # Sharpe ratios are measured against T-bills
        out = dict(version="F2" if self.use_switch else "F1", start=self.window[0], end=self.window[1],
                   days=len(dates), end_value=round(float(nav[-1]), 2), **performance(returns, rf),
                   avg_stock_exposure=float(np.mean([self.exposure[d] for d in dates])),
                   fees=float(self.portfolio.total_fees), first_book=str(self.first_book),
                   monthly_builds=self.builds, months_switch_on=self.switch_months, rejected_orders=self.rejected)
        spy = performance(self.benchmark_returns(self.spy, dates), rf)
        out["spy"] = {k: spy[k] for k in ("total_return", "cagr", "sharpe", "max_dd")}
        rounded = {k: (round(v, 6) if isinstance(v, float) else v) for k, v in out.items()}
        rounded["spy"] = {k: round(v, 6) for k, v in out["spy"].items()}
        self.log("SUMMARY " + json.dumps(rounded, separators=(",", ":")))
        for key in ("total_return", "sharpe", "max_dd", "daily_vol"):
            self.set_runtime_statistic(key, "%.4f" % out[key])
