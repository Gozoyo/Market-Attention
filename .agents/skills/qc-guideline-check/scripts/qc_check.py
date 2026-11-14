#!/usr/bin/env python3
"""Backtest a QuantConnect strategy over the project guideline periods and report pass/fail.

Standard library only (Python 3.9+). See ../SKILL.md for the workflow.

Commands:
  auth     verify QuantConnect API credentials
  run      backtest every period through the QuantConnect API, then score them
  report   re-score saved results offline (no API calls)
"""
from __future__ import annotations

import argparse
import base64
import calendar
import hashlib
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_GUIDELINES = SKILL_DIR / "assets" / "guidelines.json"
API_BASE = "https://www.quantconnect.com/api/v2"
PERIOD_FILE = "period_config.py"
EQUITY_CHART = "Strategy Equity"
COVERAGE_TOLERANCE_DAYS = 7

PASS, FAIL, NOT_CHECKED, ERROR = "PASS", "FAIL", "NOT CHECKED", "ERROR"

Point = Tuple[int, float]


class QCError(Exception):
    pass


def log(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def parse_date(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise QCError(f"Invalid date {value!r}; expected YYYY-MM-DD") from None


def load_guidelines(
    path: Path | str = DEFAULT_GUIDELINES,
    blind_oos: Optional[Sequence[str]] = None,
    period_ids: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    periods = list(cfg["periods"])
    if blind_oos:
        periods.append({
            "id": "oos_blind",
            "label": "Out-of-sample (blind)",
            "kind": "out_of_sample",
            "start": blind_oos[0],
            "end": blind_oos[1],
        })
    for period in periods:
        if parse_date(period["start"]) >= parse_date(period["end"]):
            raise QCError(f"Period {period['id']}: start must be before end")
    if period_ids:
        known = {p["id"] for p in periods}
        unknown = [pid for pid in period_ids if pid not in known]
        if unknown:
            raise QCError(f"Unknown period id(s): {', '.join(unknown)}. Known: {', '.join(sorted(known))}")
        periods = [p for p in periods if p["id"] in period_ids]
    cfg["periods"] = periods
    return cfg


def load_dotenv(path: Path) -> None:
    """Load KEY=VALUE lines into os.environ without overriding variables already set."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


# ---------------------------------------------------------------------------
# QuantConnect API client
# ---------------------------------------------------------------------------

def auth_headers(user_id: str, api_token: str, timestamp: Optional[int] = None) -> Dict[str, str]:
    ts = str(int(time.time()) if timestamp is None else timestamp)
    hashed = hashlib.sha256(f"{api_token}:{ts}".encode("utf-8")).hexdigest()
    basic = base64.b64encode(f"{user_id}:{hashed}".encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {basic}", "Timestamp": ts}


class QCClient:
    def __init__(
        self,
        user_id: str,
        api_token: str,
        base_url: str = API_BASE,
        max_retries: int = 4,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.user_id = user_id
        self.api_token = api_token
        self.base_url = base_url.rstrip("/")
        self.max_retries = max_retries
        self.sleep = sleep

    def post(self, endpoint: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"
        data = json.dumps(payload or {}).encode("utf-8")
        for attempt in range(self.max_retries + 1):
            headers = auth_headers(self.user_id, self.api_token)
            headers.update({"Content-Type": "application/json", "User-Agent": "qc-guideline-check/1.0"})
            request = urllib.request.Request(url, data=data, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(request, timeout=120) as response:
                    raw = response.read().decode("utf-8")
            except urllib.error.HTTPError as exc:
                if exc.code in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    self.sleep(4 * 2 ** attempt)
                    continue
                if exc.code == 401:
                    raise QCError("Authentication failed (HTTP 401). Check QC_USER_ID and QC_API_TOKEN, "
                                  "and that this machine's clock is correct.") from None
                detail = exc.read().decode("utf-8", "replace")[:300]
                raise QCError(f"{endpoint}: HTTP {exc.code} {detail}") from None
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                if attempt < self.max_retries:
                    self.sleep(4 * 2 ** attempt)
                    continue
                raise QCError(f"{endpoint}: network error: {exc}") from None
            try:
                body = json.loads(raw)
            except json.JSONDecodeError:
                raise QCError(f"{endpoint}: response is not JSON: {raw[:200]}") from None
            if not body.get("success", False):
                errors = body.get("errors") or body.get("messages") or [str(body)[:300]]
                message = "; ".join(map(str, errors))
                if "Hash doesn't match" in message:
                    raise QCError("QuantConnect rejected the credentials. Check QC_USER_ID and QC_API_TOKEN "
                                  "(https://www.quantconnect.com/settings/) and that this machine's clock is correct.")
                raise QCError(f"{endpoint} failed: {message}")
            return body
        raise QCError(f"{endpoint}: gave up after {self.max_retries} retries")

    def authenticate(self) -> None:
        self.post("authenticate")

    def create_project(self, name: str, organization_id: Optional[str]) -> int:
        payload: Dict[str, Any] = {"name": name, "language": "Py"}
        if organization_id:
            payload["organizationId"] = organization_id
        body = self.post("projects/create", payload)
        return int(body["projects"][0]["projectId"])

    def read_files(self, project_id: int) -> List[Dict[str, Any]]:
        return self.post("files/read", {"projectId": project_id}).get("files") or []

    def write_file(self, project_id: int, name: str, content: str) -> None:
        try:
            self.post("files/update", {"projectId": project_id, "name": name, "content": content})
        except QCError:
            self.post("files/create", {"projectId": project_id, "name": name, "content": content})

    def compile(self, project_id: int, timeout_s: float = 600, poll_s: float = 3) -> str:
        body = self.post("compile/create", {"projectId": project_id})
        compile_id = body["compileId"]
        deadline = time.time() + timeout_s
        state = body.get("state")
        while state not in ("BuildSuccess", "BuildError"):
            if time.time() > deadline:
                raise QCError(f"Compile {compile_id} did not finish within {timeout_s:.0f}s")
            self.sleep(poll_s)
            body = self.post("compile/read", {"projectId": project_id, "compileId": compile_id})
            state = body.get("state")
        if state == "BuildError":
            logs = "\n".join(body.get("logs") or [])
            raise QCError(f"Compile failed:\n{logs[-2000:]}")
        return compile_id

    def create_backtest(self, project_id: int, compile_id: str, name: str) -> str:
        body = self.post("backtests/create",
                         {"projectId": project_id, "compileId": compile_id, "backtestName": name})
        return body["backtest"]["backtestId"]

    def wait_backtest(self, project_id: int, backtest_id: str, timeout_s: float, poll_s: float = 10) -> Dict[str, Any]:
        deadline = time.time() + timeout_s
        last_progress = -1.0
        while True:
            backtest = self.post("backtests/read", {"projectId": project_id, "backtestId": backtest_id})["backtest"]
            status = str(backtest.get("status") or "")
            if backtest.get("error") or backtest.get("hasInitializeError") or "Error" in status:
                message = backtest.get("error") or status
                stack = backtest.get("stacktrace") or ""
                raise QCError(f"Backtest {backtest_id} failed: {message}\n{stack[:1500]}".rstrip())
            if backtest.get("completed") or status.startswith("Completed"):
                return backtest
            progress = float(backtest.get("progress") or 0)
            if progress - last_progress >= 0.1:
                log(f"    {status or 'running'} {progress:.0%}")
                last_progress = progress
            if time.time() > deadline:
                raise QCError(f"Backtest {backtest_id} did not finish within {timeout_s / 60:.0f} minutes")
            self.sleep(poll_s)

    def read_equity_chart(self, project_id: int, backtest_id: str, start: date, end: date,
                          attempts: int = 40, poll_s: float = 3) -> List[Point]:
        t0 = datetime(start.year, start.month, start.day, tzinfo=timezone.utc) - timedelta(days=2)
        t1 = datetime(end.year, end.month, end.day, tzinfo=timezone.utc) + timedelta(days=3)
        payload = {
            "projectId": project_id,
            "backtestId": backtest_id,
            "name": EQUITY_CHART,
            "count": (t1 - t0).days + 10,
            "start": int(t0.timestamp()),
            "end": int(t1.timestamp()),
        }
        for _ in range(attempts):
            body = self.post("backtests/chart/read", payload)
            if body.get("chart"):
                return equity_points_from_chart(body["chart"])
            self.sleep(poll_s)
        raise QCError(f"Chart '{EQUITY_CHART}' for backtest {backtest_id} was still loading after {attempts} tries")

    def list_live(self, project_id: int) -> List[Dict[str, Any]]:
        try:
            return self.post("live/list", {"projectId": project_id}).get("live") or []
        except QCError:
            body = self.post("live/read", {"projectId": project_id})
            return [body] if body.get("deployId") else []


def parse_points(values: Any) -> List[Point]:
    """Accepts [t, y], [t, open, high, low, close], {"x": t, "y": y} and dict-of-time formats."""
    if isinstance(values, dict):
        values = [[k, v] for k, v in values.items()]
    points: List[Point] = []
    for item in values or []:
        if isinstance(item, dict):
            t = item.get("x", item.get("time", item.get("t")))
            y = item.get("y", item.get("close", item.get("c")))
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            t, y = item[0], item[-1]
        else:
            continue
        if t is None or y is None:
            continue
        try:
            ts = float(t)
            value = float(y)
        except (TypeError, ValueError):
            continue
        if ts > 1e11:
            ts /= 1000.0
        points.append((int(ts), value))
    points.sort(key=lambda p: p[0])
    return points


def equity_points_from_chart(chart: Dict[str, Any]) -> List[Point]:
    series = chart.get("series") or chart.get("Series") or {}
    if isinstance(series, list):
        series = {s.get("name", str(i)): s for i, s in enumerate(series)}
    chosen = None
    for name, s in series.items():
        if str(name).lower() == "equity":
            chosen = s
            break
    if chosen is None and series:
        chosen = next(iter(series.values()))
    if not chosen:
        raise QCError(f"Chart '{EQUITY_CHART}' has no series")
    points = parse_points(chosen.get("values") or chosen.get("Values"))
    if not points:
        raise QCError(f"Chart '{EQUITY_CHART}' has no equity values")
    return points


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def daily_closes(points: Sequence[Point]) -> List[Tuple[date, float]]:
    """Last equity value per UTC calendar date."""
    by_day: Dict[date, float] = {}
    for ts, value in sorted(points, key=lambda p: p[0]):
        by_day[datetime.fromtimestamp(ts, tz=timezone.utc).date()] = value
    return sorted(by_day.items())


def add_months(d: date, months: int) -> date:
    month_index = d.month - 1 + months
    year = d.year + month_index // 12
    month = month_index % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def months_between(start: date, end: date) -> float:
    """Calendar months from start to end. months_between(a, b) < n exactly when b < add_months(a, n)."""
    if end <= start:
        return 0.0
    whole = 0
    while add_months(start, whole + 1) <= end:
        whole += 1
    anchor = add_months(start, whole)
    next_anchor = add_months(start, whole + 1)
    return whole + (end - anchor).days / (next_anchor - anchor).days


def drawdown_episodes(closes: Sequence[Tuple[date, float]]) -> List[Dict[str, Any]]:
    """Peak-to-recovery episodes. An episode still open at the end runs to the last date."""
    episodes: List[Dict[str, Any]] = []
    if not closes:
        return episodes
    peak_date, peak_value = closes[0]
    trough_date, trough_value = closes[0]
    in_drawdown = False
    for d, value in closes[1:]:
        if value >= peak_value:
            if in_drawdown:
                episodes.append(_episode(peak_date, d, peak_value, trough_date, trough_value, True))
                in_drawdown = False
            peak_date, peak_value = d, value
            trough_date, trough_value = d, value
        else:
            in_drawdown = True
            if value < trough_value:
                trough_date, trough_value = d, value
    if in_drawdown:
        episodes.append(_episode(peak_date, closes[-1][0], peak_value, trough_date, trough_value, False))
    return episodes


def _episode(start: date, end: date, peak: float, trough_date: date, trough: float, recovered: bool) -> Dict[str, Any]:
    return {
        "start": start.isoformat(),
        "trough": trough_date.isoformat(),
        "end": end.isoformat(),
        "recovered": recovered,
        "depth": (peak - trough) / peak if peak > 0 else 0.0,
        "days": (end - start).days,
        "months": months_between(start, end),
    }


def compute_metrics(points: Sequence[Point], risk_free_rate: float = 0.0,
                    trading_days_per_year: int = 252) -> Dict[str, Any]:
    closes = daily_closes(points)
    if len(closes) < 2:
        raise QCError("Equity curve has fewer than two daily values")
    values = [v for _, v in closes]
    if values[0] <= 0:
        raise QCError("Equity curve starts at a non-positive value")

    returns = [values[i] / values[i - 1] - 1 for i in range(1, len(values)) if values[i - 1] > 0]
    n = len(returns)
    mean = sum(returns) / n
    std = math.sqrt(sum((r - mean) ** 2 for r in returns) / (n - 1)) if n > 1 else 0.0
    daily_rf = risk_free_rate / trading_days_per_year
    excess_mean = mean - daily_rf
    sharpe = excess_mean / std * math.sqrt(trading_days_per_year) if std > 1e-12 else 0.0

    episodes = drawdown_episodes(closes)
    deepest = max(episodes, key=lambda e: e["depth"], default=None)
    longest = max(episodes, key=lambda e: e["months"], default=None)

    first_date, last_date = closes[0][0], closes[-1][0]
    total_return = values[-1] / values[0] - 1
    years = (last_date - first_date).days / 365.25
    annualized = (1 + total_return) ** (1 / years) - 1 if years > 0 and total_return > -1 else None

    return {
        "first_date": first_date.isoformat(),
        "last_date": last_date.isoformat(),
        "trading_days": len(closes),
        "start_equity": values[0],
        "end_equity": values[-1],
        "total_return": total_return,
        "annualized_return": annualized,
        "max_drawdown": deepest["depth"] if deepest else 0.0,
        "max_drawdown_peak": deepest["start"] if deepest else None,
        "max_drawdown_trough": deepest["trough"] if deepest else None,
        "longest_drawdown_months": longest["months"] if longest else 0.0,
        "longest_drawdown_days": longest["days"] if longest else 0,
        "longest_drawdown_start": longest["start"] if longest else None,
        "longest_drawdown_end": longest["end"] if longest else None,
        "longest_drawdown_recovered": longest["recovered"] if longest else True,
        "sharpe_ratio": sharpe,
        "daily_volatility": std,
        "daily_mean_return": mean,
    }


# ---------------------------------------------------------------------------
# Rules
# ---------------------------------------------------------------------------

def _compare(value: float, op: str, threshold: float, rule: Dict[str, Any]) -> bool:
    if op == "<":
        return value < threshold
    if op == "<=":
        return value <= threshold
    if op == ">":
        return value > threshold
    if op == ">=":
        return value >= threshold
    if op == "~=":
        tolerance = float(rule.get("tolerance", 0.01))
        return abs(value - threshold) <= abs(threshold) * tolerance
    raise QCError(f"Rule {rule['id']}: unknown operator {op!r}")


def evaluate_rule(rule: Dict[str, Any], metrics: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    check = {"rule": rule["id"], "label": rule["label"], "metric": rule["metric"],
             "op": rule["op"], "threshold": rule["threshold"], "value": None}
    if metrics is None:
        check["result"] = ERROR
        return check
    value = metrics.get(rule["metric"])
    if value is None:
        check["result"] = NOT_CHECKED
        return check
    check["value"] = value
    check["result"] = PASS if _compare(float(value), rule["op"], float(rule["threshold"]), rule) else FAIL
    return check


def coverage_warnings(period: Dict[str, Any], metrics: Dict[str, Any]) -> List[str]:
    warnings = []
    start, end = parse_date(period["start"]), parse_date(period["end"])
    first, last = parse_date(metrics["first_date"]), parse_date(metrics["last_date"])
    if (first - start).days > COVERAGE_TOLERANCE_DAYS:
        warnings.append(f"Equity curve starts {first}, more than {COVERAGE_TOLERANCE_DAYS} days after the period start {start}.")
    if (end - last).days > COVERAGE_TOLERANCE_DAYS:
        warnings.append(f"Equity curve ends {last}, more than {COVERAGE_TOLERANCE_DAYS} days before the period end {end}.")
    if first < start - timedelta(days=COVERAGE_TOLERANCE_DAYS) or last > end + timedelta(days=COVERAGE_TOLERANCE_DAYS):
        warnings.append(f"Equity curve ({first} to {last}) extends outside the period; the strategy may ignore period_config.")
    return warnings


def parse_statistic(value: Any) -> Optional[float]:
    """Parse QuantConnect statistic strings such as '1.234', '-12.5%' or '$1,000.00'."""
    if value is None:
        return None
    text = str(value).strip().replace(",", "").replace("$", "")
    scale = 0.01 if text.endswith("%") else 1.0
    try:
        number = float(text.rstrip("%")) * scale
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def use_quantconnect_sharpe(metrics: Dict[str, Any], statistics: Dict[str, Any]) -> None:
    """Score QuantConnect's own Sharpe ratio; fall back to the equity-curve value if it is missing."""
    metrics["computed_sharpe_ratio"] = metrics["sharpe_ratio"]
    qc_sharpe = parse_statistic(statistics.get("Sharpe Ratio"))
    if qc_sharpe is None:
        metrics["sharpe_source"] = "computed"
    else:
        metrics["sharpe_ratio"] = qc_sharpe
        metrics["sharpe_source"] = "QuantConnect"


def evaluate(cfg: Dict[str, Any], results: Dict[str, Dict[str, Any]],
             live_check: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    rf = float(cfg.get("risk_free_rate", 0.0))
    tdays = int(cfg.get("trading_days_per_year", 252))
    rules = cfg["rules"]

    periods_out = []
    for period in cfg["periods"]:
        result = results.get(period["id"])
        entry: Dict[str, Any] = {
            "id": period["id"], "label": period["label"], "kind": period["kind"],
            "start": period["start"], "end": period["end"],
            "backtest_id": result.get("backtest_id") if result else None,
            "error": None, "warnings": [], "metrics": None, "qc_statistics": {}, "checks": [],
        }
        metrics = None
        if result is None:
            entry["error"] = "No backtest result for this period."
        elif result.get("error"):
            entry["error"] = result["error"]
        else:
            try:
                metrics = compute_metrics(result.get("equity") or [], rf, tdays)
            except QCError as exc:
                entry["error"] = str(exc)
        if metrics is not None:
            entry["metrics"] = metrics
            entry["warnings"] = coverage_warnings(period, metrics)
            stats = (result or {}).get("statistics") or {}
            entry["qc_statistics"] = {k: stats[k] for k in
                                      ("Sharpe Ratio", "Drawdown", "Net Profit", "Compounding Annual Return",
                                       "Total Orders", "Total Fees") if k in stats}
            use_quantconnect_sharpe(metrics, stats)
            if metrics["sharpe_source"] != "QuantConnect":
                entry["warnings"].append("QuantConnect reported no Sharpe Ratio; scored the Sharpe ratio "
                                         "computed from the equity curve instead.")
        for rule in rules:
            if period["kind"] in rule["applies_to"]:
                entry["checks"].append(evaluate_rule(rule, metrics))
        periods_out.append(entry)

    summary = []
    for rule in rules:
        applicable = [(p, c) for p in periods_out for c in p["checks"] if c["rule"] == rule["id"]]
        if not applicable:
            continue
        statuses = [c["result"] for _, c in applicable]
        summary.append({
            "requirement": rule["id"],
            "label": rule["label"],
            "result": _combine(statuses),
            "failing_periods": [p["id"] for p, c in applicable if c["result"] == FAIL],
            "error_periods": [p["id"] for p, c in applicable if c["result"] == ERROR],
            "values": {p["id"]: c["value"] for p, c in applicable},
            "threshold": rule["threshold"],
            "op": rule["op"],
            "format": rule.get("format", "num"),
        })

    summary.append(same_code_check(cfg["periods"], results))
    summary.append(live_check or {
        "requirement": "live_paper_trading",
        "label": cfg.get("live_paper_trading", {}).get("label", "Live paper trading"),
        "result": NOT_CHECKED,
        "detail": "Not checked. Run with --check-live to inspect the live deployment.",
    })

    statuses = [s["result"] for s in summary]
    overall = FAIL if FAIL in statuses else ERROR if ERROR in statuses else PASS
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "overall": overall,
        "starting_cash": cfg.get("starting_cash"),
        "periods": periods_out,
        "summary": summary,
    }


def _combine(statuses: Sequence[str]) -> str:
    if FAIL in statuses:
        return FAIL
    if ERROR in statuses:
        return ERROR
    if statuses and all(s == NOT_CHECKED for s in statuses):
        return NOT_CHECKED
    return PASS


def same_code_check(periods: Sequence[Dict[str, Any]], results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    hashes = {p["id"]: (results.get(p["id"]) or {}).get("code_hash") for p in periods}
    known = {pid: h for pid, h in hashes.items() if h}
    check = {"requirement": "same_code", "label": "Same code and model parameters for every period"}
    if not known:
        check.update(result=NOT_CHECKED, detail="No code hashes recorded.")
    elif len(set(known.values())) == 1:
        missing = [pid for pid, h in hashes.items() if not h]
        detail = f"All {len(known)} backtests ran identical code (hash {next(iter(known.values()))[:12]})."
        if missing:
            detail += f" No hash for: {', '.join(missing)}."
        check.update(result=PASS if not missing else ERROR, detail=detail)
    else:
        groups: Dict[str, List[str]] = {}
        for pid, h in known.items():
            groups.setdefault(h[:12], []).append(pid)
        detail = "Different code across periods: " + "; ".join(f"{h}: {', '.join(ids)}" for h, ids in groups.items())
        check.update(result=FAIL, detail=detail)
    return check


# ---------------------------------------------------------------------------
# Live paper trading
# ---------------------------------------------------------------------------

def parse_api_datetime(value: Any) -> Optional[datetime]:
    if not value:
        return None
    text = str(value).strip().replace("Z", "+00:00")
    for candidate in (text, text.replace(" ", "T")):
        try:
            parsed = datetime.fromisoformat(candidate)
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    for fmt in ("%m/%d/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(str(value), fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return None


def check_live(deployments: Sequence[Dict[str, Any]], min_days: int, label: str,
               submission_date: Optional[date] = None, now: Optional[datetime] = None) -> Dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    check: Dict[str, Any] = {"requirement": "live_paper_trading", "label": label}
    dated = [(parse_api_datetime(d.get("launched")), d) for d in deployments]
    dated = [(launched, d) for launched, d in dated if launched]
    if not dated:
        check.update(result=FAIL, detail="No live deployment found for this project.")
        return check
    launched, latest = max(dated, key=lambda item: item[0])
    stopped = parse_api_datetime(latest.get("stopped"))
    end = min(stopped or now, now)
    if submission_date:
        end = min(end, datetime(submission_date.year, submission_date.month, submission_date.day, tzinfo=timezone.utc))
    days = max((end - launched).total_seconds() / 86400, 0.0)
    status = latest.get("status", "unknown")
    detail = (f"Deployment {latest.get('deployId', '?')} ({latest.get('brokerage') or 'brokerage unknown'}) "
              f"launched {launched:%Y-%m-%d %H:%M} UTC, status {status}, {days:.1f} days live")
    detail += f" before {submission_date}." if submission_date else "."
    check["value"] = days
    check["result"] = PASS if days >= min_days else FAIL
    if check["result"] == FAIL:
        detail += f" Needs at least {min_days} days."
    check["detail"] = detail
    return check


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def render_period_config(period: Dict[str, Any], cash: float) -> str:
    start, end = parse_date(period["start"]), parse_date(period["end"])
    return (
        "# Written by qc-guideline-check before each backtest. Do not edit by hand.\n"
        "from datetime import datetime\n\n"
        f"PERIOD_ID = {period['id']!r}\n"
        f"START = datetime({start.year}, {start.month}, {start.day})\n"
        f"END = datetime({end.year}, {end.month}, {end.day})\n"
        f"CASH = {int(cash) if float(cash).is_integer() else cash}\n"
    )


def code_hash(files: Sequence[Dict[str, Any]]) -> str:
    digest = hashlib.sha256()
    for f in sorted(files, key=lambda f: f.get("name", "")):
        name = f.get("name", "")
        if name == PERIOD_FILE or name.endswith(".ipynb"):
            continue
        digest.update(name.encode("utf-8") + b"\0" + (f.get("content") or "").encode("utf-8") + b"\0")
    return digest.hexdigest()


def references_period_config(files: Sequence[Dict[str, Any]]) -> bool:
    return any("period_config" in (f.get("content") or "")
               for f in files if f.get("name") != PERIOD_FILE)


def local_strategy_files(path: Path) -> List[Tuple[str, str]]:
    if path.is_file():
        name = "main.py" if path.suffix == ".py" else path.name
        return [(name, path.read_text(encoding="utf-8"))]
    if path.is_dir():
        files = [(p.name, p.read_text(encoding="utf-8")) for p in sorted(path.glob("*.py")) if p.name != PERIOD_FILE]
        if not any(name == "main.py" for name, _ in files):
            raise QCError(f"{path} has no main.py")
        return files
    raise QCError(f"Strategy path not found: {path}")


def run_period(client: Any, project_id: int, period: Dict[str, Any], cfg: Dict[str, Any], current_hash: str,
               out_dir: Path, fresh: bool, timeout_minutes: float) -> Dict[str, Any]:
    cache_path = out_dir / f"{period['id']}.json"
    if cache_path.is_file() and not fresh:
        cached = json.loads(cache_path.read_text(encoding="utf-8"))
        if (cached.get("code_hash") == current_hash and cached.get("start") == period["start"]
                and cached.get("end") == period["end"] and not cached.get("error")):
            log(f"[{period['id']}] using cached backtest {cached.get('backtest_id')}")
            return cached

    result: Dict[str, Any] = {
        "period_id": period["id"], "start": period["start"], "end": period["end"],
        "project_id": project_id, "code_hash": current_hash, "backtest_id": None,
        "statistics": {}, "equity": [], "error": None,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    try:
        log(f"[{period['id']}] {period['label']}: {period['start']} to {period['end']}")
        client.write_file(project_id, PERIOD_FILE, render_period_config(period, cfg["starting_cash"]))
        log(f"[{period['id']}] compiling")
        compile_id = client.compile(project_id)
        backtest_id = client.create_backtest(project_id, compile_id,
                                             f"guideline-check {period['id']} {period['start']}..{period['end']}")
        result["backtest_id"] = backtest_id
        log(f"[{period['id']}] backtest {backtest_id} started")
        backtest = client.wait_backtest(project_id, backtest_id, timeout_s=timeout_minutes * 60)
        result["statistics"] = backtest.get("statistics") or {}
        result["equity"] = [list(p) for p in client.read_equity_chart(
            project_id, backtest_id, parse_date(period["start"]), parse_date(period["end"]))]
        log(f"[{period['id']}] done, {len(result['equity'])} equity points")
    except QCError as exc:
        result["error"] = str(exc)
        log(f"[{period['id']}] ERROR: {exc}")
    cache_path.write_text(json.dumps(result, indent=1), encoding="utf-8")
    return result


def run_all(client: Any, project_id: int, cfg: Dict[str, Any], out_dir: Path,
            fresh: bool = False, timeout_minutes: float = 60) -> Dict[str, Dict[str, Any]]:
    files = client.read_files(project_id)
    if not references_period_config(files):
        raise QCError(
            "No file in the project references period_config, so every period would run the same dates. "
            "Make the strategy call set_start_date(period_config.START), set_end_date(period_config.END) "
            "and set_cash(period_config.CASH); see assets/strategy_template/main.py.")
    current_hash = code_hash(files)
    log(f"Project {project_id}: code hash {current_hash[:12]}, {len(cfg['periods'])} period(s)")
    out_dir.mkdir(parents=True, exist_ok=True)
    return {p["id"]: run_period(client, project_id, p, cfg, current_hash, out_dir, fresh, timeout_minutes)
            for p in cfg["periods"]}


def load_saved_results(path: Path) -> Dict[str, Dict[str, Any]]:
    if path.is_dir():
        items = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(path.glob("*.json"))
                 if p.name != "report.json"]
    elif path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data["results"] if isinstance(data, dict) and "results" in data else (
            data if isinstance(data, list) else [data])
    else:
        raise QCError(f"Results path not found: {path}")
    return {item["period_id"]: item for item in items if isinstance(item, dict) and item.get("period_id")}


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------

def fmt_value(value: Any, kind: str) -> str:
    if value is None:
        return "n/a"
    if kind == "pct":
        return f"{value * 100:.2f}%"
    if kind == "money":
        return f"${value:,.0f}"
    if kind == "months":
        return f"{value:.2f} mo"
    if kind == "days":
        return f"{value:.1f} d"
    return f"{value:.2f}"


def fmt_threshold(op: str, threshold: float, kind: str) -> str:
    return f"{'~' if op == '~=' else op} {fmt_value(threshold, kind)}"


COLUMNS = [
    ("Return", "total_return", "pct"),
    ("Max DD", "max_drawdown", "pct"),
    ("Longest DD", "longest_drawdown_months", "months"),
    ("Sharpe", "sharpe_ratio", "num"),
    ("Daily vol", "daily_volatility", "pct"),
    ("Start cash", "start_equity", "money"),
]
MARK = {PASS: "ok", FAIL: "FAIL", ERROR: "ERR", NOT_CHECKED: "-"}


def _cell(period: Dict[str, Any], metric: str, kind: str) -> str:
    if period["metrics"] is None:
        return "error"
    text = fmt_value(period["metrics"].get(metric), kind)
    check = next((c for c in period["checks"] if c["metric"] == metric), None)
    return f"{text} {MARK[check['result']]}" if check else f"{text} (info)"


def render_text(report: Dict[str, Any], title: str) -> str:
    lines = [title, ""]
    header = ["Period", "Dates"] + [c[0] for c in COLUMNS]
    rows = [header]
    for p in report["periods"]:
        rows.append([p["label"], f"{p['start']}..{p['end']}"] + [_cell(p, m, k) for _, m, k in COLUMNS])
    widths = [max(len(r[i]) for r in rows) for i in range(len(header))]
    for i, row in enumerate(rows):
        lines.append("  ".join(cell.ljust(widths[j]) for j, cell in enumerate(row)).rstrip())
        if i == 0:
            lines.append("  ".join("-" * w for w in widths))
    lines += ["", "Requirements:"]
    for s in report["summary"]:
        lines.append(f"  [{s['result']:^11}] {s['label']}{_summary_detail(s)}")
    notes = [(p["label"], p["error"]) for p in report["periods"] if p["error"]]
    notes += [(p["label"], w) for p in report["periods"] for w in p["warnings"]]
    if notes:
        lines += ["", "Notes:"]
        lines += [f"  {label}: {text.splitlines()[0]}" for label, text in notes]
    lines += ["", f"Overall: {report['overall']}"]
    return "\n".join(lines)


def _summary_detail(s: Dict[str, Any]) -> str:
    if "detail" in s:
        return f" - {s['detail']}"
    parts = []
    if s["failing_periods"]:
        kind = s["format"]
        vals = ", ".join(f"{pid} {fmt_value(s['values'][pid], kind)}" for pid in s["failing_periods"])
        parts.append(f"fails in {vals} (needs {fmt_threshold(s['op'], s['threshold'], kind)})")
    if s["error_periods"]:
        parts.append(f"not evaluated: {', '.join(s['error_periods'])}")
    if not parts and s["op"] != "~=":
        scored = {pid: v for pid, v in s["values"].items() if v is not None}
        if scored:
            pick = max if s["op"] in ("<", "<=") else min
            worst = pick(scored, key=lambda pid: scored[pid])
            parts.append(f"closest to the limit: {worst} {fmt_value(scored[worst], s['format'])} "
                         f"(needs {fmt_threshold(s['op'], s['threshold'], s['format'])})")
    return " - " + "; ".join(parts) if parts else ""


def render_markdown(report: Dict[str, Any], title: str) -> str:
    out = [f"# {title}", "", f"**Overall: {report['overall']}** (generated {report['generated_at']})", "",
           "## Requirements", "", "| Result | Requirement | Details |", "| --- | --- | --- |"]
    for s in report["summary"]:
        out.append(f"| {s['result']} | {s['label']} | {_summary_detail(s).removeprefix(' - ') or 'All periods pass.'} |")
    out += ["", "## Periods", "", "| " + " | ".join(["Period", "Dates"] + [c[0] for c in COLUMNS]) + " |",
            "| " + " | ".join(["---"] * (len(COLUMNS) + 2)) + " |"]
    for p in report["periods"]:
        out.append("| " + " | ".join([p["label"], f"{p['start']} to {p['end']}"] +
                                     [_cell(p, m, k) for _, m, k in COLUMNS]) + " |")
    out += ["", "Cells marked `(info)` are shown for reference and are not scored for that period."]
    details = [p for p in report["periods"] if p["metrics"]]
    if details:
        out += ["", "## Drawdown details", "",
                "| Period | Deepest drawdown | Longest drawdown | Sharpe from equity curve (reference) |",
                "| --- | --- | --- | --- |"]
        for p in details:
            m = p["metrics"]
            deepest = f"{fmt_value(m['max_drawdown'], 'pct')} (peak {m['max_drawdown_peak'] or 'n/a'}, trough {m['max_drawdown_trough'] or 'n/a'})"
            longest = (f"{m['longest_drawdown_days']} days from {m['longest_drawdown_start']} to {m['longest_drawdown_end']}"
                       + ("" if m["longest_drawdown_recovered"] else " (not recovered)")) if m["longest_drawdown_start"] else "none"
            out.append(f"| {p['label']} | {deepest} | {longest} | {fmt_value(m.get('computed_sharpe_ratio'), 'num')} |")
    issues = [(p["label"], p["error"]) for p in report["periods"] if p["error"]]
    issues += [(p["label"], w) for p in report["periods"] for w in p["warnings"]]
    if issues:
        out += ["", "## Errors and warnings", ""] + [f"- **{label}:** {text}" for label, text in issues]
    return "\n".join(out) + "\n"


def write_reports(report: Dict[str, Any], out_dir: Path, title: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (out_dir / "report.md").write_text(render_markdown(report, title), encoding="utf-8")
    print(render_text(report, title))
    log(f"\nWrote {out_dir / 'report.json'} and {out_dir / 'report.md'}")


def exit_code(report: Dict[str, Any]) -> int:
    return {PASS: 0, FAIL: 1}.get(report["overall"], 2)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def client_from_env() -> QCClient:
    load_dotenv(Path.cwd() / ".env")
    user_id, token = os.environ.get("QC_USER_ID"), os.environ.get("QC_API_TOKEN")
    if not user_id or not token:
        raise QCError("QC_USER_ID and QC_API_TOKEN must be set (environment or .env file). "
                      "Find them at https://www.quantconnect.com/settings/")
    return QCClient(user_id, token)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Check a QuantConnect strategy against the project guidelines.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("auth", help="verify QuantConnect API credentials")

    def common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--guidelines", type=Path, default=DEFAULT_GUIDELINES, help="guidelines JSON file")
        p.add_argument("--blind-oos", nargs=2, metavar=("START", "END"), help="add the blind out-of-sample period")
        p.add_argument("--periods", nargs="+", metavar="ID", help="only these period ids")
        p.add_argument("--out", type=Path, help="output folder for results and reports")

    run = sub.add_parser("run", help="backtest every period through the API and report")
    common(run)
    run.add_argument("--project-id", type=int, help="existing QuantConnect cloud project id")
    run.add_argument("--strategy", type=Path, help="local main.py or folder of .py files to upload first")
    run.add_argument("--project-name", help="name for a newly created project")
    run.add_argument("--fresh", action="store_true", help="ignore cached results")
    run.add_argument("--timeout-minutes", type=float, default=60, help="per-backtest timeout (default 60)")
    run.add_argument("--check-live", action="store_true", help="check the live paper trading deployment")
    run.add_argument("--live-project-id", type=int, help="project with the live deployment (default --project-id)")
    run.add_argument("--submission-date", help="final submission date, YYYY-MM-DD")

    report = sub.add_parser("report", help="re-score saved results without calling the API")
    common(report)
    report.add_argument("--results", type=Path, required=True, help="results folder or bundle JSON file")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "auth":
            client_from_env().authenticate()
            print("QuantConnect credentials OK.")
            return 0

        cfg = load_guidelines(args.guidelines, args.blind_oos, args.periods)

        if args.command == "report":
            results = load_saved_results(args.results)
            out_dir = args.out or Path("qc_results") / "offline"
            report = evaluate(cfg, results)
            write_reports(report, out_dir, f"QuantConnect guideline check (offline: {args.results})")
            return exit_code(report)

        if not args.project_id and not args.strategy:
            raise QCError("Pass --project-id, --strategy, or both.")
        client = client_from_env()
        project_id = args.project_id
        if args.strategy:
            files = local_strategy_files(args.strategy)
            if not project_id:
                name = args.project_name or f"guideline-check {args.strategy.stem} {datetime.now():%Y%m%d-%H%M%S}"
                project_id = client.create_project(name, os.environ.get("QC_ORGANIZATION_ID"))
                log(f"Created project {project_id} ({name}). Reuse it with --project-id {project_id}.")
            for name, content in files:
                client.write_file(project_id, name, content)
            log(f"Uploaded {len(files)} file(s) to project {project_id}")

        out_dir = args.out or Path("qc_results") / str(project_id)
        results = run_all(client, project_id, cfg, out_dir, args.fresh, args.timeout_minutes)

        live = None
        if args.check_live:
            live_cfg = cfg.get("live_paper_trading", {})
            submission = parse_date(args.submission_date) if args.submission_date else None
            try:
                deployments = client.list_live(args.live_project_id or project_id)
                live = check_live(deployments, int(live_cfg.get("min_days", 7)),
                                  live_cfg.get("label", "Live paper trading"), submission)
            except QCError as exc:
                live = {"requirement": "live_paper_trading", "label": live_cfg.get("label", "Live paper trading"),
                        "result": ERROR, "detail": str(exc)}

        report = evaluate(cfg, results, live)
        report["project_id"] = project_id
        write_reports(report, out_dir, f"QuantConnect guideline check (project {project_id})")
        return exit_code(report)
    except QCError as exc:
        log(f"Error: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
