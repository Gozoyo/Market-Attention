# region imports
from AlgorithmImports import *
from datetime import date, datetime, timedelta
import base64
import gzip
import json
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform
# endregion

"""
F5: follow the market's attention, size it with two learned risk models          (Math 585 final project)
=========================================================================================================

One idea runs through every rule: the market's attention, measured by dollar volume, tells us where the
opportunities are; machine-learned risk models tell us how much of each opportunity to hold. The strategy is
long-only US large caps plus T-bills and has two layers. Layer 1 is the team's F3 selection, unchanged.

  Layer 1  WHAT to hold (once a month)
           Universe   S&P 500 members with a full year of daily prices, one share class per company.
           Sectors    Five Morningstar sectors: technology, communication services, consumer defensive,
                      healthcare and utilities.
           Money      Each sector gets its share of the five sectors' total 63-day average dollar volume.
           Names      15 names, split between the sectors in proportion to those shares (largest remainder,
                      at least one per sector).
           Selection  In each sector the candidates are its ceil(slots x 10 / 3) most traded stocks, ranked on
                      dollar volume (0.50), gross profitability (0.25) and low accruals (0.25). A holding is kept
                      while it stays in the top 2 x slots of its sector.
           Weights    [ML 1: Hierarchical Risk Parity] attention weight = F3's dollar-volume weight; risk weight
                      = HRP weight of the 15 names (Lopez de Prado 2016): a correlation tree learned from the last
                      252 daily returns groups names that move together, and recursive bisection gives each
                      group money in inverse proportion to its variance. Final weight = sqrt(attention weight x
                      risk weight), normalised, no stock above 20%. A name needs both attention and
                      diversification value to be large.

  Layer 2  HOW MUCH to hold (checked every day)
           [ML 2: HAR volatility forecast] Every day a regression is fitted on the book's own last 252 daily
           returns: log realised volatility of the next 21 days on log realised volatility of the last 5, 21
           and 63 days (Corsi 2009), using only days whose next 21 days are over. Stock exposure =
           min(1, 15% / max(forecast, last-21-day volatility)): the model may add caution, it may never remove
           the caution of the plain 21-day estimate. The exposure is changed only when the wanted figure is
           more than 0.10 away from the one in force, or on a monthly rebalance. The rest sits in T-bills.

Entry, exit and re-entry
  Entry     first trading day of a month: a stock enters when it is among the names selected in its sector.
  Exit      first trading day of a month: a holding leaves when it drops out of the top 2 x slots of its
            sector, or out of the sector's candidate pool.
  Re-entry  a stock that left comes back the same way it entered.
  Scaling   any day: exposure moves down when either volatility estimate rises, and back up only when both
            have come down (Layer 2), in steps larger than 0.10.
  Cash      whatever is not in stocks sits in BIL (1-3 month T-bill ETF), less a 1% cash buffer.

Timing and costs
  Every decision is taken at 10:00 from data up to the previous close. Orders are market-on-close. Every
  order, BIL included, pays 10 basis points of traded value. No leverage, no short positions.

Reporting only (no effect on trading): monthly diagnostics for the report - the share of the 100 most traded
stocks' co-movement explained by the first principal component, the effective number of independent bets of
the book (squared diversification ratio) with F3's and F5's weights, and each sector's contribution to the book's return.

Parameters of the QuantConnect project (all optional)
  start, end   backtest dates, YYYY-MM-DD                              default 2010-01-01 to 2019-12-31
  universe     sp500 (default) | top500 = the 500 most traded US stocks with fundamentals, used only for the
               2000-2009 reference run because index membership is not available before 2010
"""


# ------------------------------------------------------------------------------------------- parameters
DEFAULT_START, DEFAULT_END = "2010-01-01", "2019-12-31"
START_CASH = 10_000_000

# Layer 1: sectors, stock selection and weights
SECTORS = {311: "Technology", 308: "Communication Services", 205: "Consumer Defensive",
           206: "Healthcare", 207: "Utilities"}          # Morningstar sector codes of the sectors held
