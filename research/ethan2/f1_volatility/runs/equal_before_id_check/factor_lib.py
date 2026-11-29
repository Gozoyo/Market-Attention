"""Point-in-time factor library, version 2; caller Symbol objects are preserved.

The caller must supply eps_basis_id, eps_to_common_basis and eps_basis_known_at
for every quarterly EPS observation used by SUE. Missing evidence yields NaN.
QC's documented EPS/share-count fields do not establish their restatement basis.
The collector therefore leaves SUE missing; it never invents adjustment evidence.
"""

from collections import OrderedDict
from datetime import date, datetime
import numpy as np
import pandas as pd


CUTOFF = date(2026, 11, 12)


def _spec(source, sample, direction, needs, url=""):
    return dict(source=f"{source}; sample {sample}. {url}".strip(),
                sample=sample, direction=direction, needs=needs)


FACTORS = OrderedDict([
    ("dv", _spec("Version 4.1, r6_mom.py", "IS 2015-2019", 1, ["close63", "volume63"])),
    ("mcap", _spec("Fama-French (1992), size attribution, large-cap orientation requested",
                   "1963-1990", 1, ["market_cap"], "https://doi.org/10.1111/j.1540-6261.1992.tb04398.x")),
    ("gpa", _spec("Novy-Marx (2013), The Other Side of Value", "1963-07..2010-12", 1,
                  ["gross_profit_ttm", "assets"], "https://doi.org/10.1016/j.jfineco.2013.01.003")),
    ("op", _spec("Fama-French (2015), operating profitability; operating-income fallback",
                 "1963-07..2013-12", 1, ["revenue_ttm", "cogs_ttm", "sga_ttm", "interest_ttm", "book_equity"],
                 "https://doi.org/10.1016/j.jfineco.2014.10.010")),
    ("accr", _spec("Sloan (1996), requested cash-flow implementation", "1962-1991", -1,
                   ["net_income_ttm", "ocf_ttm", "assets", "assets_year_ago"], "https://www.jstor.org/stable/248290")),
    ("lev", _spec("Asness, Frazzini and Pedersen (2019), Quality Minus Junk, debt/assets proxy",
                  "US 1957-06..2016-12; global 1989-06..2016-12", -1, ["debt", "assets"],
                  "https://doi.org/10.1007/s11142-018-9470-2")),
    ("evol", _spec("Asness, Frazzini and Pedersen (2019), safety; requested 8-quarter ROE volatility",
                   "US 1957-06..2016-12; global 1989-06..2016-12", -1, ["roe_q_8_quarters"],
                   "https://doi.org/10.1007/s11142-018-9470-2")),
    ("ag", _spec("Cooper, Gulen and Schill (2008), Asset Growth", "1968-07..2003-06", -1,
                 ["assets", "assets_year_ago"], "https://doi.org/10.1111/j.1540-6261.2008.01370.x")),
    ("bm", _spec("Lakonishok, Shleifer and Vishny (1994), value family", "1963-04..1990-04", 1,
                 ["book_equity", "market_cap"], "https://doi.org/10.1111/j.1540-6261.1994.tb04772.x")),
    ("ep", _spec("Lakonishok, Shleifer and Vishny (1994), value family", "1963-04..1990-04", 1,
                 ["eps_ttm", "raw_price"], "https://doi.org/10.1111/j.1540-6261.1994.tb04772.x")),
    ("fcfp", _spec("Lakonishok, Shleifer and Vishny (1994), value family; requested free-cash-flow proxy",
                   "1963-04..1990-04", 1, ["fcf_ttm", "market_cap"], "https://doi.org/10.1111/j.1540-6261.1994.tb04772.x")),
    ("mom", _spec("Jegadeesh-Titman (1993), requested 252/21-session 12-1 implementation",
                  "1965-01..1989-12", 1, ["close253"], "https://doi.org/10.1111/j.1540-6261.1993.tb04702.x")),
    ("hi52", _spec("George-Hwang (2004), requested high-close implementation", "1963-07..2001-12", 1,
                   ["close252"], "https://doi.org/10.1111/j.1540-6261.2004.00695.x")),
    ("lowvol", _spec("Ang, Hodrick, Xing and Zhang (2006); requested 252-day total-volatility proxy",
                     "1963-07..2000-12", -1, ["close253"], "https://doi.org/10.1111/j.1540-6261.2006.00836.x")),
    ("lowbeta", _spec("Frazzini-Pedersen (2014), 0.6 beta + 0.4; requested 252-day OLS/SPY proxy",
                      "US 1926-01..2012-03; global 1984-01..2012-03", -1, ["close253", "spy_close253"],
                      "https://doi.org/10.1016/j.jfineco.2013.10.005")),
    ("shy", _spec("Boudoukh, Michaely, Richardson and Roberts (2007), net payout yield; dividend-only fallback",
                  "1926-2003", 1, ["dividends_ttm", "net_buybacks_ttm", "market_cap"],
                  "https://doi.org/10.1111/j.1540-6261.2007.01226.x")),
    ("sue", _spec("Bernard-Thomas (1989), seasonal EPS surprise; requested 8-difference standardization",
                  "1974-1986", 1, ["eps_q_12_quarters", "eps_period", "eps_file", "eps_basis_id", "eps_to_common_basis", "eps_basis_known_at"], "https://doi.org/10.2307/2491062")),
    ("rev21", _spec("Jegadeesh (1990), requested 21-session reversal control", "1934-1987", -1,
                    ["close22"], "https://doi.org/10.1111/j.1540-6261.1990.tb05110.x")),
])

