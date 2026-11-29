"""Run the monthly stock-level data study on a LEAN cloud node."""

import csv
import gzip
import json
import shutil
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from AlgorithmImports import DataNormalizationMode, Market, QCAlgorithm, Resolution, SecurityType, Symbol
from analyze import FACTORS as BASE_FACTORS, main as analyze_panel, ranks
from qc_extract import history, measure_batches, midnight, snapshot
from round6_study import ROUND6_FACTORS, QuarterlyHistory


class USStockFactorStudy(QCAlgorithm):
    def initialize(self):
        self.first = pd.Period(self.get_parameter("first") or "2015-01", "M")
        self.last = pd.Period(self.get_parameter("last") or "2015-12", "M")
        if self.last < self.first:
            raise ValueError("Last signal month must follow the first signal month")
        library = self.get_parameter("factor_library")
        self.expanded = library in {"round6", "combinations"}
        self.momentum_context = library == "profit_sma_context"
        self.moving_average_days = ()
        self.combinations = None
        if library in {"combinations", "profit_sma"}:
            from combinations import MOVING_AVERAGE_DAYS, CombinationStudy
            if library == "profit_sma":
                self.moving_average_days = MOVING_AVERAGE_DAYS
            self.combinations = CombinationStudy(self.moving_average_days)
        elif self.momentum_context:
            from ma_context import MovingAverageContexts
            self.moving_average_days = (200,)
            self.combinations = MovingAverageContexts()
        self.months_per_batch = 12 if self.combinations is not None else 6
        if self.moving_average_days:
            start = (self.first + 2).start_time.to_pydatetime()
        else:
            start = (self.first - (30 if self.expanded else 14)).start_time.to_pydatetime()
        stop = (self.last + 2).start_time.to_pydatetime() + timedelta(days=25)
        self.set_start_date(start.year, start.month, start.day)
        self.set_end_date(stop.year, stop.month, stop.day)
        self.settings.daily_precise_end_time = True
        security = self.add_equity("VTI", Resolution.DAILY)
        self.market = security.symbol
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol if self.expanded else None
        self.quarterly = QuarterlyHistory() if self.expanded else None
        self.exchange_hours = security.exchange.hours
        self.fiscal_history = defaultdict(dict)
        self.chunks = []
        self.coverage_audit = []
        self.return_audit = []
        self.pending = []
        self.measurement = None
        self.analysis_dir = None
        self.analysis_offset = 0
        self.factors = ROUND6_FACTORS if self.expanded else BASE_FACTORS
        self.filing_checks = {}
        self.detailed_log = self.last.ordinal - self.first.ordinal < 12
        self.schedule.on(
            self.date_rules.month_start(self.market),
            self.time_rules.after_market_open(self.market, 60),
            self.collect_month,
        )
        self.schedule.on(
            self.date_rules.every_day(self.market),
            self.time_rules.after_market_open(self.market, 90),
            self.process_study_work,
        )

    def collect_month(self):
        month = pd.Period(self.time, "M") - 2
        if self.momentum_context:
            lookback_months = 13
        elif self.moving_average_days:
            lookback_months = 11
        else:
            lookback_months = 13 if self.expanded and month >= self.first else 4
        start = (month - lookback_months).start_time.date()
        bench = history(qb=self, symbols=[self.market], start=start, end=self.time.date(),
                        mode=DataNormalizationMode.ADJUSTED)[self.market]["close"].sort_index()
        market_days = [
            stamp.date()
            for stamp in pd.date_range(start, self.time.date() - timedelta(days=1))
            if self.exchange_hours.is_date_open(midnight(stamp.date()))
        ]
        if list(bench.index) != market_days:
            raise ValueError(f"Incomplete VTI session history for {month}")
        signal = max(day for day in market_days if pd.Period(day, "M") == month)
        audit = Counter()
        sample = {} if str(month) in {"2015-05", "2015-06", "2015-07"} else None
        fiscal = self.fiscal_history if month >= self.first - 16 else defaultdict(dict)
        if self.moving_average_days:
            fiscal = None
        stocks = snapshot(self, signal, fiscal, audit, sample, keep_fundamentals=self.expanded)
        if self.quarterly is not None:
            self.quarterly.observe(stocks, midnight(signal).replace(hour=16), score=month >= self.first)
        if month < self.first:
            return
        end = max(day for day in market_days if pd.Period(day, "M") == month + 1)
        self.pending.append((month, signal, end, bench, stocks, audit))
        if sample is not None:
            self.filing_checks[month] = sample
        if month.month % self.months_per_batch == 0 or month == self.last:
            if self.measurement is not None:
                raise ValueError("A prior batch is still pending")
            self.measurement = measure_batches(
                self, self.pending, self.spy, self.moving_average_days, self.momentum_context)

    def process_study_work(self):
        # Limit each scheduled callback's work to stay within LEAN's time-step limit.
        if self.measurement is not None:
            for _ in range(5):
                try:
                    next(self.measurement)
                except StopIteration as done:
                    for window, panel in zip(self.pending, done.value, strict=True):
                        self.record_month(window, panel)
                    self.pending.clear()
                    self.measurement = None
                    break
            return
        if self.combinations is not None or not self.coverage_audit or self.coverage_audit[-1]["month"] != str(self.last):
            return
        if self.analysis_dir is None:
            self.analysis_dir = TemporaryDirectory()
            panel = Path(self.analysis_dir.name) / "panel.csv"
            pd.concat(self.chunks, ignore_index=True).to_csv(panel, index=False)
            self.chunks.clear()
        elif self.analysis_offset < len(self.factors):
            self.analyze_panel_batch(Path(self.analysis_dir.name), self.analysis_offset)
            self.analysis_offset += 3

    def record_month(self, window, panel):
        month, signal, end, _, stocks, audit = window
        coverage = dict(
            month=str(month), signal_date=str(signal), outcome_end=str(end),
            market_return=float(panel.iloc[0]["market_return"]), eligible=len(stocks), **audit)
        self.coverage_audit.append(coverage)
        rows = panel.to_dict("records")
        if self.combinations is None:
            self.chunks.append(panel)
        else:
            self.combinations.observe(month, coverage["market_return"], rows)
        cap_ranks = ranks({i: row["market_cap"] for i, row in enumerate(rows) if row["market_cap"] > 0})
        by_size = defaultdict(Counter)
        for i, row in enumerate(rows):
            size = ("small", "mid", "large")[int(3 * cap_ranks[i])] if i in cap_ranks else "unknown"
            by_size[size][row["return_status"]] += 1
        return_status = dict(month=str(month), sizes=by_size)
        self.return_audit.append(return_status)
        if self.detailed_log:
            self.log("STUDY_COVERAGE " + json.dumps(coverage))
            self.log("STUDY_RETURNS " + json.dumps(return_status))
        elif month.month == 12:
            self.log(f"STUDY_PROGRESS completed through {month}")
        sample = self.filing_checks.pop(month, None)
        if sample is not None:
            for symbol, row in stocks.items():
                if symbol.value in {"LO", "NFLX"}:
                    sample.setdefault(symbol.value, {})["return_status"] = row["return_status"]
            if str(month) == "2015-06":
                netflix = Symbol.create("NFLX", SecurityType.EQUITY, Market.USA)
                split_day = midnight(signal).replace(month=7, day=15).date()
                split_start, split_end = split_day - timedelta(days=1), split_day + timedelta(days=1)
                ratios = []
                for mode in (DataNormalizationMode.RAW, DataNormalizationMode.ADJUSTED):
                    close = history(self, [netflix], split_start, split_end, mode)[netflix]["close"]
                    ratios.append(float(close.at[split_day] / close.at[split_start]))
                sample.setdefault("NFLX", {})["split_adjusted"] = abs(7 * ratios[0] - ratios[1]) < 0.0001
            self.log("STUDY_CHECK " + json.dumps(dict(month=str(month), checks=sample)))

    def on_end_of_algorithm(self):
        observed = [row["month"] for row in self.coverage_audit]
        expected = list(map(str, pd.period_range(self.first, self.last, freq="M")))
        if observed != expected:
            raise ValueError(f"Missing signal months. Expected {expected}, observed {observed}")
        if self.combinations is None and (self.analysis_dir is None or self.analysis_offset < len(self.factors)):
            raise ValueError("The factor analysis was still pending when the run ended")
        counts = Counter()
        for row in self.coverage_audit:
            counts.update({k: v for k, v in row.items() if isinstance(v, int)})
        sizes = defaultdict(Counter)
        for row in self.return_audit:
            for size, statuses in row["sizes"].items():
                sizes[size].update(statuses)
        self.log("STUDY_AUDIT_SUMMARY " + json.dumps(dict(
            counts=counts, sizes=sizes, first=self.coverage_audit[0]["signal_date"],
            last=self.coverage_audit[-1]["outcome_end"],
            eligible_min=min(row["eligible"] for row in self.coverage_audit),
            eligible_max=max(row["eligible"] for row in self.coverage_audit),
            up=sum(row["market_return"] > 0 for row in self.coverage_audit),
            down=sum(row["market_return"] < 0 for row in self.coverage_audit))))
        if self.combinations is not None:
            self.publish_combinations(len(observed))
            return
        with self.analysis_dir as directory:
            folder = Path(directory)
            (folder / "audit.json").write_text(json.dumps({
                "coverage": self.coverage_audit, "returns_by_size": self.return_audit,
            }))
            for name in ("correlations", "downside"):
                with (folder / f"{name}.csv").open(newline="") as source:
                    for row in csv.DictReader(source):
                        if row.get("size", "all") == "all":
                            self.log(f"STUDY_{name.upper()} " + json.dumps(row, separators=(",", ":")))
            self.log(f"STUDY_COMPLETE months={len(observed)}")
            for filename in ("per_stock.csv", "coverage.csv", "downside.csv", "audit.json"):
                key = f"{self.project_id}/us_stock_factors/{self.algorithm_id}/{filename}.gz"
                try:
                    if self.object_store.save_bytes(key, gzip.compress((folder / filename).read_bytes())):
                        self.log(f"STUDY_ARTIFACT {key}")
                except Exception as exc:
                    self.log(f"STUDY_ARTIFACT_ERROR {filename} {type(exc).__name__}")

    def publish_combinations(self, months):
        downside, correlations, coverage = self.combinations.results()
        for label, rows in (("DOWNSIDE", downside), ("CORRELATION", correlations), ("COVERAGE", coverage)):
            for row in rows:
                self.log(f"COMBO_{label} " + json.dumps(row, separators=(",", ":")))
        self.log(f"STUDY_COMPLETE months={months}")
        key = f"{self.project_id}/us_stock_factors/{self.algorithm_id}/combinations.json.gz"
        result = {"downside": downside, "correlations": correlations, "coverage": coverage,
                  "monthly": self.combinations.monthly}
        try:
            if self.object_store.save_bytes(key, gzip.compress(json.dumps(result).encode())):
                self.log(f"STUDY_ARTIFACT {key}")
        except Exception as exc:
            self.log(f"STUDY_ARTIFACT_ERROR combinations.json {type(exc).__name__}")

    def analyze_panel_batch(self, folder, start):
        filenames = ("per_stock.csv", "coverage.csv", "downside.csv", "correlations.csv", "monthly.csv")
        batch = folder / "batch"
        analyze_panel(folder / "panel.csv", batch, self.factors[start:start+3])
        for filename in filenames:
            with (batch / filename).open(newline="") as source:
                if start:
                    next(source)
                with (folder / filename).open("a", newline="") as target:
                    shutil.copyfileobj(source, target)
