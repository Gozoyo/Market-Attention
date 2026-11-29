"""QuantConnect Research entry point. Put qc/round6/factor_lib.py on sys.path.

In a research notebook: from qc_extract import extract; extract()
Defaults to 12 signal months (2015), with fiscal-history warmup.
"""
from collections import Counter, defaultdict
from datetime import datetime, time, timedelta
from pathlib import Path
import math

import pandas as pd
from AlgorithmImports import DataNormalizationMode, Delisting, DelistingType, Fundamental, FundamentalUniverse, Resolution
from factor_lib import fundamental_snapshot

US_EXCHANGES = {"NYS", "NYSE", "NAS", "NASDAQ", "ASE", "AMEX", "BTS", "BATS", "IEX", "ARC", "ARCA"}


def midnight(day):
    return datetime.combine(day, time.min)


def history(qb, symbols, start, end, mode):
    frame = qb.history(symbols, midnight(start), midnight(end), Resolution.DAILY,
                       fill_forward=False, data_normalization_mode=mode)
    if frame.empty:
        return {}
    result = {}
    for symbol, group in frame.groupby(level=0, sort=False):
        group = group.droplevel(0).copy()
        group.index = pd.DatetimeIndex(group.index).date
        if group.index.has_duplicates:
            raise ValueError(f"Duplicate daily bars for {symbol}")
        result[symbol] = group
    return result


def snapshot(qb, day, assets_by_id, audit, filing_checks=None, keep_fundamentals=False):
    signal = datetime.combine(day, time(16))
    records = {}
    universe = FundamentalUniverse().universe_symbol()
    observed = []
    # The daily universe file describes trading on T and becomes available on T+1.
    # Its membership reconstructs T's listings. Financials are queried as of T's close.
    for daily in qb.history[FundamentalUniverse]([universe], midnight(day)-timedelta(days=2),
                                                midnight(day)+timedelta(days=2)):
        collection = daily[universe]
        observed.append((str(collection.time), str(collection.end_time), len(collection.data)))
        for item in collection.data:
            if item.time.date() != day:
                continue
            audit["universe_rows"] += 1
            company, security = item.company_reference, item.security_reference
            exchange = security.exchange_id
            if not company.country_id or not security.security_type or not exchange:
                audit["unclassified"] += 1
                if exchange in US_EXCHANGES:
                    audit["unclassified_us_exchange"] += 1
                continue
            if company.country_id != "USA":
                audit["non_us"] += 1
                continue
            if (security.security_type != "ST00000001" or security.is_depositary_receipt
                    or security.common_share_sub_type == "Closed End Fund"):
                audit["non_common"] += 1
                continue
            if exchange not in US_EXCHANGES:
                audit["other_exchange"] += 1
                audit[f"excluded_exchange_{exchange}"] += 1
                continue
            sid = item.symbol
            if sid in records:
                raise ValueError(f"Duplicate universe symbol on {day}: {sid}")
            rec = fundamental_snapshot(Fundamental.for_date(signal, sid), signal)
            if filing_checks is not None and sid.value in {"AAPL", "NFLX", "MSFT"}:
                filing_checks[sid.value] = {
                    field: str(rec.get(field)) for field in ("available_at", "bs_period", "bs_file")
                }
            period, assets = rec.get("bs_period"), rec.get("assets", math.nan)
            prior = math.nan
            if assets_by_id is not None and period is not None and pd.notna(period) and assets > 0:
                periods = assets_by_id[sid]
                periods.setdefault(period, assets)
                target = period-pd.DateOffset(years=1)
                candidates = [a for p,a in periods.items() if abs((p-target).days)<=35]
                if len(candidates)==1:
                    prior = candidates[0]
            gp = rec.get("gross_profit_ttm", math.nan)
            cash = rec.get("ocf_ttm", math.nan)
            net = rec.get("net_income_ttm", math.nan)
            records[sid] = dict(stock_id=str(sid.id), market_cap=rec.get("market_cap"),
                                profitability=gp/assets if assets>0 else math.nan,
                                low_accruals=(cash-net)/((assets+prior)/2) if assets>0 and prior>0 else math.nan)
            if keep_fundamentals:
                records[sid]["_fundamental"] = rec
    if not records:
        raise ValueError(f"Empty month-end universe on {day}. Collections: {observed}. Filters: {dict(audit)}")
    return records