# Paths are relative to a QC Fundamental object. Period names are explicit.
FIELD_MAP = {
    "market_cap": "market_cap",
    "raw_price": "price",
    "assets": "financial_statements.balance_sheet.total_assets",
    "book_equity": "financial_statements.balance_sheet.common_stock_equity",
    "debt": "financial_statements.balance_sheet.total_debt",
    "gross_profit_ttm": "financial_statements.income_statement.gross_profit",
    "revenue_ttm": "financial_statements.income_statement.total_revenue",
    "cogs_ttm": "financial_statements.income_statement.cost_of_revenue",
    "sga_ttm": "financial_statements.income_statement.selling_general_and_administration",
    "interest_ttm": "financial_statements.income_statement.interest_expense",
    "operating_income_ttm": "financial_statements.income_statement.operating_income",
    "net_income_ttm": "financial_statements.income_statement.net_income",
    "ocf_ttm": "financial_statements.cash_flow_statement.operating_cash_flow",
    "fcf_ttm": "financial_statements.cash_flow_statement.free_cash_flow",
    "dividends_ttm": "financial_statements.cash_flow_statement.cash_dividends_paid",
    "repurchases_ttm": "financial_statements.cash_flow_statement.repurchase_of_capital_stock",
    "issuance_ttm": "financial_statements.cash_flow_statement.issuance_of_capital_stock",
    "net_issuance_ttm": "financial_statements.cash_flow_statement.net_common_stock_issuance",
    "eps_ttm": "earning_reports.basic_eps",
}


def _get(obj, path):
    try:
        for name in path.split("."):
            obj = obj.get(name) if isinstance(obj, dict) else getattr(obj, name)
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
        result = pd.Timestamp(value)
        if pd.isna(result) or result.year < 1900:
            return None
        return result.tz_localize(None) if result.tzinfo else result
    except (TypeError, ValueError, OverflowError):
        return None


def _period(obj, name):
    # HasValue tests the default period, which may differ from the requested one.
    code = {"three_months": "3M", "twelve_months": "12M"}[name]
    check = _get(obj, "has_period_value")
    if callable(check):
        try:
            if not check(code):
                return None
        except (ValueError, TypeError, AttributeError):
            return None
    return _get(obj, name)


def _report_dates(fundamental, group, period):
    group_paths = {
        "bs": ("financial_statements.balance_sheet", "bs_file_date"),
        "inc": ("financial_statements.income_statement", "is_file_date"),
        "cf": ("financial_statements.cash_flow_statement", "cf_file_date"),
        "eps": ("earning_reports", "file_date"),
    }
    path, file_name = group_paths[group]
    ending = _stamp(_period(_get(fundamental, path + ".period_ending_date"), period))
    filed = _stamp(_period(_get(fundamental, path + "." + file_name), period))
    if group != "eps":
        ending = ending or _stamp(_period(_get(fundamental, "financial_statements.period_ending_date"), period))
        filed = filed or _stamp(_period(_get(fundamental, "financial_statements.file_date"), period))
    return ending, filed


