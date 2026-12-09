# region imports
from AlgorithmImports import *
from datetime import date, datetime, timedelta
import base64
import gzip
import json
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster, leaves_list
from scipy.spatial.distance import squareform
# endregion

"""
Round 11 research engine: "follow the crowd when it is calm, hedge the crowd when it panics".

Starts from the delivered F3 file (round9/f3/code/main.py). With the default variant string it is F3.
Every experimental choice is read from the project parameter 'v', a ';'-separated list of key=value:

  sel   f3 | clu        candidates: F3's five sectors | the 100 most traded stocks clustered into K themes
  k     6               number of themes (sel=clu)
  bud   dv | rp | dvrp  sector/theme budget: dollar-volume share | inverse volatility | sqrt(dv share x iv share)
  size  dv | hrp        stock weights: dollar volume inside the sector | HRP over the 15 names
  rank  fixed | ml      composite 0.5/0.25/0.25 | walk-forward ridge ranking model
  hedge none | spy | etf | junk | junkp
  cap   on | off        volatility cap
  short 0.30            short-leg size for hedge=junk (share of the stock book)
  hr    1.0             hedge ratio multiplier
  pvol  0.15            panic: SPY 21-day volatility above this ...
  ptr   200             ... and SPY below its this-day average
  uni   sp500 | top500  universe (top500 = 500 most traded stocks with fundamentals, for years before 2009)

Other parameters: start, end (YYYY-MM-DD), label (free text, echoed in the payload).
"""

# ------------------------------------------------------------------------------------------- parameters
DEFAULT_START, DEFAULT_END = "2010-01-01", "2019-12-31"
START_CASH = 10_000_000
DEFAULT_V = ("sel=f3;k=6;bud=dv;size=mix;rank=fixed;hedge=none;cap=harmax;short=0.30;hr=1.0;pvol=0.15;ptr=200;uni=sp500;"
             "pd=1;short2=0.60;regime=off;rhedge=junkp;rsize=switch;sup=ttm")
# Round 14 options: regime=on switches on the two-axis state (attention x support): rsize=switch uses F3
#   weights when support is intact and size=mix weights when it is breaking (rsize=fixed keeps size=...);
#   the hedge rhedge (junkp | spy) is on only in panic AND support breaking.
# F5 = F3 with two risk-model changes, now the defaults: size=mix and cap=harmax
# (cap=harmax: the volatility cap uses the larger of the HAR forecast and the last-21-day estimate).
# Round 12 options:
#   size=mix   stock weights proportional to sqrt(dollar-volume weight x HRP weight), 20% cap
#   cap=har    the volatility estimate of the cap is a walk-forward regression forecast (log rv5, rv21, rv63
#              -> log realised volatility of the next 21 days), fitted on the book's own past year
#   pd=N       panic only after the raw panic condition has held for N consecutive sessions
#   hedge=junk2  junk short leg at 'short' in calm and at 'short2' in panic

SECTORS = {311: "Technology", 308: "Communication Services", 205: "Consumer Defensive",
           206: "Healthcare", 207: "Utilities"}
ALL_SECTORS = {101: "Basic Materials", 102: "Consumer Cyclical", 103: "Financial Services", 104: "Real Estate",
               205: "Consumer Defensive", 206: "Healthcare", 207: "Utilities", 308: "Communication Services",
               309: "Energy", 310: "Industrials", 311: "Technology"}
SECTOR_ETF = {101: "XLB", 102: "XLY", 103: "XLF", 104: "IYR", 205: "XLP", 206: "XLV", 207: "XLU",
              308: "XLC", 309: "XLE", 310: "XLI", 311: "XLK"}
XLC_START = date(2018, 6, 20)
HOLDINGS = 15
MIN_PER_SECTOR = 1
KEEP_MULTIPLE = 2
DOLLAR_VOLUME_DAYS = 63
PRICE_BARS = 253
MIN_PRICE_BARS = 252
SCORE_WEIGHTS = {"dv": 0.50, "gpa": 0.25, "accr": 0.25}
MAX_WEIGHT = 0.20
FUNDAMENTAL_MONTHS = 48
SAME_COMPANY = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA"), ("BRK.A", "BRK.B"),
                ("DISCA", "DISCK"), ("LBTYA", "LBTYK"), ("BF.A", "BF.B")]
CROWD = 100                       # the crowd: most traded stocks (clusters, junk short leg)
JUNK_NAMES = 10

VOL_TARGET = 0.15
VOL_DAYS = 21
REBALANCE_BAND = 0.10
BETA_DAYS = 63

INVESTED = 0.99
FEE_RATE = 0.001
MIN_TRADE = 1e-4
BORROW_STOCK, BORROW_ETF = 0.005, 0.0025
MAX_SHORT = 0.90                  # short value never above this share of NAV

ML_MIN_MONTHS = 24
ML_RIDGE = 5.0
ML_FEATURES = ["dv", "shock", "mom", "rev", "vol", "beta", "gpa", "accr"]