def measure_month(qb, month, signal, end, bench, stocks, audit):
    return measure_months(qb, [(month, signal, end, bench, stocks, audit)])[0]


def measure_months(qb, windows, spy_symbol=None):
    batches = measure_batches(qb, windows, spy_symbol)
    while True:
        try:
            next(batches)
        except StopIteration as done:
            return done.value


def measure_batches(qb, windows, spy_symbol=None, moving_average_days=(), momentum_context=False):
    """Share price history requests across consecutive monthly panels."""
    extended = spy_symbol is not None
    lookback = 253 if extended or momentum_context else max(moving_average_days, default=63)
    sessions_by_month = {}
    forward_by_month = {}
    for month, signal, end, bench, _, _ in windows:
        sessions = list(bench.loc[:signal].tail(lookback).index)
        if len(sessions) != lookback:
            raise ValueError(f"Missing price warmup for {month}")
        sessions_by_month[month] = sessions
        forward_by_month[month] = bench.at[end] / bench.at[signal] - 1
    first_month, first_signal = windows[0][:2]
    last_end = windows[-1][2]
    first_session = sessions_by_month[first_month][0]
    if extended:
        from round6_study import ROUND6_FACTORS, price_scores
        spy = history(qb, [spy_symbol], first_session, windows[-1][1]+timedelta(days=1),
                      DataNormalizationMode.ADJUSTED)[spy_symbol]["close"]
    # The event can be emitted on the next trading session after a weekend.
    until = min(qb.time, midnight(last_end) + timedelta(days=8))
    symbols = list(dict.fromkeys(sym for _, _, _, _, stocks, _ in windows for sym in stocks))
    for start in range(0, len(symbols), 150):
        batch = symbols[start:start+150]
        prices = {} if moving_average_days else history(
            qb, batch, sessions_by_month[first_month][-63], windows[-1][1]+timedelta(days=1),
            DataNormalizationMode.RAW)
        total = history(qb, batch, first_session if extended or moving_average_days else first_signal,
                        last_end+timedelta(days=1), DataNormalizationMode.ADJUSTED)
        terminal = defaultdict(set)
        for daily in qb.history[Delisting](batch, midnight(first_signal), until, Resolution.DAILY):
            for symbol, event in daily.items():
                # LEAN timestamps the final event a calendar day after the map-file exit.
                if event.type == DelistingType.DELISTED:
                    terminal[symbol].add(event.time.date() - timedelta(days=1))
        dollar_amounts = {
            symbol: bars.close.where(bars.close > 0) * bars.volume.where(bars.volume >= 0)
            for symbol, bars in prices.items()
        }
        for month, signal, end, _, stocks, audit in windows:
            active = [symbol for symbol in batch if symbol in stocks]
            sessions = sessions_by_month[month]
            if extended and active:
                scores = price_scores(active, total, sessions, spy)
                for symbol, values in scores.iterrows():
                    stocks[symbol].update(values.to_dict())
            if moving_average_days and active:
                scores_by_symbol = moving_average_scores(active, total, sessions, moving_average_days, momentum_context)
                for symbol, scores in scores_by_symbol.items():
                    stocks[symbol].update(scores)
            for sym in active:
                r = stocks[sym]
                dv = ret = math.nan
                if sym in dollar_amounts:
                    dollars = dollar_amounts[sym].reindex(sessions[-63:])
                    if dollars.notna().sum() == 63:
                        dv = dollars.mean()
                values = total[sym].close if sym in total else {}
                if any(signal <= exit_day <= end for exit_day in terminal.get(sym, ())):
                    # The event Value is the last price, which cannot establish the payout.
                    status = "terminal_unknown"
                elif values.get(signal, 0) > 0 and values.get(end, 0) > 0:
                    ret = values[end] / values[signal] - 1
                    status = "complete"
                else:
                    status = "missing_endpoint"
                audit[status] += 1
                r.update(month=str(month), dollar_volume=dv, forward_return=ret,
                         market_return=forward_by_month[month], return_status=status)
                if extended:
                    eps = r.pop("_eps_ttm")
                    close = prices[sym].close.get(signal, math.nan) if sym in prices else math.nan
                    r["ep"] = eps / close if close > 0 else math.nan
                    factors = ROUND6_FACTORS
                elif moving_average_days:
                    factors = ("profitability", *(f"sma{days}" for days in moving_average_days))
                    if momentum_context:
                        factors += ("momentum_12_1", "weekly_autocorr")
                else:
                    factors = ("dollar_volume", "profitability", "low_accruals")
                for factor in factors:
                    audit[factor] += math.isfinite(r[factor])
        yield
    return [pd.DataFrame(stocks.values()) for _, _, _, _, stocks, _ in windows]


