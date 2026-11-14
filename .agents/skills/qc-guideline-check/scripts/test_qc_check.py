#!/usr/bin/env python3
"""Self-tests for qc_check.py. Run with: python scripts/test_qc_check.py"""
from __future__ import annotations

import base64
import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
import urllib.error
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qc_check as q  # noqa: E402

SAMPLE = q.SKILL_DIR / "assets" / "sample_backtest.json"


def ts(d: date) -> int:
    return int(datetime(d.year, d.month, d.day, 21, tzinfo=timezone.utc).timestamp())


def curve(start: date, values):
    return [(ts(start + timedelta(days=i)), v) for i, v in enumerate(values)]


def curve_on(dates_values):
    return [(ts(d), v) for d, v in dates_values]


class MetricsTest(unittest.TestCase):
    def test_max_drawdown_and_return(self):
        m = q.compute_metrics(curve(date(2024, 1, 1), [100, 110, 99, 105, 121]))
        self.assertAlmostEqual(m["max_drawdown"], 0.10)
        self.assertAlmostEqual(m["total_return"], 0.21)
        self.assertEqual(m["max_drawdown_peak"], "2024-01-02")
        self.assertEqual(m["max_drawdown_trough"], "2024-01-03")

    def test_flat_curve(self):
        m = q.compute_metrics(curve(date(2024, 1, 1), [100] * 10))
        self.assertEqual(m["max_drawdown"], 0.0)
        self.assertEqual(m["daily_volatility"], 0.0)
        self.assertEqual(m["sharpe_ratio"], 0.0)
        self.assertEqual(m["longest_drawdown_months"], 0.0)

    def test_volatility_and_sharpe(self):
        values, v = [], 100.0
        for i in range(101):
            values.append(v)
            v *= 1.01 if i % 2 == 0 else 0.995
        m = q.compute_metrics(curve(date(2024, 1, 1), values))
        returns = [0.01 if i % 2 == 0 else -0.005 for i in range(100)]
        mean = sum(returns) / 100
        std = (sum((r - mean) ** 2 for r in returns) / 99) ** 0.5
        self.assertAlmostEqual(m["daily_volatility"], std, places=9)
        self.assertAlmostEqual(m["sharpe_ratio"], mean / std * 252 ** 0.5, places=6)

    def test_risk_free_rate_lowers_sharpe(self):
        pts = curve(date(2024, 1, 1), [100, 101, 100.5, 102, 101.8, 103])
        self.assertLess(q.compute_metrics(pts, risk_free_rate=0.05)["sharpe_ratio"],
                        q.compute_metrics(pts)["sharpe_ratio"])

    def test_drawdown_duration_recovered(self):
        pts = curve_on([(date(2024, 1, 2), 100), (date(2024, 1, 3), 95), (date(2024, 3, 1), 97),
                        (date(2024, 5, 1), 100.5), (date(2024, 5, 2), 101)])
        m = q.compute_metrics(pts)
        self.assertEqual(m["longest_drawdown_start"], "2024-01-02")
        self.assertEqual(m["longest_drawdown_end"], "2024-05-01")
        self.assertTrue(m["longest_drawdown_recovered"])
        self.assertEqual(m["longest_drawdown_days"], 120)
        self.assertLess(m["longest_drawdown_months"], 4)

    def test_drawdown_duration_open_at_end(self):
        pts = curve_on([(date(2024, 1, 2), 100), (date(2024, 2, 1), 90), (date(2024, 6, 3), 99)])
        m = q.compute_metrics(pts)
        self.assertFalse(m["longest_drawdown_recovered"])
        self.assertEqual(m["longest_drawdown_end"], "2024-06-03")
        self.assertGreater(m["longest_drawdown_months"], 4)

    def test_months_between_matches_calendar_rule(self):
        self.assertEqual(q.months_between(date(2024, 1, 15), date(2024, 5, 15)), 4.0)
        self.assertLess(q.months_between(date(2024, 1, 15), date(2024, 5, 14)), 4)
        self.assertLess(q.months_between(date(2024, 1, 31), date(2024, 5, 30)), 4)
        self.assertEqual(q.months_between(date(2024, 1, 31), date(2024, 5, 31)), 4.0)
        self.assertEqual(q.add_months(date(2024, 1, 31), 1), date(2024, 2, 29))
        self.assertAlmostEqual(q.months_between(date(2024, 1, 1), date(2024, 1, 16)), 15 / 31)

    def test_daily_closes_keeps_last_value_per_day(self):
        base = datetime(2024, 1, 2, tzinfo=timezone.utc)
        pts = [(int((base + timedelta(hours=h)).timestamp()), float(h)) for h in (1, 5, 20)]
        self.assertEqual(q.daily_closes(pts), [(date(2024, 1, 2), 20.0)])

    def test_too_short_curve(self):
        with self.assertRaises(q.QCError):
            q.compute_metrics(curve(date(2024, 1, 1), [100]))