def parse_variant(text):
    out = dict(kv.split("=") for kv in DEFAULT_V.split(";"))
    for kv in (text or "").split(";"):
        if "=" in kv:
            k, v = kv.split("=", 1)
            out[k.strip()] = v.strip()
    for k in ("k", "ptr", "pd"):
        out[k] = int(out[k])
    for k in ("short", "hr", "pvol", "short2"):
        out[k] = float(out[k])
    return out


# ============================================================================ selection helpers (F3)
def one_per_company(ranked):
    group = {ticker: i for i, pair in enumerate(SAME_COMPANY) for ticker in pair}
    seen, out = set(), []
    for symbol in ranked:
        key = group.get(symbol.value, symbol)
        if key not in seen:
            seen.add(key)
            out.append(symbol)
    return out


def keep_with_buffer(order, held, count, keep_rank):
    rank = {s: i for i, s in enumerate(order)}
    keep = sorted([s for s in held if rank.get(s, 10**9) < keep_rank], key=rank.get)[:count]
    fill = [s for s in order if s not in keep][:count - len(keep)]
    return sorted(keep + fill, key=rank.get)


def capped_weights(raw, cap):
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
    if day is None:
        return frame
    return frame.loc[pd.DatetimeIndex(frame.index).date < day].iloc[-bars:]


def catch_up_due(new_month, has_book, was_due):
    return (not has_book) and (new_month or was_due)


def pool_size(slots):
    return (10 * slots + 2) // 3


def sector_slots(shares, available):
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


# ============================================================================ ML helpers (Track A)
def correlation_clusters(returns, k):
    """Hierarchical clustering of return co-movement into at most k themes.
    The market factor (first principal component) is removed first, so that in a crisis, when everything
    moves together, the themes still separate; stocks are then described by their row of correlation
    distances and grouped with Ward linkage (balanced clusters).
    returns: DataFrame (days x stocks), no NaN. Returns {column: theme id 1..k}."""
    x = returns.to_numpy(dtype=float)
    sd = x.std(0)
    sd[sd <= 0] = 1.0
    x = (x - x.mean(0)) / sd
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    resid = x - np.outer(u[:, 0] * s[0], vt[0])
    corr = np.nan_to_num(np.corrcoef(resid.T), nan=0.0)
    np.fill_diagonal(corr, 1.0)
    dist = np.sqrt(np.clip(0.5 * (1.0 - corr), 0.0, 1.0))
    z = linkage(dist, method="ward")
    labels = fcluster(z, t=k, criterion="maxclust")
    return {c: int(l) for c, l in zip(returns.columns, labels)}


def hrp_weights(returns):
    """Hierarchical Risk Parity (Lopez de Prado 2016): single-linkage tree on correlation distance,
    quasi-diagonal order, recursive bisection with inverse-variance cluster variances."""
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


def ridge_fit(x, y, lam):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    xm, ym = x.mean(0), y.mean()
    xc, yc = x - xm, y - ym
    beta = np.linalg.solve(xc.T @ xc + lam * np.eye(x.shape[1]), xc.T @ yc)
    return beta, xm, ym


def har_forecast(r, horizon=21):
    """Walk-forward volatility forecast (Corsi 2009 HAR form, fitted by least squares on the series itself).
    r: 1-D array of daily returns (oldest first, at least 130). Returns annualised forecast volatility of the
    next horizon days, or None. Features at day t use returns up to t; the target is the realised volatility
    of t+1..t+horizon, so only days whose target has ended enter the fit."""
    r = np.asarray(r, dtype=float)
    n = len(r)
    if n < 130:
        return None
    sq = r * r

    def rv(t, w):
        return np.sqrt(sq[t - w + 1:t + 1].mean() + 1e-12)

    xs, ys = [], []
    for t in range(62, n - horizon):
        xs.append([1.0, np.log(rv(t, 5)), np.log(rv(t, 21)), np.log(rv(t, 63))])
        ys.append(np.log(np.sqrt(sq[t + 1:t + 1 + horizon].mean() + 1e-12)))
    if len(xs) < 40:
        return None
    x, y = np.array(xs), np.array(ys)
    beta = np.linalg.solve(x.T @ x + 1e-6 * np.eye(4), x.T @ y)
    resid = y - x @ beta
    t = n - 1
    now = np.array([1.0, np.log(rv(t, 5)), np.log(rv(t, 21)), np.log(rv(t, 63))])
    return float(np.exp(now @ beta + 0.5 * resid.var()) * np.sqrt(252))


def rank_frame(frame):
    """Cross-sectional percentile ranks centred at 0 (missing = 0, the neutral value)."""
    return frame.replace([np.inf, -np.inf], np.nan).rank(pct=True).sub(0.5).fillna(0.0)