def moving_average_scores(symbols, bars, sessions, horizons, momentum_context=False):
    """Use one cohort with complete adjusted closes through the longest horizon."""
    index = pd.Index(sessions)
    closes = pd.DataFrame({symbol: bars[symbol].close.reindex(index) for symbol in symbols if symbol in bars},
                          index=index).reindex(columns=symbols)
    valid = closes.gt(0).all() & closes.lt(math.inf).all()
    latest = closes.iloc[-1]
    scores = {f"sma{days}": (latest / closes.iloc[-days:].mean() - 1).where(valid)
              for days in horizons}
    if momentum_context:
        scores["momentum_12_1"] = (closes.iloc[-22] / closes.iloc[-253] - 1).where(valid)
        weekly = closes.iloc[-131::5].pct_change(fill_method=None).iloc[1:]
        lagged = weekly.iloc[:-1].reset_index(drop=True)
        current = weekly.iloc[1:].reset_index(drop=True)
        scores["weekly_autocorr"] = current.corrwith(lagged).where(valid)
    return pd.DataFrame(scores, index=symbols).to_dict("index")


def extract(first="2015-01", last="2015-12", out="us_stock_pilot"):
    from QuantConnect.Research import QuantBook

    first, last = pd.Period(first,"M"), pd.Period(last,"M")
    folder = Path(out)
    folder.mkdir(parents=True,exist_ok=True)
    if (folder/"panel.csv").exists():
        raise FileExistsError(folder/"panel.csv")
    qb = QuantBook()
    qb.settings.daily_precise_end_time = True
    market = qb.add_equity("VTI",Resolution.DAILY).symbol
    adjusted = DataNormalizationMode.ADJUSTED
    warmup = first-16
    # Derive month ends from observed benchmark bars and require a later session.
    stop = (last+2).start_time.date()+timedelta(days=10)
    bench = history(qb,[market],warmup.start_time.date(),stop,adjusted)[market]["close"].sort_index()
    months = {}
    for day in bench.index:
        months[pd.Period(day,"M")] = day
    if last+2 not in months:
        raise ValueError("Cannot verify final return month is complete")
    fiscal = defaultdict(dict)
    audit_rows, chunks = [], []
    for m in pd.period_range(warmup,last,freq="M"):
        signal = months[m]
        audit = Counter()
        stocks = snapshot(qb,signal,fiscal,audit)
        if m<first:
            continue
        end = months[m+1]
        chunk = folder/f"{m}.csv"
        measure_month(qb, m, signal, end, bench, stocks, audit).to_csv(chunk,index=False)
        chunks.append(chunk)
        audit_rows.append(dict(month=str(m),eligible=len(stocks),**audit))
        pd.DataFrame(audit_rows).to_csv(folder/"coverage_audit.csv",index=False)
    pd.concat([pd.read_csv(p) for p in chunks],ignore_index=True).to_csv(folder/"panel.csv",index=False)
    return folder/"panel.csv"