class ChartParsingTest(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(q.parse_points([[1700000000, 1, 2, 0.5, 1.5]]), [(1700000000, 1.5)])
        self.assertEqual(q.parse_points([[1700000000, 7]]), [(1700000000, 7.0)])
        self.assertEqual(q.parse_points([{"x": 1700000000, "y": 3}]), [(1700000000, 3.0)])
        self.assertEqual(q.parse_points([[1700000000000, 4]]), [(1700000000, 4.0)])
        self.assertEqual(q.parse_points([[1700000001, None], [1700000000, 2]]), [(1700000000, 2.0)])

    def test_equity_series_selected(self):
        chart = {"name": "Strategy Equity", "series": {
            "Return": {"values": [[1700000000, 0.1]]},
            "Equity": {"values": [[1700000000, 10, 11, 9, 10.5]]},
        }}
        self.assertEqual(q.equity_points_from_chart(chart), [(1700000000, 10.5)])

    def test_empty_chart_raises(self):
        with self.assertRaises(q.QCError):
            q.equity_points_from_chart({"series": {"Equity": {"values": []}}})


class RulesTest(unittest.TestCase):
    def rule(self, op, threshold, metric="x"):
        return {"id": "r", "label": "r", "metric": metric, "op": op, "threshold": threshold}

    def test_operators(self):
        self.assertEqual(q.evaluate_rule(self.rule("<", 0.1), {"x": 0.0999})["result"], q.PASS)
        self.assertEqual(q.evaluate_rule(self.rule("<", 0.1), {"x": 0.1})["result"], q.FAIL)
        self.assertEqual(q.evaluate_rule(self.rule(">=", 0.6), {"x": 0.6})["result"], q.PASS)
        self.assertEqual(q.evaluate_rule(self.rule(">", -0.15), {"x": -0.15})["result"], q.FAIL)
        self.assertEqual(q.evaluate_rule(self.rule("~=", 1e7), {"x": 1.005e7})["result"], q.PASS)
        self.assertEqual(q.evaluate_rule(self.rule("~=", 1e7), {"x": 1e5})["result"], q.FAIL)

    def test_missing_metrics(self):
        self.assertEqual(q.evaluate_rule(self.rule("<", 1), None)["result"], q.ERROR)
        self.assertEqual(q.evaluate_rule(self.rule("<", 1), {})["result"], q.NOT_CHECKED)

    def test_guidelines_file(self):
        cfg = q.load_guidelines(blind_oos=["2026-08-01", "2026-10-01"])
        ids = [p["id"] for p in cfg["periods"]]
        self.assertEqual(ids, ["is", "oos_a", "oos_b", "oos_c", "stress_covid", "stress_liberation", "oos_blind"])
        self.assertEqual(cfg["starting_cash"], 10_000_000)
        self.assertEqual(q.load_guidelines(period_ids=["oos_a"])["periods"][0]["id"], "oos_a")
        with self.assertRaises(q.QCError):
            q.load_guidelines(period_ids=["nope"])
        with self.assertRaises(q.QCError):
            q.load_guidelines(blind_oos=["2026-10-01", "2026-08-01"])

    def test_parse_statistic(self):
        self.assertEqual(q.parse_statistic("1.234"), 1.234)
        self.assertEqual(q.parse_statistic("-0.5"), -0.5)
        self.assertAlmostEqual(q.parse_statistic("-12.5%"), -0.125)
        self.assertEqual(q.parse_statistic("$1,000.50"), 1000.5)
        self.assertIsNone(q.parse_statistic(None))
        self.assertIsNone(q.parse_statistic("n/a"))

    def test_sharpe_comes_from_quantconnect(self):
        pts = curve(date(2024, 1, 1), [100, 101, 100.5, 102, 101.8, 103])
        cfg = {"periods": [{"id": "p", "label": "P", "kind": "out_of_sample",
                            "start": "2024-01-01", "end": "2024-01-06"}],
               "rules": [{"id": "sharpe_ratio", "label": "Sharpe", "metric": "sharpe_ratio",
                          "op": ">=", "threshold": 0.6, "applies_to": ["out_of_sample"]}]}
        report = q.evaluate(cfg, {"p": {"equity": pts, "statistics": {"Sharpe Ratio": "0.412"}}})
        period = report["periods"][0]
        self.assertEqual(period["metrics"]["sharpe_ratio"], 0.412)
        self.assertEqual(period["metrics"]["sharpe_source"], "QuantConnect")
        self.assertGreater(period["metrics"]["computed_sharpe_ratio"], 0.6)
        self.assertEqual(period["checks"][0]["result"], q.FAIL)
        self.assertEqual(period["warnings"], [])

        fallback = q.evaluate(cfg, {"p": {"equity": pts, "statistics": {}}})["periods"][0]
        self.assertEqual(fallback["metrics"]["sharpe_source"], "computed")
        self.assertEqual(fallback["checks"][0]["result"], q.PASS)
        self.assertIn("no Sharpe Ratio", fallback["warnings"][0])

    def test_same_code_check(self):
        periods = [{"id": "a"}, {"id": "b"}]
        self.assertEqual(q.same_code_check(periods, {"a": {"code_hash": "h1"}, "b": {"code_hash": "h1"}})["result"], q.PASS)
        self.assertEqual(q.same_code_check(periods, {"a": {"code_hash": "h1"}, "b": {"code_hash": "h2"}})["result"], q.FAIL)
        self.assertEqual(q.same_code_check(periods, {})["result"], q.NOT_CHECKED)

    def test_coverage_warning(self):
        period = {"start": "2024-01-01", "end": "2024-07-01"}
        ok = {"first_date": "2024-01-02", "last_date": "2024-06-28"}
        self.assertEqual(q.coverage_warnings(period, ok), [])
        wrong = {"first_date": "2015-01-02", "last_date": "2019-12-31"}
        self.assertEqual(len(q.coverage_warnings(period, wrong)), 2)


class LiveCheckTest(unittest.TestCase):
    now = datetime(2026, 11, 9, 17, tzinfo=timezone.utc)

    def test_running_long_enough(self):
        deps = [{"deployId": "L-1", "launched": "2026-10-20T14:00:00Z", "status": "Running", "brokerage": "Paper"}]
        self.assertEqual(q.check_live(deps, 7, "live", now=self.now)["result"], q.PASS)

    def test_too_recent_or_missing(self):
        deps = [{"deployId": "L-1", "launched": "2026-11-05 14:00:00", "status": "Running"}]
        self.assertEqual(q.check_live(deps, 7, "live", now=self.now)["result"], q.FAIL)
        self.assertEqual(q.check_live([], 7, "live", now=self.now)["result"], q.FAIL)

    def test_submission_date_caps_window(self):
        deps = [{"deployId": "L-1", "launched": "2026-11-01T00:00:00Z", "status": "Running"}]
        self.assertEqual(q.check_live(deps, 7, "live", date(2026, 11, 5), now=self.now)["result"], q.FAIL)
        self.assertEqual(q.check_live(deps, 7, "live", date(2026, 11, 8), now=self.now)["result"], q.PASS)

    def test_uses_latest_deployment(self):
        deps = [{"deployId": "old", "launched": "2026-01-01T00:00:00Z", "stopped": "2026-01-03T00:00:00Z"},
                {"deployId": "new", "launched": "2026-10-01T00:00:00Z", "status": "Running"}]
        result = q.check_live(deps, 7, "live", now=self.now)
        self.assertEqual(result["result"], q.PASS)
        self.assertIn("new", result["detail"])


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class ClientTest(unittest.TestCase):
    def test_auth_headers(self):
        headers = q.auth_headers("42", "secret", timestamp=1700000000)
        self.assertEqual(headers["Timestamp"], "1700000000")
        decoded = base64.b64decode(headers["Authorization"].split()[1]).decode()
        expected = hashlib.sha256(b"secret:1700000000").hexdigest()
        self.assertEqual(decoded, f"42:{expected}")

    def test_retries_then_succeeds(self):
        calls = []

        def fake_urlopen(request, timeout):
            calls.append(request)
            if len(calls) == 1:
                raise urllib.error.HTTPError(request.full_url, 503, "busy", {}, io.BytesIO(b""))
            return FakeResponse(json.dumps({"success": True, "ok": 1}).encode())

        client = q.QCClient("1", "t", sleep=lambda s: None)
        with mock.patch("urllib.request.urlopen", fake_urlopen):
            self.assertEqual(client.post("authenticate")["ok"], 1)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0].get_method(), "POST")

    def test_unsuccessful_response_raises(self):
        body = json.dumps({"success": False, "errors": ["Project not found"]}).encode()
        client = q.QCClient("1", "t", sleep=lambda s: None)
        with mock.patch("urllib.request.urlopen", lambda r, timeout: FakeResponse(body)):
            with self.assertRaisesRegex(q.QCError, "Project not found"):
                client.post("files/read", {"projectId": 1})

    def test_401_is_reported_clearly(self):
        def fake_urlopen(request, timeout):
            raise urllib.error.HTTPError(request.full_url, 401, "no", {}, io.BytesIO(b""))

        client = q.QCClient("1", "t", sleep=lambda s: None)
        with mock.patch("urllib.request.urlopen", fake_urlopen):
            with self.assertRaisesRegex(q.QCError, "QC_USER_ID"):
                client.authenticate()


