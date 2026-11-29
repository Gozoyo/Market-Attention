"""Round 6 signals adapted to the broad-universe study's monthly panel."""

from collections import defaultdict
from datetime import timedelta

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


def price_scores(symbols, total, sessions, spy, signal):
    columns = {symbol: total[symbol].close.reindex(sessions).to_numpy()
               for symbol in symbols if symbol in total}
    closes = pd.DataFrame(columns, index=pd.DatetimeIndex(sessions))
    market = pd.Series(spy.reindex(sessions).to_numpy(), index=closes.index)
    return compute_factors(symbols, closes, None, {}, market, signal).loc[:, list(PRICE_FACTORS)]
