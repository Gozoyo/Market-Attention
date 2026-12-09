"""Independent contract tests; synthetic reports only, no performance/data access.

Run: python -m unittest -v test_quality
These tests assert the frozen protocol, rather than copy implementation details.
"""
import copy
from datetime import datetime, timedelta
import unittest

from quality import quality_factors, eligible_snapshot, unique_membership


SIGNAL = datetime(2019, 7, 1, 16)


def report(statement, period="2018-12-31", filed="2019-02-15",
           asof="2019-03-01", window="12M", **values):
    return dict(statement=statement, period=period, filed=filed,
                asof=asof, window=window, **values)


def valid_reports():
    return [
        report("income", net_income=15, gross_profit=40),
        report("cashflow", operating_cash_flow=20),
        report("balance", total_assets=110),
        report("balance", period="2017-12-31", filed="2018-02-15",
               asof="2018-03-01", total_assets=90),
    ]


class AnnualQualityContract(unittest.TestCase):
    def test_expected_annual_factors_and_lineage(self):
        result = quality_factors(valid_reports(), SIGNAL)
        self.assertTrue(result["valid"])
        self.assertAlmostEqual(result["roa"], .15)
        self.assertAlmostEqual(result["gpa"], 40/110)
        self.assertAlmostEqual(result["accr"], .05)
        self.assertEqual(result["period"], "2018-12-31")
        self.assertEqual(result["prior_asset_period"], "2017-12-31")
        self.assertEqual(len(result["lineage"]), 4)

    def test_future_revisions_cannot_change_signal(self):
        records = valid_reports()
        expected = quality_factors(records, SIGNAL)
        future = [report("income", filed="2019-07-15", asof="2019-08-01",
                         net_income=1000, gross_profit=2000),
                  report("cashflow", filed="2019-07-15", asof="2019-08-01",
                         operating_cash_flow=-1000),
                  report("balance", filed="2019-07-15", asof="2019-08-01",
                         total_assets=1),
                  report("income", period="2019-12-31", filed="2020-02-15",
                         asof="2020-03-01", net_income=900, gross_profit=900)]
        self.assertEqual(quality_factors(records + future, SIGNAL), expected)

    def test_past_query_cannot_admit_future_filing(self):
        records = valid_reports()
        records.append(report("income", filed="2019-07-15", asof="2019-06-01",
                              net_income=999, gross_profit=999))
        self.assertEqual(quality_factors(records, SIGNAL),
                         quality_factors(valid_reports(), SIGNAL))

    def test_different_annual_cashflow_period_is_rejected(self):
        records = valid_reports()
        records[1]["period"] = "2018-09-30"
        result = quality_factors(records, SIGNAL)
        self.assertFalse(result["valid"])
        self.assertEqual(result["reason"], "missing_aligned_annual_cashflow")

    def test_quarter_cashflow_cannot_replace_annual_cashflow(self):
        records = valid_reports()
        records[1]["window"] = "3M"
        self.assertFalse(quality_factors(records, SIGNAL)["valid"])

    def test_latest_quarter_assets_do_not_replace_annual_endpoint(self):
        records = valid_reports()
        records[2] = report("balance", period="2019-03-31", filed="2019-05-01",
                            asof="2019-06-01", window="3M", total_assets=120)
        result = quality_factors(records, SIGNAL)
        self.assertFalse(result["valid"])
        self.assertEqual(result["reason"], "missing_aligned_current_assets")

    def test_quarter_assets_with_exact_annual_endpoint_are_allowed(self):
        records = valid_reports()
        records[2]["window"] = "3M"
        self.assertTrue(quality_factors(records, SIGNAL)["valid"])

    def test_unsupported_balance_window_cannot_supply_endpoint(self):
        records = valid_reports()
        records[2]["window"] = "6M"
        self.assertFalse(quality_factors(records, SIGNAL)["valid"])

    def test_missing_previous_assets_are_rejected(self):
        result = quality_factors(valid_reports()[:-1], SIGNAL)
        self.assertFalse(result["valid"])
        self.assertEqual(result["reason"], "missing_or_ambiguous_prior_assets")

    def test_two_distinct_previous_year_endpoints_are_ambiguous(self):
        records = valid_reports() + [report(
            "balance", period="2018-01-31", filed="2018-03-15",
            asof="2018-04-01", total_assets=95)]
        result = quality_factors(records, SIGNAL)
        self.assertFalse(result["valid"])
        self.assertEqual(result["prior_candidates"], 2)

    def test_latest_valid_revision_is_used_only_when_available(self):
        records = valid_reports() + [report(
            "balance", filed="2019-05-01", asof="2019-06-01", total_assets=130)]
        result = quality_factors(records, SIGNAL)
        self.assertTrue(result["valid"])
        self.assertEqual(result["current_assets"], 130)
        self.assertAlmostEqual(result["roa"], 15/110)
        self.assertEqual(quality_factors(records, datetime(2019,4,1)),
                         quality_factors(valid_reports(), datetime(2019,4,1)))

    def test_latest_invalid_assets_must_not_resurrect_older_value(self):
        for value in [None, 0, -1, float("nan"), float("inf")]:
            with self.subTest(value=value):
                records = valid_reports() + [report(
                    "balance", filed="2019-05-01", asof="2019-06-01",
                    total_assets=value)]
                self.assertFalse(quality_factors(records, SIGNAL)["valid"],
                                 "Latest invalid asset observation must make quality ineligible")

    def test_latest_invalid_prior_assets_must_not_resurrect_older_value(self):
        records = valid_reports() + [report(
            "balance", period="2017-12-31", filed="2019-05-01",
            asof="2019-06-01", total_assets=0)]
        self.assertFalse(quality_factors(records, SIGNAL)["valid"])

    def test_negative_profit_is_rankable_not_excluded(self):
        records = valid_reports()
        records[0].update(net_income=-10, gross_profit=-5)
        result = quality_factors(records, SIGNAL)
        self.assertTrue(result["valid"])
        self.assertAlmostEqual(result["roa"], -.1)
        self.assertAlmostEqual(result["gpa"], -5/110)
        self.assertAlmostEqual(result["accr"], .3)

    def test_asset_business_requires_no_industrial_gp_or_ocf(self):
        records = valid_reports()
        records = [r for r in records if r["statement"] != "cashflow"]
        records[0].update(net_income=-10, gross_profit=None)
        result = quality_factors(records, SIGNAL, asset_business=True)
        self.assertTrue(result["valid"])
        self.assertEqual(result["metric"], "roa")
        self.assertAlmostEqual(result["roa"], -.1)
        self.assertIsNone(result["gpa"])
        self.assertIsNone(result["accr"])
        self.assertFalse(quality_factors(records, SIGNAL, asset_business=False)["valid"])

    def test_missing_net_income_is_ineligible_for_both_contracts(self):
        records = valid_reports()
        records[0]["net_income"] = None
        for asset in (False, True):
            self.assertFalse(quality_factors(records, SIGNAL, asset_business=asset)["valid"])

    def test_stale_annual_income(self):
        period = datetime(2018,12,31)
        self.assertTrue(quality_factors(valid_reports(), period+timedelta(days=550))["valid"])
        result = quality_factors(valid_reports(), period+timedelta(days=551))
        self.assertFalse(result["valid"])
        self.assertEqual(result["reason"], "stale_annual_income")

    def test_latest_annual_income_missing_factor_does_not_fall_back(self):
        records = valid_reports()
        records[0]["net_income"] = None
        records.extend([report("income", period="2017-12-31", filed="2018-02-15",
                               asof="2018-03-01", net_income=10, gross_profit=30),
                        report("cashflow", period="2017-12-31", filed="2018-02-15",
                               asof="2018-03-01", operating_cash_flow=12),
                        report("balance", period="2016-12-31", filed="2017-02-15",
                               asof="2017-03-01", total_assets=80)])
        self.assertFalse(quality_factors(records, SIGNAL)["valid"])

    def test_no_mutation_and_input_order_invariance(self):
        records = valid_reports()
        original = copy.deepcopy(records)
        expected = quality_factors(records, SIGNAL)
        self.assertEqual(records, original)
        self.assertEqual(quality_factors(list(reversed(records)), SIGNAL), expected)