def fundamental_snapshot(fundamental, signal_date):
    """Freeze QC time-dependent properties into a scalar, dated monthly record.

    Pass a historical Fundamental from history[Fundamental]. Record EndTime must
    have arrived by signal_date. Missing fields remain NaN. Quarterly fields need
    both a period end and a public filing date, and use ThreeMonths exclusively.
    """
    signal = _stamp(signal_date)
    if signal is None or signal.date() > CUTOFF:
        raise ValueError("Invalid fundamental signal date")
    available = _stamp(_get(fundamental, "end_time"))
    if available is None or available > signal:
        return {}
    result = dict(as_of=signal, available_at=available)
    company = _get(fundamental, "company_reference.company_id")
    cik = _get(fundamental, "company_reference.cik")
    result["issuer_id"] = str(company or cik or "").strip() or None
    if not _get(fundamental, "has_fundamental_data"):
        return result
    dates = {(g, p): _report_dates(fundamental, g, p)
             for g in ("bs", "inc", "cf", "eps") for p in ("three_months", "twelve_months")}

    def read(path, group, period):
        ending, filed = dates[group, period]
        # Do not accept undated statements or dates beyond this data record.
        if ending is None or filed is None or not (ending <= filed <= available <= signal):
            return np.nan
        return _number(_period(_get(fundamental, path), period))

    for key, path in FIELD_MAP.items():
        if key in ("market_cap", "raw_price"):
            result[key] = _number(_get(fundamental, path))
            continue
        group = "eps" if key == "eps_ttm" else ("cf" if ".cash_flow_statement." in path else "inc")
        if key in ("assets", "book_equity", "debt"):
            period = "three_months"
            value = read(path, "bs", period)
            if not np.isfinite(value) or (key == "assets" and value <= 0):
                period = "twelve_months"
                value = read(path, "bs", period)
            result[key] = value
            if key == "assets":
                result["bs_period"], result["bs_file"] = dates["bs", period]
        else:
            result[key] = read(path, group, "twelve_months")
    eps_end, eps_file = dates["eps", "three_months"]
    result.update(eps_period=eps_end, eps_file=eps_file)
    result["eps_q"] = read(FIELD_MAP["eps_ttm"], "eps", "three_months")
    inc_end, inc_file = dates["inc", "three_months"]
    bs_end, bs_file = dates["bs", "three_months"]
    result.update(roe_period=inc_end, roe_file=max(inc_file, bs_file) if inc_file and bs_file else None)
    net_q = read(FIELD_MAP["net_income_ttm"], "inc", "three_months")
    equity_q = read(FIELD_MAP["book_equity"], "bs", "three_months")
    result["roe_q"] = _ratio(net_q, equity_q) if inc_end and inc_end == bs_end else np.nan
    # Cash outflows can have either vendor sign convention. Net issuance is signed.
    dividends = result["dividends_ttm"]
    result["dividends_ttm"] = abs(dividends) if np.isfinite(dividends) else np.nan
    buy, sell, net = (result[k] for k in ("repurchases_ttm", "issuance_ttm", "net_issuance_ttm"))
    result["net_buybacks_ttm"] = abs(buy) - abs(sell) if np.isfinite([buy, sell]).all() else -net
    result["op_fallback"] = not np.isfinite([result[k] for k in ("revenue_ttm", "cogs_ttm", "sga_ttm", "interest_ttm")]).all()
    result["shy_dividend_only"] = not np.isfinite(result["net_buybacks_ttm"])
    return result


def _ratio(numerator, denominator):
    numerator, denominator = _number(numerator), _number(denominator)
    return numerator / denominator if np.isfinite(numerator) and denominator > 0 else np.nan


def _records(entry, signal):
    if not isinstance(entry, dict):
        return []
    history = entry.get("history", [])
    if isinstance(history, dict):
        history = list(history.values())
    candidates = list(history or []) + [entry.get("current", entry)]
    records = []
    for record in candidates:
        if not isinstance(record, dict):
            continue
        stamp = _stamp(record.get("as_of"))
        available = _stamp(record.get("available_at", stamp))
        report_dates = [_stamp(record.get(key)) for key in ("bs_file", "bs_period", "eps_file", "eps_period", "roe_file", "roe_period")]
        future_report = any(value is not None and (stamp is None or available is None or value > min(stamp, available)) for value in report_dates)
        if stamp is not None and available is not None and max(stamp, available) <= signal and not future_report:
            records.append(record)
    return sorted(records, key=lambda record: _stamp(record["as_of"]))