HOLDINGS = 15                     # names held, all sectors together
MIN_PER_SECTOR = 1                # every sector holds at least this many names
KEEP_MULTIPLE = 2                 # a holding is kept while its sector rank is better than 2 x the sector's slots
DOLLAR_VOLUME_DAYS = 63           # sessions in the average dollar volume
PRICE_BARS = 253                  # daily bars requested per stock ...
MIN_PRICE_BARS = 252              # ... of which at least this many must have a close
SCORE_WEIGHTS = {"dv": 0.50, "gpa": 0.25, "accr": 0.25}
MAX_WEIGHT = 0.20                 # cap on one stock, as a share of the stock book
FUNDAMENTAL_MONTHS = 48           # months of monthly fundamental snapshots kept per stock
SAME_COMPANY = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA"), ("BRK.A", "BRK.B"),
                ("DISCA", "DISCK"), ("LBTYA", "LBTYK"), ("BF.A", "BF.B")]                # hold one share class
RISK_DAYS = 252                   # daily returns behind the HRP tree and the HAR fit (one year)

# Layer 2: volatility cap
VOL_TARGET = 0.15                 # annualised
VOL_DAYS = 21                     # daily returns in the estimate
REBALANCE_BAND = 0.10             # smallest exposure change that triggers a trade between month starts
HAR_HORIZON = 21                  # the forecast is for the next month of trading days
HAR_LAGS = (5, 21, 63)            # a week, a month and a quarter of realised volatility

# Reporting only
CROWD = 100                       # the most traded stocks, for the co-movement diagnostic
CROWD_DAYS = 63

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


# ============================================================================== Layer 1 helpers: sectors
def pool_size(slots):
    """Candidates per sector: ceil(slots x 10 / 3), the 50-for-15 ratio of F1."""
    return (10 * slots + 2) // 3


def sector_slots(shares, available):
    """Names per sector: HOLDINGS split in proportion to `shares` by the largest-remainder method.

    shares: {sector: share of the money, summing to 1}. available: {sector: number of stocks it has}.
    Every sector gets at least MIN_PER_SECTOR. If the minimum pushes the total above HOLDINGS, slots are taken
    back from the most over-served sectors; missing slots go to the largest remainders."""
    sectors = sorted(shares)
    quota = {s: HOLDINGS * shares[s] for s in sectors}
    slots = {s: min(available[s], max(MIN_PER_SECTOR, int(quota[s] + 1e-9))) for s in sectors}
    while sum(slots.values()) > HOLDINGS:
        candidates = [s for s in sectors if slots[s] >= 2]
        if not candidates:
            break
        over = min(candidates, key=lambda s: (quota[s] - slots[s], shares[s], -s))
        slots[over] -= 1
    while sum(slots.values()) < HOLDINGS:
        candidates = [s for s in sectors if slots[s] < available[s]]
        if not candidates:
            break
        under = max(candidates, key=lambda s: (quota[s] - slots[s], shares[s], -s))
        slots[under] += 1
    return slots


# ============================================================================ ML 1: Hierarchical Risk Parity
def hrp_weights(returns):
    """Hierarchical Risk Parity (Lopez de Prado 2016). returns: days x stocks.
    1. distance d = sqrt((1 - correlation) / 2); single-linkage clustering learns a tree of co-moving names;
    2. the names are ordered along the tree;
    3. recursive bisection: at each split each half receives money in inverse proportion to its variance
       (inverse-variance weights inside the half)."""
    cov = returns.cov().to_numpy()
    n = cov.shape[0]
    if n == 1:
        return np.ones(1)
    sd = np.sqrt(np.clip(np.diag(cov), 1e-12, None))
    corr = np.clip(cov / np.outer(sd, sd), -1, 1)
    dist = np.sqrt(np.clip(0.5 * (1 - corr), 0, 1))
    np.fill_diagonal(dist, 0.0)
    order = list(leaves_list(linkage(squareform(dist, checks=False), method="single")))
    w = np.ones(n)

    def cluster_var(idx):
        c = cov[np.ix_(idx, idx)]
        iv = 1.0 / np.clip(np.diag(c), 1e-12, None)
        iv /= iv.sum()
        return float(iv @ c @ iv)

    stack = [order]
    while stack:
        items = stack.pop()
        if len(items) < 2:
            continue
        half = len(items) // 2
        left, right = items[:half], items[half:]
        vl, vr = cluster_var(left), cluster_var(right)
        alpha = 1 - vl / (vl + vr) if (vl + vr) > 0 else 0.5
        w[left] *= alpha
        w[right] *= 1 - alpha
        stack += [left, right]
    return w / w.sum()