class MembershipContract(unittest.TestCase):
    def test_lag_boundary_excludes_future_and_too_recent_files(self):
        boundary = SIGNAL - timedelta(days=7)
        records = [dict(time=boundary.isoformat(), members=["old"]),
                   dict(time=(boundary+timedelta(seconds=1)).isoformat(), members=["too_recent"]),
                   dict(time=(SIGNAL+timedelta(days=3)).isoformat(), members=["future"])]
        chosen, status = eligible_snapshot(records, SIGNAL)
        self.assertEqual(status, "valid")
        self.assertEqual(chosen["members"], ["old"])

    def test_no_past_snapshot_means_missing_not_backfill(self):
        chosen, status = eligible_snapshot([dict(time=SIGNAL.isoformat(), members=["x"])], SIGNAL)
        self.assertIsNone(chosen)
        self.assertEqual(status, "missing")

    def test_stale_snapshot_boundary(self):
        accepted = dict(time=(SIGNAL-timedelta(days=62)).isoformat(), members=["x"])
        self.assertEqual(eligible_snapshot([accepted], SIGNAL)[1], "valid")
        rejected = dict(time=(SIGNAL-timedelta(days=63)).isoformat(), members=["x"])
        self.assertEqual(eligible_snapshot([rejected], SIGNAL), (None, "stale"))

    def test_sid_intersection_overlap_and_duplicate_counting(self):
        accepted, counts = unique_membership(
            ["A SID", "B SID", "C SID", "D SID"],
            {"XLK": ["A SID", "A SID", "B SID", "NOT IN SPY"],
             "XLC": ["B SID", "C SID"]})
        self.assertEqual(accepted, {"A SID": "XLK", "C SID": "XLC"})
        self.assertEqual(counts, {"overlap": 1, "unmapped": 1})

    def test_all_ambiguous_and_no_sector_cases(self):
        self.assertEqual(unique_membership(["A"], {"XLF": ["A"], "XLRE": ["A"]}),
                         ({}, {"overlap": 1, "unmapped": 0}))
        self.assertEqual(unique_membership(["A", "B"], {}),
                         ({}, {"overlap": 0, "unmapped": 2}))


if __name__ == "__main__":
    unittest.main()