def _quarters(records, field, prefix, signal):
    distinct = {}
    for record in records:
        period = _stamp(record.get(prefix + "_period"))
        filed = _stamp(record.get(prefix + "_file"))
        if period is not None and filed is not None and period <= filed <= signal:
            # A later available observation may update an earlier observation.
            distinct[period] = _number(record.get(field))
    return pd.Series(distinct, dtype=float).sort_index()


def _verified_eps_quarters(records, signal):
    """Use only EPS converted to an explicitly verified common share basis.

    eps_to_common_basis multiplies the stored EPS. The basis identifier includes
    the currency and share/ADR unit. eps_basis_known_at is when the adjustment
    evidence was available, including any intervening splits. Do not populate
    these keys from future split events or infer splits from share issuance.
    """
    distinct = {}
    for record in records:
        period = _stamp(record.get("eps_period"))
        filed = _stamp(record.get("eps_file"))
        if period is None or filed is None or not period <= filed <= signal:
            continue
        known = _stamp(record.get("eps_basis_known_at"))
        basis = record.get("eps_basis_id")
        scale = _number(record.get("eps_to_common_basis"))
        valid = (isinstance(basis, str) and bool(basis.strip()) and
                 known is not None and known <= signal and np.isfinite(scale) and scale > 0)
        distinct[period] = (_number(record.get("eps_q")) * scale if valid else np.nan,
                            basis if valid else None)
    periods = sorted(distinct)[-12:]
    bases = [distinct[period][1] for period in periods]
    if len(periods) != 12 or any(basis is None for basis in bases) or len(set(bases)) != 1:
        return pd.Series(dtype=float)
    return pd.Series({period: distinct[period][0] for period in periods}, dtype=float)


def _consecutive(series, count):
    series = series.iloc[-count:]
    if len(series) != count or not np.isfinite(series.to_numpy()).all():
        return None
    gaps = np.diff(series.index.values).astype("timedelta64[D]").astype(int)
    if ((gaps < 60) | (gaps > 120)).any():
        return None
    return series


def _past_prices(frame, signal):
    if frame is None or frame.empty:
        return pd.DataFrame()
    frame = frame.copy()
    frame.index = pd.DatetimeIndex(frame.index)
    if frame.index.tz is not None:
        frame.index = frame.index.tz_localize(None)
    frame = frame.loc[frame.index <= signal].sort_index()
    return frame.loc[~frame.index.duplicated(keep="last")].apply(pd.to_numeric, errors="coerce")