class FakeClient:
    """Stands in for QCClient: records file writes and returns a smooth equity curve per period."""

    def __init__(self, files, fail_period=None):
        self.files = {f["name"]: f["content"] for f in files}
        self.fail_period = fail_period
        self.backtests = 0
        self.period_configs = []

    def read_files(self, project_id):
        return [{"name": n, "content": c} for n, c in self.files.items()]

    def write_file(self, project_id, name, content):
        self.files[name] = content
        if name == q.PERIOD_FILE:
            self.period_configs.append(content)

    def compile(self, project_id):
        return "compile-1"

    def create_backtest(self, project_id, compile_id, name):
        self.backtests += 1
        return f"bt-{self.backtests}"

    def wait_backtest(self, project_id, backtest_id, timeout_s):
        if self.fail_period and f"PERIOD_ID = '{self.fail_period}'" in self.files[q.PERIOD_FILE]:
            raise q.QCError("Backtest failed: Runtime Error")
        return {"statistics": {"Sharpe Ratio": "1.1"}}

    def read_equity_chart(self, project_id, backtest_id, start, end):
        points, value, d = [], 10_000_000.0, start
        while d <= end:
            if d.weekday() < 5:
                points.append((ts(d), value))
                value *= 1.0004 if d.day % 3 else 0.9995
            d += timedelta(days=1)
        return points