# ============================================================================ ML 2: HAR volatility forecast
def har_forecast(r, horizon=HAR_HORIZON):
    """Walk-forward volatility forecast (Corsi 2009). r: daily returns of the book, oldest first.
    Fits log rv(t+1..t+horizon) = b0 + b1 log rv5(t) + b2 log rv21(t) + b3 log rv63(t) by least squares on the
    days whose target window has already ended, then forecasts from today's rv5, rv21, rv63.
    Returns annualised volatility, or None when there is too little history."""
    r = np.asarray(r, dtype=float)
    n = len(r)
    if n < 130:
        return None
    sq = r * r

    def rv(t, w):
        return np.sqrt(sq[t - w + 1:t + 1].mean() + 1e-12)

    def features(t):
        return [1.0] + [np.log(rv(t, w)) for w in HAR_LAGS]

    xs, ys = [], []
    for t in range(max(HAR_LAGS) - 1, n - horizon):
        xs.append(features(t))
        ys.append(np.log(np.sqrt(sq[t + 1:t + 1 + horizon].mean() + 1e-12)))
    if len(xs) < 40:
        return None
    x, y = np.array(xs), np.array(ys)
    beta = np.linalg.solve(x.T @ x + 1e-6 * np.eye(x.shape[1]), x.T @ y)
    resid = y - x @ beta
    now = np.array(features(n - 1))
    return float(np.exp(now @ beta + 0.5 * resid.var()) * np.sqrt(252))   # log-normal bias correction


# ================================================================================ reporting-only diagnostics
def pc1_share(returns):
    """Share of the correlation of a set of stocks explained by its first principal component."""
    x = returns.fillna(0.0).to_numpy(dtype=float)
    keep = x.std(0) > 0
    if keep.sum() < 3:
        return None
    eig = np.linalg.eigvalsh(np.corrcoef(x[:, keep].T))
    return float(eig[-1] / eig.sum())


