"""Round 6 signals adapted to the broad-universe study's monthly panel."""

from collections import defaultdict
from datetime import timedelta

import numpy as np
import pandas as pd
from factor_lib import FACTORS, compute_factors

from analyze import FACTORS as BASE_FACTORS

FACTOR_NAMES = dict(zip(("dv", "gpa", "accr"), BASE_FACTORS))
ROUND6_FACTORS = tuple(FACTOR_NAMES.get(code, code) for code in FACTORS)
PRICE_FACTORS = ("mom", "hi52", "lowvol", "lowbeta", "rev21")
ACCOUNTING_FACTORS = tuple(factor for factor in ROUND6_FACTORS
                           if factor not in (*BASE_FACTORS, *PRICE_FACTORS, "ep"))


class QuarterlyHistory:
    def __init__(self):
        self.periods = defaultdict(dict)

    def observe(self, stocks, signal, score):
        current = {}
        cutoff = signal - timedelta(days=850)
        for symbol, row in stocks.items():
            rec = row.pop("_fundamental")
            periods = self.periods[symbol]
            for prefix, name in (("bs", "assets"), ("roe", "roe_q")):
                period = rec.get(prefix + "_period")
                filed = rec.get(prefix + "_file")
                if period and filed and cutoff <= period <= filed <= signal:
                    periods[prefix, period] = {
                        name: rec.get(name), prefix + "_period": period, prefix + "_file": filed,
                        "as_of": rec["as_of"], "available_at": rec["available_at"],
                    }
            for key in list(periods):
                if key[1] < cutoff:
                    del periods[key]
            if score:
                current[symbol] = {"current": rec, "history": list(periods.values())}
                row["_eps_ttm"] = rec.get("eps_ttm", float("nan"))
        if score:
            values = compute_factors(stocks, None, None, current, None, signal)
            for symbol, scores in values.loc[:, list(ACCOUNTING_FACTORS)].iterrows():
                stocks[symbol].update(scores.to_dict())


def price_scores(symbols, total, sessions, spy):
    columns = {symbol: total[symbol].close.reindex(sessions).to_numpy()
               for symbol in symbols if symbol in total}
    prices = pd.DataFrame(columns, index=pd.DatetimeIndex(sessions)).reindex(columns=symbols)
    values = prices.to_numpy(dtype=float)
    values = np.where(np.isfinite(values) & (values > 0), values, np.nan)
    market = spy.reindex(sessions).to_numpy(dtype=float)
    result = pd.DataFrame(index=symbols)
    # Apply the Round 6 price formulas to every stock column on the same session grid.
    with np.errstate(invalid="ignore", divide="ignore"):
        result["mom"] = np.where(np.isfinite(values[:-21]).all(axis=0),
                                 values[-22] / values[0] - 1, np.nan)
        result["hi52"] = values[-1] / values[-252:].max(axis=0)
        result["rev21"] = 1 - values[-1] / values[-22]
        result.loc[~np.isfinite(values[-22:]).all(axis=0), "rev21"] = np.nan
        returns = values[1:] / values[:-1] - 1
        result["lowvol"] = -returns.std(axis=0, ddof=1)
        market_returns = market[1:] / market[:-1] - 1
        variance = market_returns.var(ddof=1)
        if variance > 0 and np.isfinite(market_returns).all() and (market > 0).all():
            centered = market_returns - market_returns.mean()
            covariance = centered @ (returns - returns.mean(axis=0)) / (len(centered) - 1)
            result["lowbeta"] = -(0.6 * covariance / variance + 0.4)
        else:
            result["lowbeta"] = np.nan
    return result.loc[:, list(PRICE_FACTORS)].replace([np.inf, -np.inf], np.nan)