def compute_factors(symbols, closes, volumes, fundamentals, spy_closes, signal_date):
    """Return oriented factors, with missing data as NaN.

    fundamentals[symbol] = {"current": snapshot, "history": [snapshot, ...]}.
    Snapshots use fundamental_snapshot's scalar keys and availability timestamps.
    A bare snapshot is accepted for current-only factors. A date signal includes
    that day's close. Datetime signals retain their exact time boundary.
    """
    signal = _stamp(signal_date)
    if signal is None or signal.date() > CUTOFF:
        raise ValueError("Signal date must not exceed the data cutoff")
    if isinstance(signal_date, date) and not isinstance(signal_date, (pd.Timestamp, datetime)):
        signal += pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
    names = list(dict.fromkeys(symbols))
    close = _past_prices(closes, signal).reindex(columns=names)
    volume = _past_prices(volumes, signal).reindex(index=close.index, columns=names)
    spy = spy_closes.to_frame("spy") if isinstance(spy_closes, pd.Series) else spy_closes
    spy = _past_prices(spy, signal)
    result = pd.DataFrame(np.nan, index=names, columns=list(FACTORS))
    if len(close) >= 63:
        # Preserve r6_mom.py's available-observation mean for the last 63 rows.
        result["dv"] = (close * volume).iloc[-63:].mean().where(lambda x: x > 0)
    returns = close.where(close > 0).pct_change(fill_method=None).iloc[-252:]
    for symbol in names:
        prices = close[symbol].to_numpy(dtype=float)
        valid = lambda x: len(x) > 0 and np.isfinite(x).all() and (x > 0).all()
        if len(prices) >= 253 and valid(prices[-253:-21]):
            result.loc[symbol, "mom"] = prices[-22] / prices[-253] - 1.0
        if len(prices) >= 252 and valid(prices[-252:]):
            result.loc[symbol, "hi52"] = prices[-1] / prices[-252:].max()
        if len(prices) >= 22 and valid(prices[-22:]):
            result.loc[symbol, "rev21"] = prices[-1] / prices[-22] - 1.0
        r = returns[symbol]
        if len(r) == 252 and np.isfinite(r.to_numpy()).all():
            result.loc[symbol, "lowvol"] = r.std(ddof=1)
            if not spy.empty:
                market = spy.iloc[:, 0].where(lambda x: x > 0).pct_change(fill_method=None).reindex(r.index)
                variance = market.var(ddof=1)
                if market.notna().all() and variance > 0:
                    result.loc[symbol, "lowbeta"] = 0.6 * r.cov(market) / variance + 0.4
        records = _records((fundamentals or {}).get(symbol, {}), signal)
        if not records:
            continue
        current = records[-1]
        value = lambda key: _number(current.get(key))
        assets, equity, cap = value("assets"), value("book_equity"), value("market_cap")
        result.loc[symbol, "mcap"] = cap if cap > 0 else np.nan
        result.loc[symbol, "gpa"] = _ratio(value("gross_profit_ttm"), assets)
        components = [value(k) for k in ("revenue_ttm", "cogs_ttm", "sga_ttm", "interest_ttm")]
        operating = components[0] - sum(components[1:]) if np.isfinite(components).all() else value("operating_income_ttm")
        result.loc[symbol, "op"] = _ratio(operating, equity)
        result.loc[symbol, "lev"] = _ratio(value("debt"), assets) if value("debt") >= 0 else np.nan
        result.loc[symbol, "bm"] = _ratio(equity, cap) if equity > 0 else np.nan
        # EPS and raw price share a per-share basis. Adjusted close is unsuitable here.
        result.loc[symbol, "ep"] = _ratio(value("eps_ttm"), value("raw_price"))
        result.loc[symbol, "fcfp"] = _ratio(value("fcf_ttm"), cap)
        payout = value("dividends_ttm")
        buybacks = value("net_buybacks_ttm")
        result.loc[symbol, "shy"] = _ratio(payout + (buybacks if np.isfinite(buybacks) else 0.0), cap)
        asset_history = _quarters(records, "assets", "bs", signal)
        current_period = _stamp(current.get("bs_period"))
        old_assets = np.nan
        if current_period is not None and not asset_history.empty:
            distance = abs((asset_history.index - (current_period - pd.DateOffset(years=1))).days)
            candidates = asset_history.loc[(distance <= 35) & (asset_history.index < current_period)]
            if len(candidates) == 1:
                old_assets = candidates.iloc[0]
        if assets > 0 and old_assets > 0:
            result.loc[symbol, "ag"] = assets / old_assets - 1.0
            result.loc[symbol, "accr"] = _ratio(value("net_income_ttm") - value("ocf_ttm"), (assets + old_assets) / 2)
        roe = _consecutive(_quarters(records, "roe_q", "roe", signal), 8)
        if roe is not None:
            result.loc[symbol, "evol"] = roe.std(ddof=1)
        eps = _consecutive(_verified_eps_quarters(records, signal), 12)
        if eps is not None:
            differences = eps.to_numpy()[4:] - eps.to_numpy()[:-4]
            annual_gaps = (eps.index[4:] - eps.index[:-4]).days
            deviation = differences.std(ddof=1)
            if (abs(annual_gaps - 365) <= 35).all() and deviation > 0:
                result.loc[symbol, "sue"] = differences[-1] / deviation
    for name, spec in FACTORS.items():
        result[name] *= spec["direction"]
    return result.replace([np.inf, -np.inf], np.nan)


def rank_scores(df, pool):
    """Average percentile ranks within pool. Missing observations receive 0.5."""
    values = df.reindex(list(dict.fromkeys(pool))).replace([np.inf, -np.inf], np.nan)
    return values.rank(method="average", pct=True).fillna(0.5)