# ============================================================================ fundamentals (F3, unchanged)
STATEMENTS = {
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
    path, filed_name = STATEMENTS[statement]
    ending = _stamp(_period(_get(fundamental, path + ".period_ending_date"), period))
    filed = _stamp(_period(_get(fundamental, path + "." + filed_name), period))
    if statement != "earnings":
        ending = ending or _stamp(_period(_get(fundamental, "financial_statements.period_ending_date"), period))
        filed = filed or _stamp(_period(_get(fundamental, "financial_statements.file_date"), period))
    return ending, filed


def snapshot(fundamental, as_of):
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

    period = QUARTER
    assets = read("total_assets", "balance", period)
    if not np.isfinite(assets) or assets <= 0:
        period = YEAR
        assets = read("total_assets", "balance", period)
    record["assets"] = assets
    record["balance_period"], record["balance_filed"] = dates["balance", period]
    record["gross_profit"] = read("gross_profit", "income", YEAR)
    record["ni_q"] = read("net_income", "income", QUARTER)
    record["net_income"] = read("net_income", "income", YEAR)
    record["operating_cash_flow"] = read("operating_cash_flow", "cashflow", YEAR)
    record["earnings_period"], record["earnings_filed"] = dates["earnings", QUARTER]
    income_end, income_filed = dates["income", QUARTER]
    balance_filed = dates["balance", QUARTER][1]
    record["quarter_period"] = income_end
    record["quarter_filed"] = max(income_filed, balance_filed) if income_filed and balance_filed else None
    return record


def usable_snapshots(snapshots, signal):
    out = []
    for record in snapshots:
        as_of, available = record.get("as_of"), record.get("available_at")
        if as_of is None or available is None or max(as_of, available) > signal:
            continue
        dated = [record.get(key) for key in REPORT_DATES]
        if not any(d is not None and d > min(as_of, available) for d in dated):
            out.append(record)
    return out


def support_change(snapshots, signal, mode="ttm"):
    """mode ttm: trailing-12-month net income (last four filed quarters) minus the same sum one year earlier.
    mode q: latest filed quarter's net income minus the same quarter one year earlier.
    None if the needed consecutive filed quarters are not available."""
    q = {}
    for rec in usable_snapshots(snapshots, signal):
        end, filed, v = rec.get("quarter_period"), rec.get("quarter_filed"), _number(rec.get("ni_q"))
        if end is None or filed is None or filed > signal or not np.isfinite(v):
            continue
        q[end] = v
    if mode == "q":
        if len(q) < 5:
            return None
        s = pd.Series(q).sort_index().iloc[-5:]
        if not 330 <= (s.index[-1] - s.index[0]).days <= 400:   # same quarter, one year earlier
            return None
        return float(s.iloc[-1]) - float(s.iloc[0])
    if len(q) < 8:
        return None
    s = pd.Series(q).sort_index().iloc[-8:]
    span = (s.index[-1] - s.index[0]).days
    if not 600 <= span <= 700:               # seven quarters apart, no gap
        return None
    return float(s.iloc[4:].sum()) - float(s.iloc[:4].sum())


def quality_factors(snapshots, signal):
    records = usable_snapshots(snapshots, signal)
    if not records:
        return np.nan, np.nan
    current = records[-1]
    assets = _number(current.get("assets"))
    gpa = _ratio(current.get("gross_profit"), assets)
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
        if len(candidates) == 1:
            assets_year_ago = candidates.iloc[0]
    accr = np.nan
    if assets > 0 and assets_year_ago > 0:
        accruals = _number(current.get("net_income")) - _number(current.get("operating_cash_flow"))
        accr = -_ratio(accruals, (assets + assets_year_ago) / 2)
    return gpa, accr


# ======================================================================================= fees and reports
class TenBasisPoints(FeeModel):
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
class Round11(QCAlgorithm):

    def initialize(self):
        start = self.get_parameter("start", DEFAULT_START)
        end = self.get_parameter("end", DEFAULT_END)
        self.cfg = parse_variant(self.get_parameter("v", ""))
        self.label = self.get_parameter("label", "")
        self.window = (start, end)
        self.set_start_date(*map(int, start.split("-")))
        self.set_end_date(*map(int, end.split("-")))
        self.set_cash(START_CASH)
        self.settings.daily_precise_end_time = True
        self.set_security_initializer(FeeInitializer(
            self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices)))
        self.universe_settings.resolution = Resolution.DAILY
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.securities[self.bil].set_leverage(4.0)    # T-bills need little margin; targets stay <= 99% long
        self.etfs = {}
        if self.cfg["hedge"] == "etf":
            for code, ticker in SECTOR_ETF.items():
                self.etfs[ticker] = self.add_equity(ticker, Resolution.DAILY).symbol
        self.etf_set = set(self.etfs.values())
        if self.cfg["uni"] == "top500":
            self.add_universe(self.select_top500)
        else:
            self.add_universe(self.universe.etf(self.spy, self.universe_settings, self.select_sp500))
        self.set_benchmark(self.spy)
        self.schedule.on(self.date_rules.every_day(self.spy),
                         self.time_rules.after_market_open(self.spy, 30), self.trade_at_10am)

        self.members = []
        self.book = {}                 # long stock book, weights sum to <= 1
        self.hedge = {}                # hedge legs, weights relative to the stock book (negative = short)
        self.names = []
        self.code_of = {}              # long name -> Morningstar sector code
        self.junk = {}                 # junk basket weights (sum 1), from the monthly build
        self.scale = 1.0
        self.panic = False
        self.rebalance_due = False
        self.last_session = None
        self.month_first, self.sessions_into_month, self.catch_up = None, 0, False
        self.snapshots = {}
        self.ml_rows = []              # (signal, symbol, feature dict)
        self.ml_prev = None            # (signal, {symbol: close at signal})
        self.ml_data = []              # (features DataFrame, target Series) per past month
        self.ml_used = 0
        self.nav, self.exposure, self.short_exp, self.panic_days = {}, {}, {}, {}
        self.first_book, self.builds, self.rejected = None, 0, 0
        self.borrow_paid = 0.0
        self.records = []              # monthly book records for the payload
        self.spy_cache = (None, None)
        self.panic_streak, self.panic_seen = 0, None
        self.regime = self.cfg["regime"] == "on"
        self.support_down, self.support_frac, self.support_n = False, None, 0
        self.support_days = {}

    # ---------------------------------------------------------------------------------------- universe
    def select_sp500(self, constituents):
        self.members = [c.symbol for c in constituents]
        return self.members

    def select_top500(self, fundamentals):
        picked = [f for f in fundamentals if f.has_fundamental_data and f.price > 5 and f.dollar_volume > 0]
        picked = sorted(picked, key=lambda f: f.dollar_volume, reverse=True)[:500]
        self.members = [f.symbol for f in picked]
        return self.members

    # ------------------------------------------------------------------------------------ daily driver
    def trade_at_10am(self):
        today = self.time.date()
        if self.last_session is not None:
            self.record_close(self.last_session)
        self.charge_borrow()
        new_month = self.last_session is None or (today.year, today.month) != (
            self.last_session.year, self.last_session.month)
        self.last_session = today

        if new_month:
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

        panic = self.panic_state()
        self.panic_days[today] = int(panic)
        self.support_days[today] = int(self.support_down)
        hedge_changed = panic != self.panic
        self.panic = panic
        if self.rebalance_due or hedge_changed:
            self.hedge = self.make_hedge()

        wanted = self.volatility_cap()
        if wanted is None:
            return
        if self.rebalance_due or hedge_changed or abs(wanted - self.scale) > REBALANCE_BAND:
            self.scale = wanted
            self.place_orders()
            self.rebalance_due = False

    # ------------------------------------------------------------------------------------ panic state
    def spy_closes(self):
        today = self.time.date()
        if self.spy_cache[0] != today:
            h = self.history([self.spy], 260, Resolution.DAILY)
            s = h["close"].unstack(0).sort_index()[self.spy] if not h.empty else pd.Series(dtype=float)
            s = s[pd.DatetimeIndex(s.index).date < today]
            self.spy_cache = (today, s)
        return self.spy_cache[1]

    def panic_state(self):
        if not self.regime and self.cfg["hedge"] in ("none", "junk"):
            return False
        today = self.time.date()
        if self.panic_seen == today:          # count each session once
            return self.panic
        self.panic_seen = today
        s = self.spy_closes()
        if len(s) < max(self.cfg["ptr"], VOL_DAYS + 1):
            return False
        trend = float(s.iloc[-self.cfg["ptr"]:].mean())
        vol = float(s.pct_change().iloc[-VOL_DAYS:].std(ddof=1) * np.sqrt(252))
        raw = bool(s.iloc[-1] < trend and vol > self.cfg["pvol"])
        self.panic_streak = self.panic_streak + 1 if raw else 0
        return self.panic_streak >= self.cfg["pd"]

    # ------------------------------------------------------------------------------------ hedges (Track B)
    def beta_to_spy(self, weights):
        syms = [s for s in weights]
        h = self.past_history(syms + [self.spy], BETA_DAYS + 1)
        if h.empty:
            return 1.0
        p = h["close"].unstack(0).sort_index().ffill()
        if self.spy not in p.columns:
            return 1.0
        r = p.pct_change(fill_method=None).iloc[1:].fillna(0.0)
        cols = [s for s in syms if s in r.columns]
        if not cols:
            return 1.0
        w = np.array([weights[s] for s in cols])
        if w.sum() == 0:
            return 1.0
        book = r[cols].to_numpy() @ (w / w.sum())
        m = r[self.spy].to_numpy()
        var = float(np.var(m, ddof=1))
        return float(np.clip(np.cov(book, m, ddof=1)[0, 1] / var, 0.2, 2.5)) if var > 0 else 1.0

    def make_hedge(self):
        kind, hr = self.cfg["hedge"], self.cfg["hr"]
        long_sum = sum(self.book.values())
        if self.regime:
            # Hedge only a bust: the crowd panics AND its earnings support is breaking.
            if not (self.panic and self.support_down):
                return {}
            kind = self.cfg["rhedge"]
        if kind == "none" or long_sum <= 0:
            return {}
        if kind == "junk":
            return {s: -self.cfg["short"] * w * long_sum for s, w in self.junk.items()}
        if kind == "junk2":
            size = self.cfg["short2"] if self.panic else self.cfg["short"]
            return {s: -size * w * long_sum for s, w in self.junk.items()}
        if not self.panic:
            return {}
        if kind == "spy":
            return {self.spy: -hr * self.beta_to_spy(self.book) * long_sum}
        if kind == "etf":
            out = {}
            for s, w in self.book.items():
                code = self.code_of.get(s)
                ticker = SECTOR_ETF.get(code)
                if ticker == "XLC" and self.time.date() < XLC_START:
                    ticker = "XLK"
                if ticker in self.etfs:
                    sym = self.etfs[ticker]
                    out[sym] = out.get(sym, 0.0) - hr * w
            return out
        if kind == "junkp" and self.junk:
            b_long = self.beta_to_spy(self.book)
            b_junk = float(np.clip(self.beta_to_spy(self.junk), 0.5, 2.0))
            size = hr * b_long / b_junk * long_sum
            return {s: -size * w for s, w in self.junk.items()}
        return {}

    def charge_borrow(self):
        short = 0.0
        for kv in self.portfolio:
            h = kv.value
            if h.quantity < 0:
                rate = BORROW_ETF if (kv.key in self.etf_set or kv.key == self.spy) else BORROW_STOCK
                short += abs(float(h.holdings_value)) * rate / 252
        if short > 0:
            try:
                self.portfolio.cash_book["USD"].add_amount(-short)
                self.borrow_paid += short
            except Exception:
                pass

    # ---------------------------------------------------- Layer 1: selection
    def build_book(self, signal_before=None):
        candidates = [s for s in self.members if s not in (self.spy, self.bil) and s not in self.etf_set]
        if not candidates:
            return False
        extra = 0 if signal_before is None else self.sessions_into_month
        history = self.past_history(candidates, PRICE_BARS + extra)
        if history.empty:
            return False
        close = rows_before(history["close"].unstack(0).sort_index(), signal_before)
        volume = history["volume"].unstack(0).reindex_like(close)
        enough = close.count() >= MIN_PRICE_BARS
        dvol = close * volume
        dollar_volume = dvol.iloc[-DOLLAR_VOLUME_DAYS:].mean()[enough].dropna().sort_values(ascending=False)
        dollar_volume = dollar_volume[np.isfinite(dollar_volume) & (dollar_volume > 0)]
        ranked = one_per_company(list(dollar_volume.index))
        if not ranked:
            return False
        signal_time = pd.Timestamp(close.index[-1]).tz_localize(None)
        returns = close.ffill().pct_change(fill_method=None).iloc[1:]

        if self.cfg["sel"] == "clu":
            groups, shares, stocks_of, names = self.theme_groups(ranked, dollar_volume, returns, signal_time)
        else:
            groups, shares, stocks_of, names = self.sector_groups(ranked, dollar_volume, returns, signal_time)
        if not shares:
            return False
        slots = sector_slots(shares, {g: len(stocks_of[g]) for g in shares})
        pools = {g: stocks_of[g][:pool_size(slots[g])] for g in shares}

        in_a_pool = set(s for pool in pools.values() for s in pool)
        need_quality = set(in_a_pool)
        crowd = ranked[:CROWD]
        junk_wanted = self.cfg["hedge"] in ("junk", "junkp", "junk2") or (self.regime and self.cfg["rhedge"] == "junkp")
        if junk_wanted or self.regime:
            need_quality |= set(crowd)
        snapshots = self.load_snapshots([s for s in ranked if s in need_quality], signal_time)
        quality = {s: quality_factors(snapshots[s], signal_time) for s in snapshots}
        size_mode = self.cfg["size"]
        if self.regime:
            # Support axis: share of the crowd whose trailing-12-month net income fell from a year earlier.
            changes = [support_change(snapshots[s], signal_time, self.cfg["sup"]) for s in crowd if s in snapshots]
            changes = [c for c in changes if c is not None]
            self.support_n = len(changes)
            if len(changes) >= 30:
                self.support_frac = float(np.mean([c < 0 for c in changes]))
                self.support_down = self.support_frac > 0.5
            if self.cfg["rsize"] == "switch":
                size_mode = "mix" if self.support_down else "dv"

        # ML ranking model: learn from last month's pool, then score this month's pool.
        model = None
        if self.cfg["rank"] == "ml":
            feats = self.ml_features(list(in_a_pool), close, dvol, dollar_volume, returns, quality)
            self.ml_learn(close, signal_time)
            model = self.ml_model()
            self.ml_prev = (signal_time, feats, {s: float(close[s].dropna().iloc[-1]) for s in feats.index})

        book, picks_all = {}, []
        for g in sorted(shares):
            pool = pools[g]
            if model is not None:
                f = rank_frame(feats.loc[[s for s in pool if s in feats.index], ML_FEATURES])
                pred = pd.Series(f.to_numpy() @ model, index=f.index)
                order = sorted(pool, key=lambda s: -float(pred.get(s, 0.0)))
                self.ml_used += 1
            else:
                factors = pd.DataFrame({"dv": [float(dollar_volume[s]) for s in pool],
                                        "gpa": [quality.get(s, (np.nan, np.nan))[0] for s in pool],
                                        "accr": [quality.get(s, (np.nan, np.nan))[1] for s in pool]}, index=pool)
                scores = factors.replace([np.inf, -np.inf], np.nan).rank(method="average", pct=True).fillna(0.5)
                composite = pd.Series(0.0, index=pool)
                for factor, weight in SCORE_WEIGHTS.items():
                    composite = composite + scores[factor] * weight
                order = sorted(pool, key=lambda s: -float(composite[s]))
            picks = keep_with_buffer(order, self.names, slots[g], KEEP_MULTIPLE * slots[g])
            picks_all += picks
            inside = capped_weights([float(dollar_volume[s]) for s in picks], min(1.0, MAX_WEIGHT / shares[g]))
            for symbol, weight in zip(picks, inside):
                book[symbol] = float(shares[g] * weight)

        if size_mode in ("hrp", "mix") and len(picks_all) > 1:
            r = returns[picks_all].iloc[-252:].fillna(0.0)
            h = hrp_weights(r)
            if size_mode == "mix":
                d = np.array([book[s] for s in picks_all])
                h = np.sqrt(np.clip(h / h.sum(), 0, None) * np.clip(d / d.sum(), 0, None))
            w = capped_weights(h, MAX_WEIGHT)
            book = {s: float(x) for s, x in zip(picks_all, w)}

        # Junk basket: the least supported names among the crowd (not held long).
        if junk_wanted:
            # Quality is ranked against sector peers; banks and REITs are left out (no gross profit).
            crowd_sector = self.sector_labels(crowd, signal_time)
            q = pd.DataFrame({s: quality.get(s, (np.nan, np.nan)) for s in crowd
                              if s not in book and crowd_sector.get(s, 0) not in (0, 103, 104)},
                             index=["gpa", "accr"]).T
            q = q.replace([np.inf, -np.inf], np.nan)
            q = q[q.notna().any(axis=1)]
            q["sec"] = [crowd_sector[s] for s in q.index]
            score = q.groupby("sec")[["gpa", "accr"]].rank(pct=True).mean(axis=1)
            worst = list(score.sort_values().index[:JUNK_NAMES])
            jw = capped_weights([float(dollar_volume[s]) for s in worst], MAX_WEIGHT)
            self.junk = {s: float(x) for s, x in zip(worst, jw)}

        labels = self.sector_labels(list(book), signal_time)
        self.code_of = labels
        self.book, self.names = book, list(book)
        self.builds += 1
        self.first_book = self.first_book or self.time.date()
        self.records.append({"d": str(self.time.date()), "g": {str(g): [names.get(g, str(g)), round(shares[g], 4), slots[g]] for g in shares},
                             "b": {s.value: round(w, 4) for s, w in book.items()},
                             "sec": {s.value: int(labels.get(s, 0)) for s in book},
                             "j": [s.value for s in self.junk] if self.junk else [],
                             "sup": None if self.support_frac is None else round(self.support_frac, 3),
                             "sn": self.support_n, "sd": int(self.support_down), "sz": size_mode})
        return True

    def sector_groups(self, ranked, dollar_volume, returns, signal_time):
        sector = self.sector_labels(list(dollar_volume.index), signal_time)
        sector = {s: c for s, c in sector.items() if c in SECTORS}
        vol_sum = {}
        for symbol in dollar_volume.index:
            code = sector.get(symbol, 0)
            vol_sum[code] = vol_sum.get(code, 0.0) + float(dollar_volume[symbol])
        stocks_of = {code: [s for s in ranked if sector.get(s, 0) == code] for code in SECTORS}
        held = [code for code in SECTORS if stocks_of[code] and vol_sum.get(code, 0.0) > 0]
        shares = self.budget(held, {c: vol_sum[c] for c in held}, stocks_of, returns)
        return sector, shares, stocks_of, {c: SECTORS[c] for c in SECTORS}

    def theme_groups(self, ranked, dollar_volume, returns, signal_time):
        crowd = [s for s in ranked[:CROWD] if returns[s].iloc[-252:].notna().sum() >= 240]
        r = returns[crowd].iloc[-252:].fillna(0.0)
        theme = correlation_clusters(r, self.cfg["k"])
        stocks_of = {}
        for s in crowd:
            stocks_of.setdefault(theme[s], []).append(s)
        vol_sum = {g: float(sum(dollar_volume[s] for s in m)) for g, m in stocks_of.items()}
        shares = self.budget(list(stocks_of), vol_sum, stocks_of, returns)
        # Name each theme by the most common Morningstar sector of its members (for the record only).
        labels = self.sector_labels(crowd, signal_time, all_sectors=True)
        names = {}
        for g, m in stocks_of.items():
            codes = pd.Series([labels.get(s, 0) for s in m]).value_counts()
            top = int(codes.index[0])
            names[g] = "%s(%d)" % (ALL_SECTORS.get(top, "?")[:10], len(m))
        return theme, shares, stocks_of, names

    def budget(self, groups, vol_sum, stocks_of, returns):
        total = sum(vol_sum[g] for g in groups)
        if not groups or total <= 0:
            return {}
        dv_share = {g: vol_sum[g] / total for g in groups}
        if self.cfg["bud"] == "dv":
            return dv_share
        iv = {}
        for g in groups:
            m = [s for s in stocks_of[g] if s in returns.columns][:20]
            basket = returns[m].iloc[-252:].fillna(0.0).mean(axis=1)
            sd = float(basket.std(ddof=1))
            iv[g] = 1.0 / sd if sd > 0 else 0.0
        tot_iv = sum(iv.values())
        iv_share = {g: iv[g] / tot_iv for g in groups} if tot_iv > 0 else dv_share
        if self.cfg["bud"] == "rp":
            return iv_share
        mix = {g: np.sqrt(dv_share[g] * iv_share[g]) for g in groups}
        tot = sum(mix.values())
        return {g: mix[g] / tot for g in groups}

    # ---------------------------------------------------------------------------- ML ranking (A5)
    def ml_features(self, pool, close, dvol, dollar_volume, returns, quality):
        spy = self.spy_closes()
        spy_r = spy.pct_change().iloc[-252:]
        rows = {}
        for s in pool:
            c = close[s].dropna()
            if len(c) < 253:
                continue
            r = returns[s].iloc[-252:]
            aligned = pd.concat([r.reset_index(drop=True), spy_r.reset_index(drop=True)], axis=1).dropna()
            beta = np.nan
            if len(aligned) > 100:
                v = float(np.var(aligned.iloc[:, 1], ddof=1))
                beta = float(np.cov(aligned.iloc[:, 0], aligned.iloc[:, 1], ddof=1)[0, 1] / v) if v > 0 else np.nan
            d = dvol[s]
            rows[s] = {"dv": float(dollar_volume.get(s, np.nan)),
                       "shock": float(np.log(d.iloc[-21:].mean() / d.iloc[-63:].mean())) if d.iloc[-63:].mean() > 0 else np.nan,
                       "mom": float(c.iloc[-22] / c.iloc[-253] - 1),
                       "rev": float(c.iloc[-1] / c.iloc[-22] - 1),
                       "vol": float(r.iloc[-63:].std(ddof=1)),
                       "beta": beta,
                       "gpa": quality.get(s, (np.nan, np.nan))[0],
                       "accr": quality.get(s, (np.nan, np.nan))[1]}
        return pd.DataFrame(rows).T

    def ml_learn(self, close, signal_time):
        if self.ml_prev is None:
            return
        _, feats, px = self.ml_prev
        target = {}
        for s, p0 in px.items():
            if s in close.columns:
                c = close[s].dropna()
                if len(c) and p0 > 0:
                    target[s] = float(c.iloc[-1] / p0 - 1)
        if len(target) < 10:
            return
        y = pd.Series(target).rank(pct=True) - 0.5
        x = rank_frame(feats.loc[y.index, ML_FEATURES])
        self.ml_data.append((x, y))

    def ml_model(self):
        if len(self.ml_data) < ML_MIN_MONTHS:
            return None
        x = pd.concat([d[0] for d in self.ml_data]).to_numpy()
        y = pd.concat([d[1] for d in self.ml_data]).to_numpy()
        beta, _, _ = ridge_fit(x, y, ML_RIDGE * len(self.ml_data))
        self.ml_last_coef = [round(float(b), 4) for b in beta]
        return beta

    # ---------------------------------------------------------------------------- data helpers
    def sector_labels(self, symbols, signal, all_sectors=False):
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
            if code in ALL_SECTORS:
                labels[symbol] = code
        return labels

    def load_snapshots(self, symbols, signal):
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
        history = self.history(symbols, bars, Resolution.DAILY)
        if not history.empty:
            if max(pd.DatetimeIndex(history.index.get_level_values(-1)).date) >= self.time.date():
                raise RuntimeError("Signal history includes the execution session")
        return history

    # -------------------------------------------------------------------------- Layer 2: volatility cap
    def volatility_cap(self):
        net = dict(self.book)
        for s, w in self.hedge.items():
            net[s] = net.get(s, 0.0) + w
        if self.cfg["cap"] == "off":
            return 1.0
        bars = 253 if self.cfg["cap"] in ("har", "harmax") else VOL_DAYS + 1
        history = self.past_history(list(net), bars)
        if history.empty:
            return None
        prices = history["close"].unstack(0).sort_index()
        if len(prices) < VOL_DAYS + 1 or any(s not in prices.columns for s in self.book):
            return None
        returns = prices.ffill().pct_change(fill_method=None).iloc[1:].fillna(0.0)
        weights = np.array([net.get(s, 0.0) for s in returns.columns])
        book_r = returns.to_numpy() @ weights
        vol = float(book_r[-VOL_DAYS:].std(ddof=1) * np.sqrt(252))
        if self.cfg["cap"] in ("har", "harmax"):
            forecast = har_forecast(book_r)
            if forecast is not None and np.isfinite(forecast):
                # harmax: the more cautious of the forecast and the last 21 days (the model may only add caution)
                vol = max(vol, forecast) if self.cfg["cap"] == "harmax" else forecast
        return 1.0 if vol <= 0 else min(1.0, VOL_TARGET / vol)

    # ---------------------------------------------------------------------------------------- orders
    def place_orders(self):
        nav = float(self.portfolio.total_portfolio_value)
        targets = {s: float(w * self.scale) for s, w in self.book.items()}
        short_total = -sum(w for w in self.hedge.values()) * self.scale
        shrink = min(1.0, MAX_SHORT / short_total) if short_total > 0 else 1.0
        for s, w in self.hedge.items():
            targets[s] = targets.get(s, 0.0) + float(w * self.scale * shrink)
        long_sum = sum(max(0.0, v) for s, v in targets.items())
        short_sum = sum(-min(0.0, v) for s, v in targets.items())
        if self.securities[self.bil].price > 0 and self.securities[self.bil].is_tradable:
            # Short proceeds stay in cash (margin); only the rest of the money goes to T-bills.
            targets[self.bil] = max(0.0, INVESTED - long_sum - short_sum)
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
        for shares, symbol in sorted(orders, key=lambda x: x[0]):
            self.market_on_close_order(symbol, shares)

    def on_order_event(self, event):
        if event.status == OrderStatus.INVALID:
            self.rejected += 1
            if self.rejected <= 20:
                self.log("ORDER REJECTED " + str(event))

    # ---------------------------------------------------------------------------------------- report
    def record_close(self, session):
        nav = float(self.portfolio.total_portfolio_value)
        longs = sum(float(kv.value.holdings_value) for kv in self.portfolio
                    if kv.value.quantity > 0 and kv.key != self.bil)
        shorts = sum(-float(kv.value.holdings_value) for kv in self.portfolio if kv.value.quantity < 0)
        self.nav[session] = nav
        self.exposure[session] = longs / nav if nav > 0 else 0.0
        self.short_exp[session] = shorts / nav if nav > 0 else 0.0

    def benchmark_returns(self, symbol, dates):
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
        rf = self.benchmark_returns(self.bil, dates)
        spy_r = self.benchmark_returns(self.spy, dates)
        out = dict(label=self.label, v=self.cfg, start=self.window[0], end=self.window[1],
                   days=len(dates), end_value=round(float(nav[-1]), 2), **performance(returns, rf),
                   avg_stock_exposure=float(np.mean([self.exposure[d] for d in dates])),
                   avg_short_exposure=float(np.mean([self.short_exp[d] for d in dates])),
                   panic_share=float(np.mean([self.panic_days.get(d, 0) for d in dates])),
                   support_down_share=float(np.mean([self.support_days.get(d, 0) for d in dates])),
                   bust_share=float(np.mean([self.panic_days.get(d, 0) * self.support_days.get(d, 0) for d in dates])),
                   fees=float(self.portfolio.total_fees), borrow=float(self.borrow_paid),
                   first_book=str(self.first_book), monthly_builds=self.builds, rejected_orders=self.rejected,
                   ml_months=self.ml_used, ml_coef=getattr(self, "ml_last_coef", None))
        spy = performance(spy_r, rf)
        out["spy"] = {k: round(spy[k], 6) for k in ("total_return", "cagr", "sharpe", "max_dd")}
        summary = {k: (round(v, 6) if isinstance(v, float) else v) for k, v in out.items()}
        self.log("SUMMARY " + json.dumps(summary, separators=(",", ":"), default=str))
        payload = dict(summary=summary, dates=[str(d) for d in dates],
                       r=[round(float(x), 7) for x in returns], rf=[round(float(x), 7) for x in rf],
                       spy=[round(float(x), 7) for x in spy_r],
                       el=[round(self.exposure[d], 4) for d in dates], es=[round(self.short_exp[d], 4) for d in dates],
                       p=[self.panic_days.get(d, 0) for d in dates], sd=[self.support_days.get(d, 0) for d in dates],
                       books=self.records)
        text = json.dumps(payload, separators=(",", ":"), default=str)
        blob = base64.b64encode(gzip.compress(text.encode())).decode()
        size = 3000
        parts = [blob[i:i + size] for i in range(0, len(blob), size)]
        self.log("R11M|%d|%d" % (len(parts), len(blob)))
        for i, part in enumerate(parts):
            self.log("R11P|%04d|%s" % (i, part))
        for key in ("total_return", "sharpe", "max_dd", "cagr"):
            self.set_runtime_statistic(key, "%.4f" % out[key])
