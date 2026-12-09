"""The rules of the recession switch (pure Python; the QC engine and the local check run the same file). Full rules: recession_switch/protocol.md, sections 3 and 4.

Three switches (no threshold is tuned):
  U12   the latest published unemployment rate > its own average over the latest 12 months (the latest month included)
  SAHM  the latest published SAHMREALTIME >= 0.50
  CR12  the latest BAA10Y > the average of the daily data in the 365 days up to the latest observation day (that day included)
NEVER / ALWAYS also exist, only to check the engine.

"Published" is computed here, not taken from QC's timestamps (QC stamps FRED data on the day after the date they belong to, which makes monthly data about 5 weeks early):
  monthly data: the figure of month M is published by the 12th of month M+1; exceptions use the true release date (the release time in QC's Bureau of Labor Statistics dataset).
  daily data: only observations before the decision day (that day excluded).
"""
from datetime import date, timedelta

SERIES = {'U12': 'UNRATE', 'SAHM': 'SAHMREALTIME', 'CR12': 'BAA10Y'}
MONTHLY = ('U12', 'SAHM')
SAHM_LEVEL = 0.50
EPS = 1e-9
# Months whose Employment Situation report was released after the 12th of the following month (year-month it belongs to -> true release date). The 2013-09 one (2013-10-22) is still within the following month and is listed only for completeness.
LATE_RELEASE = {(2013, 9): date(2013, 10, 22), (2025, 9): date(2025, 11, 20), (2025, 11): date(2025, 12, 16)}


def release_date(year, month):
    """The latest day by which the monthly figure of month M counts as published: the 12th of the following month; exceptions use the true release date."""
    if (year, month) in LATE_RELEASE:
        return LATE_RELEASE[(year, month)]
    y, m = (year + 1, 1) if month == 12 else (year, month + 1)
    return date(y, m, 12)


def usable_monthly(obs, signal):
    """obs: [(any day of the month it belongs to, as a date, value)]; signal: the decision day (date). Returns what is published by the decision day, [(year, month, value)], in time order."""
    out = []
    for d, v in obs:
        if v is None or v != v:
            continue
        if release_date(d.year, d.month) <= signal:
            out.append((d.year, d.month, float(v)))
    return sorted(set(out))


def usable_daily(obs, signal):
    """obs: [(observation day as a date, value)]. Keeps only those before the decision day."""
    return sorted((d, float(v)) for d, v in obs if v is not None and v == v and d < signal)


def evaluate(name, obs, signal):
    """Returns (on or off, the latest period used, the latest value, the benchmark it is compared with, how many values were used). Off when there is not enough data."""
    if name == 'NEVER':
        return False, None, None, None, 0
    if name == 'ALWAYS':
        return True, None, None, None, 0
    if name in MONTHLY:
        rows = usable_monthly(obs, signal)
        if not rows:
            return False, None, None, None, 0
        y, m, latest = rows[-1]
        tag = '%04d-%02d' % (y, m)
        if name == 'SAHM':
            return bool(latest >= SAHM_LEVEL - EPS), tag, latest, SAHM_LEVEL, 1
        last12 = [v for _, _, v in rows[-12:]]
        if len(last12) < 12:
            return False, tag, latest, None, len(last12)
        avg = sum(last12) / 12.0
        return bool(latest > avg + EPS), tag, latest, avg, 12
    if name == 'CR12':
        rows = usable_daily(obs, signal)
        if not rows:
            return False, None, None, None, 0
        d0, latest = rows[-1]
        window = [v for d, v in rows if d > d0 - timedelta(days=365)]
        if len(window) < 200:
            return False, d0.isoformat(), latest, None, len(window)
        avg = sum(window) / len(window)
        return bool(latest > avg + EPS), d0.isoformat(), latest, avg, len(window)
    raise ValueError('unknown switch ' + str(name))