def effective_bets(returns, weights):
    """Effective number of independent bets = squared diversification ratio (Choueifaty and Coignard 2008):
    (sum of w_i sigma_i / sigma of the portfolio)^2. One stock, or stocks that always move together, give 1;
    n uncorrelated stocks of equal risk and weight give n."""
    cov = np.cov(returns.fillna(0.0).to_numpy(dtype=float).T)
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    port = float(w @ cov @ w)
    if port <= 0:
        return None
    return float((w @ np.sqrt(np.clip(np.diag(cov), 0, None))) ** 2 / port)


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
class F5Final(QCAlgorithm):

    def initialize(self):
        start = self.get_parameter("start", DEFAULT_START)
        end = self.get_parameter("end", DEFAULT_END)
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
        self.universe_name = self.get_parameter("universe", "sp500")
        if self.universe_name == "top500":
            self.add_universe(self.select_top500)
        else:
            self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_sp500))
        self.set_benchmark(self.spy)
        self.schedule.on(self.date_rules.every_day(self.spy),
                         self.time_rules.after_market_open(self.spy, 30), self.trade_at_10am)

        # State
        self.members = []              # today's index members
        self.book = {}                 # stock -> weight inside the stock book (sums to 1 or less), set monthly
        self.names = []                # the stocks of the book (the buffer rule needs last month's)
        self.scale = 1.0               # Layer 2: share of the portfolio the volatility cap allows in stocks
        self.rebalance_due = False
        self.last_session = None
        self.month_first, self.sessions_into_month, self.catch_up = None, 0, False
        self.snapshots = {}            # stock -> {timestamp: fundamental snapshot}
        # Records for the end-of-run report
        self.nav, self.exposure = {}, {}
        self.first_book, self.builds, self.rejected = None, 0, 0
        self.vol_used, self.vol_21, self.vol_forecast = {}, {}, {}     # Layer 2 inputs, by session
        self.records = []              # monthly book and diagnostics, for the report
        self.last_prices = {}          # the book's weights and prices at the last signal (sector contributions)

    # ---------------------------------------------------------------------------------------- universe
    def select_sp500(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members

    def select_top500(self, fundamentals):
        """2000-2009 reference only: the 500 most traded stocks with fundamentals and a price above USD 5."""
        picked = [f for f in fundamentals if f.has_fundamental_data and f.price > 5 and f.dollar_volume > 0]
        picked = sorted(picked, key=lambda f: f.dollar_volume, reverse=True)[:500]
        self.members = [f.symbol for f in picked]
        return self.members

    # ------------------------------------------------------------------------------------ daily driver
    def trade_at_10am(self):
        today = self.time.date()
        if self.last_session is not None:
            self.record_close(self.last_session)                   # yesterday's close, after its orders have filled
        new_month = self.last_session is None or (today.year, today.month) != (
            self.last_session.year, self.last_session.month)
        self.last_session = today

        if new_month:                                        # monthly: the new book
            self.month_first, self.sessions_into_month = today, 0
            if self.members and self.build_book():
                self.rebalance_due = True
        else:
            self.sessions_into_month += 1
            if self.catch_up and self.members and self.build_book(signal_before=self.month_first):
                self.rebalance_due = True
        self.catch_up = catch_up_due(new_month, bool(self.book), self.catch_up)
        if not self.book:
            return

        wanted = self.volatility_cap(today)                  # daily: how much of the book to hold
        if wanted is None:
            return
        if self.rebalance_due or abs(wanted - self.scale) > REBALANCE_BAND:
            self.scale = wanted
            self.place_orders()
            self.rebalance_due = False

    # ---------------------------------------------------- Layer 1: sectors, stock selection and weights
    def build_book(self, signal_before=None):
        """Monthly: split the money and the names between the sectors, pick the stocks and set their weights.
        Returns False when no book could be formed.

        `signal_before` is only used by the start-up catch-up build: it is the month's first session, and the
        book is then formed from the rows before it, exactly as a build on that session would have been."""
        candidates = [s for s in self.members if s not in (self.spy, self.bil)]
        if not candidates:
            return False
        extra = 0 if signal_before is None else self.sessions_into_month
        history = self.past_history(candidates, PRICE_BARS + extra)
        if history.empty:
            return False
        close = rows_before(history["close"].unstack(0).sort_index(), signal_before)
        volume = history["volume"].unstack(0).reindex_like(close)

        # Eligible stocks: a full year of prices. Ranked by dollar volume, one share class per company.
        enough = close.count() >= MIN_PRICE_BARS
        dollar_volume = (close * volume).iloc[-DOLLAR_VOLUME_DAYS:].mean()[enough].dropna().sort_values(ascending=False)
        dollar_volume = dollar_volume[np.isfinite(dollar_volume) & (dollar_volume > 0)]
        ranked = one_per_company(list(dollar_volume.index))
        if not ranked:
            return False
        signal_time = pd.Timestamp(close.index[-1]).tz_localize(None)      # the last close the signal uses
        returns = close.ffill().pct_change(fill_method=None).iloc[1:]

        # Sector shares of the money: dollar volume of all eligible stocks of a sector (both share classes of a
        # company count here), rescaled so that the sectors held add up to 100%.
        sector = self.sector_labels(list(dollar_volume.index), signal_time)
        sector_volume = {}
        for symbol in dollar_volume.index:
            code = sector.get(symbol, 0)
            sector_volume[code] = sector_volume.get(code, 0.0) + float(dollar_volume[symbol])
        stocks_of = {code: [s for s in ranked if sector.get(s, 0) == code] for code in SECTORS}
        held = [code for code in SECTORS if stocks_of[code] and sector_volume.get(code, 0.0) > 0]
        total = sum(sector_volume[code] for code in held)
        if not held or total <= 0:
            return False
        shares = {code: sector_volume[code] / total for code in held}
        slots = sector_slots(shares, {code: len(stocks_of[code]) for code in held})
        pools = {code: stocks_of[code][:pool_size(slots[code])] for code in held}

        # Quality factors of every candidate (point-in-time fundamentals).
        in_a_pool = set(s for pool in pools.values() for s in pool)
        snapshots = self.load_snapshots([s for s in ranked if s in in_a_pool], signal_time)
        quality = {s: quality_factors(snapshots[s], signal_time) for s in snapshots}

        # Sector by sector: percentile ranks inside the pool (a missing value gets the neutral 0.5), the best
        # `slots` names with the keep rule, weights by dollar volume under the single-stock cap.
        book, picks_all = {}, []
        for code in sorted(shares):
            pool = pools[code]
            factors = pd.DataFrame({"dv": [float(dollar_volume[s]) for s in pool],
                                    "gpa": [quality[s][0] for s in pool],
                                    "accr": [quality[s][1] for s in pool]}, index=pool)
            scores = factors.replace([np.inf, -np.inf], np.nan).rank(method="average", pct=True).fillna(0.5)
            composite = pd.Series(0.0, index=pool)
            for factor, weight in SCORE_WEIGHTS.items():
                composite = composite + scores[factor] * weight
            order = sorted(pool, key=lambda s: -float(composite[s]))       # ties keep the dollar-volume order
            picks = keep_with_buffer(order, self.names, slots[code], KEEP_MULTIPLE * slots[code])
            picks_all += picks
            inside = capped_weights([float(dollar_volume[s]) for s in picks], min(1.0, MAX_WEIGHT / shares[code]))
            for symbol, weight in zip(picks, inside):
                book[symbol] = float(shares[code] * weight)

        # ML 1: attention weight x HRP risk weight (geometric mean), single-stock cap.
        attention = dict(book)
        if len(picks_all) > 1:
            risk = hrp_weights(returns[picks_all].iloc[-RISK_DAYS:].fillna(0.0))
            dv = np.array([book[s] for s in picks_all])
            mixed = np.sqrt(np.clip(risk / risk.sum(), 0, None) * np.clip(dv / dv.sum(), 0, None))
            book = {s: float(x) for s, x in zip(picks_all, capped_weights(mixed, MAX_WEIGHT))}

        self.record_month(signal_time, close, returns, ranked, shares, slots, sector, attention, book)
        self.book, self.names = book, list(book)
        self.builds += 1
        self.first_book = self.first_book or self.time.date()
        return True

    def record_month(self, signal_time, close, returns, ranked, shares, slots, sector, attention, book):
        """Reporting only: the month's book and three diagnostics (no effect on trading)."""
        contribution = {}
        for symbol, (weight, price, code) in self.last_prices.items():     # last month's book over the month
            if symbol in close.columns and np.isfinite(close[symbol].iloc[-1]) and price > 0:
                gain = float(close[symbol].iloc[-1] / price - 1)
                c = contribution.setdefault(SECTORS.get(code, "other"), [0.0, 0.0])
                c[0] += weight * gain
                c[1] += weight
        picks = list(book)
        recent = returns[picks].iloc[-RISK_DAYS:]
        crowd = [s for s in ranked[:CROWD] if s in returns.columns]
        pc1 = pc1_share(returns[crowd].iloc[-CROWD_DAYS:])
        enb_f3 = effective_bets(recent, [attention[s] for s in picks]) if len(picks) > 1 else None
        enb_f5 = effective_bets(recent, [book[s] for s in picks]) if len(picks) > 1 else None
        self.records.append({"d": str(self.time.date()), "signal": str(signal_time.date()),
                             "sectors": {SECTORS[c]: [round(shares[c], 4), slots[c]] for c in sorted(shares)},
                             "book": {s.value: round(w, 4) for s, w in book.items()},
                             "f3_weights": {s.value: round(w, 4) for s, w in attention.items()},
                             "sector_of": {s.value: SECTORS.get(sector.get(s, 0), "other") for s in book},
                             "pc1": None if pc1 is None else round(pc1, 4),
                             "bets_f3": None if enb_f3 is None else round(enb_f3, 3),
                             "bets_f5": None if enb_f5 is None else round(enb_f5, 3),
                             "contribution": {k: [round(v[0], 5), round(v[1], 4)] for k, v in contribution.items()}})
        self.last_prices = {s: (w, float(close[s].iloc[-1]), sector.get(s, 0)) for s, w in book.items()}
        self.log("BOOK %s signal %s | %s | %s" % (
            self.time.date(), signal_time.date(),
            " ".join("%s %.1f%% x%d" % (SECTORS[c], 100 * shares[c], slots[c]) for c in sorted(shares)),
            " ".join("%s %.1f%%" % (s.value, 100 * w) for s, w in book.items())))

    def sector_labels(self, symbols, signal):
        """Morningstar sector code of each stock as the fundamental data stood at the signal close.
        Only the sectors held are returned; a stock without a label belongs to no sector."""
        stamp = signal.to_pydatetime()
        labels = {}
        for symbol in symbols:
            try:
                fundamental = Fundamental.for_date(stamp, symbol)
                if fundamental is None or not fundamental.has_fundamental_data:
                    continue
                code = int(fundamental.asset_classification.morningstar_sector_code)
            except Exception:
                continue
            if code in SECTORS:
                labels[symbol] = code
        return labels

    def load_snapshots(self, symbols, signal):
        """Fundamental snapshots per stock: one per month end of the last four years plus one at the signal.
        Snapshots are cached, so each (stock, date) is read from the data set once. The loop goes date by date
        because the data set answers much faster when consecutive reads ask for the same day."""
        month = signal.to_period("M")
        months = pd.period_range(month - FUNDAMENTAL_MONTHS, month, freq="M")
        for period in months:
            stamp = signal if period == month else period.end_time.normalize() + pd.Timedelta(hours=16)
            key = stamp.to_pydatetime()
            for symbol in symbols:
                cache = self.snapshots.setdefault(symbol, {})
                if key not in cache:
                    cache[key] = snapshot(Fundamental.for_date(key, symbol), stamp)
        result = {}
        for symbol in symbols:
            cache = {t: s for t, s in self.snapshots[symbol].items() if months[0].start_time <= t <= signal}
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
    def volatility_cap(self, today):
        """Share of the portfolio the stock book may take: min(1, target / max(HAR forecast, 21-day volatility)).
        Both estimates use the current book's weights applied to its stocks' past daily returns."""
        history = self.past_history(list(self.book), RISK_DAYS + 1)
        if history.empty:
            return None
        prices = history["close"].unstack(0).sort_index()
        if len(prices) < VOL_DAYS + 1 or any(s not in prices.columns for s in self.book):
            return None
        returns = prices.ffill().pct_change(fill_method=None).iloc[1:].fillna(0.0)
        weights = np.array([self.book[s] for s in returns.columns])
        book_returns = returns.to_numpy() @ weights
        vol = float(book_returns[-VOL_DAYS:].std(ddof=1) * np.sqrt(252))
        self.vol_21[today] = vol
        forecast = har_forecast(book_returns)
        if forecast is not None and np.isfinite(forecast):
            self.vol_forecast[today] = forecast
            vol = max(vol, forecast)          # the learned forecast can only add caution
        self.vol_used[today] = vol
        return 1.0 if vol <= 0 else min(1.0, VOL_TARGET / vol)

    # ---------------------------------------------------------------------------------------- orders
    def place_orders(self):
        """Move the portfolio to: book weight x volatility scale, the rest in BIL."""
        nav = float(self.portfolio.total_portfolio_value)
        targets = {s: float(w * self.scale) for s, w in self.book.items()}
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
        out = dict(version="F5", universe=self.universe_name, start=self.window[0], end=self.window[1],
                   days=len(dates), end_value=round(float(nav[-1]), 2), **performance(returns, rf),
                   avg_stock_exposure=float(np.mean([self.exposure[d] for d in dates])),
                   fees=float(self.portfolio.total_fees), first_book=str(self.first_book),
                   monthly_builds=self.builds, rejected_orders=self.rejected)
        spy = performance(self.benchmark_returns(self.spy, dates), rf)
        out["spy"] = {k: spy[k] for k in ("total_return", "cagr", "sharpe", "max_dd")}
        rounded = {k: (round(v, 6) if isinstance(v, float) else v) for k, v in out.items()}
        rounded["spy"] = {k: round(v, 6) for k, v in out["spy"].items()}
        self.log("SUMMARY " + json.dumps(rounded, separators=(",", ":")))
        for key in ("total_return", "sharpe", "max_dd", "daily_vol"):
            self.set_runtime_statistic(key, "%.4f" % out[key])
        self.write_payload(rounded, dates, returns, rf)

    def write_payload(self, summary, dates, returns, rf):
        """Daily series and monthly records for the report, as gzip + base64 in numbered log lines."""
        spy = self.benchmark_returns(self.spy, dates)

        def series(values):
            return [None if values.get(d) is None else round(float(values[d]), 5) for d in dates]

        payload = dict(summary=summary, dates=[str(d) for d in dates],
                       r=[round(float(x), 7) for x in returns], rf=[round(float(x), 7) for x in rf],
                       spy=[round(float(x), 7) for x in spy], el=[round(self.exposure[d], 4) for d in dates],
                       v21=series(self.vol_21), vf=series(self.vol_forecast), vu=series(self.vol_used),
                       books=self.records)
        blob = base64.b64encode(gzip.compress(json.dumps(payload, separators=(",", ":")).encode())).decode()
        parts = [blob[i:i + 3000] for i in range(0, len(blob), 3000)]
        self.log("PAYM|%d|%d" % (len(parts), len(blob)))
        for i, part in enumerate(parts):
            self.log("PAYP|%04d|%s" % (i, part))