STRATEGY = [{"name": "main.py", "content": "import period_config\nclass A: pass\n"}]


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name)
        self.cfg = q.load_guidelines()

    def tearDown(self):
        self.tmp.cleanup()

    def test_runs_every_period_with_its_dates(self):
        client = FakeClient(STRATEGY)
        with contextlib.redirect_stderr(io.StringIO()):
            results = q.run_all(client, 7, self.cfg, self.out)
        self.assertEqual(client.backtests, 6)
        self.assertIn("START = datetime(2015, 1, 1)", client.period_configs[0])
        self.assertIn("END = datetime(2026, 11, 1)", client.period_configs[3])
        self.assertIn("CASH = 10000000", client.period_configs[0])
        report = q.evaluate(self.cfg, results)
        same = next(s for s in report["summary"] if s["requirement"] == "same_code")
        self.assertEqual(same["result"], q.PASS)
        self.assertTrue(all(not p["warnings"] for p in report["periods"]))

    def test_cache_reused_until_code_changes(self):
        client = FakeClient(STRATEGY)
        with contextlib.redirect_stderr(io.StringIO()):
            q.run_all(client, 7, self.cfg, self.out)
            q.run_all(client, 7, self.cfg, self.out)
            self.assertEqual(client.backtests, 6)
            client.files["main.py"] += "# tweak\n"
            q.run_all(client, 7, self.cfg, self.out)
        self.assertEqual(client.backtests, 12)

    def test_backtest_error_is_reported_and_not_cached(self):
        client = FakeClient(STRATEGY, fail_period="oos_b")
        with contextlib.redirect_stderr(io.StringIO()):
            results = q.run_all(client, 7, self.cfg, self.out)
            report = q.evaluate(self.cfg, results)
            oos_b = next(p for p in report["periods"] if p["id"] == "oos_b")
            self.assertIn("Runtime Error", oos_b["error"])
            self.assertEqual(report["overall"], q.ERROR)
            self.assertEqual(q.exit_code(report), 2)
            client.fail_period = None
            q.run_all(client, 7, self.cfg, self.out)
        self.assertEqual(client.backtests, 7)

    def test_refuses_strategy_without_period_config(self):
        client = FakeClient([{"name": "main.py", "content": "self.set_start_date(2015, 1, 1)"}])
        with self.assertRaisesRegex(q.QCError, "period_config"):
            q.run_all(client, 7, self.cfg, self.out)

    def test_local_strategy_files(self):
        single = self.out / "my_algo.py"
        single.write_text("x = 1\n")
        self.assertEqual(q.local_strategy_files(single), [("main.py", "x = 1\n")])
        folder = self.out / "algo"
        folder.mkdir()
        (folder / "main.py").write_text("import helpers\n")
        (folder / "helpers.py").write_text("y = 2\n")
        (folder / "period_config.py").write_text("ignored\n")
        self.assertEqual([n for n, _ in q.local_strategy_files(folder)], ["helpers.py", "main.py"])


class OfflineReportTest(unittest.TestCase):
    def test_sample_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                code = q.main(["report", "--results", str(SAMPLE), "--out", tmp])
            report = json.loads((Path(tmp) / "report.json").read_text())
            self.assertTrue((Path(tmp) / "report.md").read_text().startswith("# QuantConnect guideline check"))

        self.assertEqual(code, 1)
        self.assertEqual(report["overall"], q.FAIL)
        summary = {s["requirement"]: s for s in report["summary"]}
        self.assertEqual(summary["sharpe_ratio"]["result"], q.FAIL)
        self.assertEqual(summary["sharpe_ratio"]["failing_periods"], ["oos_b"])
        self.assertEqual(summary["sharpe_ratio"]["values"]["oos_b"], -1.771)
        self.assertEqual(summary["drawdown_duration"]["failing_periods"], ["oos_b"])
        for requirement in ("starting_cash", "max_drawdown", "daily_volatility", "stress_return", "same_code"):
            self.assertEqual(summary[requirement]["result"], q.PASS, requirement)
        self.assertEqual(summary["live_paper_trading"]["result"], q.NOT_CHECKED)
        self.assertIn("Overall: FAIL", stdout.getvalue())

    def test_passing_subset_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            code = q.main(["report", "--results", str(SAMPLE), "--out", tmp, "--periods", "is", "oos_a"])
        self.assertEqual(code, 0)

    def test_missing_period_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            code = q.main(["report", "--results", str(SAMPLE), "--out", tmp, "--periods", "is", "oos_blind",
                           "--blind-oos", "2026-08-01", "2026-10-01"])
            report = json.loads((Path(tmp) / "report.json").read_text())
        self.assertEqual(code, 2)
        blind = next(p for p in report["periods"] if p["id"] == "oos_blind")
        self.assertEqual(blind["error"], "No backtest result for this period.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
