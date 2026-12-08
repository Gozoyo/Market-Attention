"""Analyse accepted native A/B/C/D/EW accounts; no fitting or backtest calls.

Run `python -B analysis.py --self-test` before data arrives. Formal outputs are
gated by all five official receipts AND audit/native/<case>/receipt.json PASS.
Default inputs: data/A.json and data/receipt_A.json (likewise B,C,D,EW).
"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import math
import tempfile
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
CASES = ("A", "B", "C", "D", "EW")
MAIN_CASES = CASES[:4]
CONTRAST_NAMES = ("B-A", "D-C", "C-A", "D-B", "D-B-C+A")
CONTRAST = np.array([[-1, 1, 0, 0], [0, 0, -1, 1], [-1, 0, 1, 0],
                     [0, -1, 0, 1], [1, -1, -1, 1]], dtype=float)
PERIODS = [("full_2010_2019_with_fallback", "2010-01-01", "2019-12-31"),
           ("fallback_2010_2014", "2010-01-01", "2014-12-31"),
           ("primary_2015_2019_continuous", "2015-01-01", "2019-12-31")]
PERIODS += [(str(y), f"{y}-01-01", f"{y}-12-31") for y in range(2015, 2020)]
PRIMARY = PERIODS[2][0]
BLOCKS, REPLICATES, SEED = (21, 63), 2000, 58510


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sharpe(returns, bil, axis=0):
    excess = np.asarray(returns) - np.asarray(bil)
    mean, std = excess.mean(axis=axis), excess.std(axis=axis, ddof=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = np.where(std > 0, mean / std * np.sqrt(252), np.nan)
    return result


def drawdown_details(nav, anchor_nav, anchor_date):
    """Local-window peak incl. actual prior close; dates, not 30-day months.

    Equal highs recover/reset the peak date. The last unfinished episode is
    right-censored even if an older completed episode remains the longest.
    """
    peak, peak_date, active = float(anchor_nav), pd.Timestamp(anchor_date), False
    deepest, episodes = 0.0, []
    for date, value in nav.items():
        date, value = pd.Timestamp(date), float(value)
        if value >= peak:
            if active:
                episodes.append(dict(peak_date=str(peak_date.date()), end_date=str(date.date()),
                                     calendar_days=(date-peak_date).days, censored=False))
            peak, peak_date, active = value, date, False
        else:
            active = True
            deepest = max(deepest, 1-value/peak)
    if active:
        end = pd.Timestamp(nav.index[-1])
        episodes.append(dict(peak_date=str(peak_date.date()), end_date=str(end.date()),
                             calendar_days=(end-peak_date).days, censored=True))
    longest = max(episodes, key=lambda e: (e["calendar_days"], e["censored"])) if episodes else dict(
        peak_date=None, end_date=None, calendar_days=0, censored=False)
    tail = episodes[-1] if active else None
    return dict(maxdd_pct=100*deepest, longest_calendar_days=longest["calendar_days"],
                longest_peak_date=longest["peak_date"], longest_end_date=longest["end_date"],
                longest_censored=longest["censored"], terminal_underwater=active,
                terminal_underwater_calendar_days=tail["calendar_days"] if tail else 0,
                terminal_underwater_peak_date=tail["peak_date"] if tail else None)


def account_frames(account):
    daily = pd.DataFrame(account["daily"]).copy()
    daily.index = pd.DatetimeIndex(pd.to_datetime(daily.pop("date")), name="date")
    if daily.index.has_duplicates or not daily.index.is_monotonic_increasing:
        raise ValueError("Account daily dates must be sorted/unique")
    keys = ["nav", "cash", "equity", "bil", "fees", "funding"]
    if not np.isfinite(daily[keys].to_numpy(float)).all() or (daily.nav <= 0).any():
        raise ValueError("Invalid native daily numbers")
    daily["prior_nav"] = daily.nav.shift(1).fillna(float(account["initial_cash"]))
    daily["return_net"] = daily.nav / daily.prior_nav - 1
    daily["fee_increment"] = daily.fees.diff().fillna(daily.fees.iloc[0])
    daily["funding_increment"] = daily.funding.diff().fillna(daily.funding.iloc[0])
    if (daily[["fee_increment", "funding_increment"]] < -1e-7).any().any():
        raise ValueError("Cumulative costs decrease")
    fills = pd.DataFrame(account["fills"]).copy()
    if fills.empty:
        fills = pd.DataFrame(columns=["date", "ticker", "quantity", "price", "fee", "notional"])
    fills["date"] = pd.to_datetime(fills["date"])
    for k in ("quantity", "price", "fee", "notional"):
        fills[k] = fills[k].astype(float)
    if not np.isfinite(fills[["quantity", "price", "fee", "notional"]].to_numpy(float)).all():
        raise ValueError("Invalid native fill numbers")
    if not fills.date.isin(daily.index).all():
        raise ValueError("Fill is outside observed native sessions")
    if not np.allclose(fills.notional, (fills.quantity*fills.price).abs(), rtol=1e-12, atol=1e-6):
        raise ValueError("Fill notional does not match actual quantity and price")
    fee_by_date = fills.groupby("date").fee.sum().reindex(daily.index, fill_value=0.)
    if not np.allclose(fee_by_date, daily.fee_increment, rtol=1e-10, atol=1e-5):
        raise ValueError("Fill fees do not match native daily cumulative increments")
    fills["prior_nav"] = fills.date.map(daily.prior_nav)
    fills["half_turnover"] = fills.notional / (2*fills.prior_nav)
    fills["is_equity"] = ~fills.ticker.isin(["BIL", "SPY"])
    return daily, fills


def period_metrics(daily, fills, bil_returns, case, label, start, end):
    z = daily.loc[start:end]
    if z.empty:
        raise ValueError(f"Missing period {label}")
    rf = bil_returns.reindex(z.index)
    if rf.isna().any():
        raise ValueError("Missing matched BIL daily return")
    n = len(z)
    pos = daily.index.get_loc(z.index[0])
    anchor_date = daily.index[pos-1] if pos else pd.Timestamp(start)
    anchor = float(z.prior_nav.iloc[0])
    total = float(z.nav.iloc[-1]/anchor - 1)
    f = fills.loc[fills.date.between(z.index[0], z.index[-1])]
    initial_day = fills.date.min() if len(fills) else pd.NaT
    non_initial = f.loc[f.date != initial_day]
    annualize = 252/n
    row = dict(case=case, period=label, first_session=str(z.index[0].date()),
               last_session=str(z.index[-1].date()), sessions=n,
               anchor_date=str(anchor_date.date()), anchor_nav=anchor,
               final_nav=float(z.nav.iloc[-1]), return_pct=total*100,
               cagr_252_pct=((1+total)**annualize-1)*100,
               sharpe_bil=float(sharpe(z.return_net.to_numpy(), rf.to_numpy())),
               daily_vol_pct=float(z.return_net.std(ddof=1)*100),
               trade_days=int(f.date.nunique()), fills=len(f),
               trade_fees_usd=float(z.fee_increment.sum()), funding_usd=float(z.funding_increment.sum()),
               avg_equity_pct=float((z.equity/z.nav).mean()*100),
               avg_bil_pct=float((z.bil/z.nav).mean()*100),
               negative_cash_days=int((z.cash < 0).sum()),
               minimum_cash_pct=float((z.cash/z.nav).min()*100),
               traded_notional_usd=float(f.notional.sum()),
               half_turnover_annualized=float(f.half_turnover.sum()*annualize),
               equity_half_turnover_annualized=float(f.loc[f.is_equity, "half_turnover"].sum()*annualize),
               ex_initial_half_turnover_annualized=float(non_initial.half_turnover.sum()*annualize),
               equity_ex_initial_half_turnover_annualized=float(non_initial.loc[non_initial.is_equity, "half_turnover"].sum()*annualize),
               initial_deployment_date=str(initial_day.date()) if pd.notna(initial_day) else None,
               initial_deployment_in_period=bool(pd.notna(initial_day) and initial_day in z.index))
    row.update(drawdown_details(z.nav, anchor, anchor_date))
    return row


def paired_bootstrap(returns, bil_returns, block_length, replicates=REPLICATES, seed=SEED):
    """One-layer paired circular blocks, fixed SD scaling, five max deviations.

    Sharpe is recomputed for each ACCOUNT on every common resample, then the
    five predetermined linear contrasts are applied. It is never Sharpe of the
    daily long-short spread. No model or trade is refitted during resampling.
    """
    r = np.asarray(returns, float)
    rf = np.asarray(bil_returns, float)
    if r.ndim != 2 or r.shape[1] != 4 or rf.shape != (len(r),):
        raise ValueError("Expected synchronized n-by-four accounts and n BIL returns")
    if not np.isfinite(r).all() or not np.isfinite(rf).all() or len(r) < block_length:
        raise ValueError("Insufficient or non-finite paired bootstrap input")
    point = CONTRAST @ sharpe(r, rf[:, None], axis=0)
    if not np.isfinite(point).all():
        raise ValueError("Undefined observed account Sharpe")
    rng = np.random.default_rng(seed)
    n = len(r); blocks = math.ceil(n/block_length)
    bootstrap = np.empty((replicates, len(CONTRAST)))
    for lo in range(0, replicates, 128):
        size = min(128, replicates-lo)
        starts = rng.integers(0, n, size=(size, blocks))
        ix = ((starts[..., None]+np.arange(block_length)) % n).reshape(size, -1)[:, :n]
        s = sharpe(r[ix], rf[ix, None], axis=1)
        bootstrap[lo:lo+size] = s @ CONTRAST.T
    if not np.isfinite(bootstrap).all():
        raise ValueError("Undefined account Sharpe in bootstrap replicate")
    sd = bootstrap.std(axis=0, ddof=1)
    degenerate = sd <= 1e-12
    if np.any(degenerate & ((np.abs(point) > 1e-12) | (np.max(np.abs(bootstrap), axis=0) > 1e-12))):
        raise ValueError("Nonzero degenerate contrast requires separate explanation")
    z = np.zeros_like(bootstrap)
    z[:, ~degenerate] = (bootstrap[:, ~degenerate]-point[~degenerate]) / sd[~degenerate]
    cutoff = float(np.quantile(np.max(np.abs(z), axis=1), .95))
    halfwidth = cutoff*sd
    halfwidth[degenerate] = 0
    point[degenerate] = 0
    rows = []
    for j, name in enumerate(CONTRAST_NAMES):
        rows.append(dict(contrast=name, block_length=block_length, delta_sharpe=float(point[j]),
                         simultaneous_lower=float(point[j]-halfwidth[j]),
                         simultaneous_upper=float(point[j]+halfwidth[j]),
                         bootstrap_sd=float(sd[j]), cutoff=cutoff,
                         degenerate_zero_contrast=bool(degenerate[j]), replicates=replicates, seed=seed))
    return rows


def verify_account_hash_pin(account_path, official, accepted, case):
    """Keep official completion unchanged; bind a later archive pin if needed.

    ObjectStore replication may finish after the official completion receipt.
    The independent native acceptance must pin both actual account bytes and
    the separate archive receipt. Never insert an invented official field.
    """
    digest = sha(account_path)
    if accepted.get("account_sha256") != digest:
        raise ValueError(f"{case} account bytes differ from native acceptance")
    if "account_sha256" in official:
        if official["account_sha256"] != digest:
            raise ValueError(f"{case} official account SHA mismatch")
        return digest, None
    archive_path = account_path.parent/f"export_receipt_{case}.json"
    archive = load_json(archive_path)
    archive_digest = sha(archive_path)
    if accepted.get("export_receipt_sha256") != archive_digest:
        raise ValueError(f"{case} independent archive receipt is not acceptance-pinned")
    if (archive.get("raw_sha256") != digest or archive.get("case") != case
            or archive.get("output_key") != official["parameters"]["output_key"]):
        raise ValueError(f"{case} independent account SHA/case/key mismatch")
    return digest, archive_digest


def verified_accounts(root, data_dir, receipt_dir):
    manifest = load_json(root/"manifest_frozen.json")
    input_hash = sha(root/"input.json")
    if manifest["input_sha"] != input_hash:
        raise ValueError("Frozen input hash changed")
    for name, digest in manifest["files"].items():
        if sha(root/name) != digest:
            raise ValueError(f"Frozen source changed: {name}")
    result, provenance = {}, {}
    for case in CASES:
        p = data_dir/f"{case}.json"
        official_path = receipt_dir/f"receipt_{case}.json"
        acceptance_path = root/f"audit/native/{case}/receipt.json"
        account, official, accepted = load_json(p), load_json(official_path), load_json(acceptance_path)
        if accepted["status"] != "PASS_native_internal_account_and_frozen_policy":
            raise ValueError(f"{case} native acceptance is not PASS")
        if account["case"] != case or official["case"] != case or accepted["case"] != case:
            raise ValueError(f"{case} case identity mismatch")
        digest, archive_receipt_hash = verify_account_hash_pin(p, official, accepted, case)
        if not (accepted["official_receipt_sha256"] == sha(official_path)
                and accepted["input_sha256"] == account["input_sha"] == input_hash
                and accepted["frozen_manifest_sha256"] == sha(root/"manifest_frozen.json")):
            raise ValueError(f"{case} acceptance provenance mismatch")
        if official["status"] != "Completed." or official["backtest_id"] != accepted["backtest_id"]:
            raise ValueError(f"{case} official completion mismatch")
        if accepted["analysis_run_purpose"] != "development_full" or account["rejected_orders"]:
            raise ValueError(f"{case} is not the accepted full development run")
        result[case] = account
        provenance[case] = dict(account_sha256=digest, official_receipt_sha256=sha(official_path),
                                acceptance_sha256=sha(acceptance_path), backtest_id=official["backtest_id"],
                                export_receipt_sha256=archive_receipt_hash)
    return result, provenance


def make_effects(results, paired, intervals):
    metrics = dict(return_pct="delta_return_pp", cagr_252_pct="delta_cagr_pp",
                   sharpe_bil="delta_sharpe", maxdd_pct="delta_mdd_pp", daily_vol_pct="delta_daily_vol_pp",
                   longest_calendar_days="delta_longest_calendar_days", trade_fees_usd="delta_trade_fees_usd",
                   funding_usd="delta_funding_usd", avg_equity_pct="delta_avg_equity_pp",
                   half_turnover_annualized="delta_half_turnover_annualized")
    ci = {(r["contrast"], r["block_length"]): r for r in intervals}
    rows = []
    for label, start, end in PERIODS:
        subset = results.loc[results.period == label].set_index("case").loc[list(MAIN_CASES)]
        z = paired.loc[start:end]
        for j, name in enumerate(CONTRAST_NAMES):
            out = dict(period=label, contrast=name, inference_scope="primary_5_contrasts" if label==PRIMARY else "descriptive_only")
            for source, output in metrics.items():
                out[output] = float(CONTRAST[j] @ subset[source].to_numpy(float))
            out["mean_daily_return_contrast_bp"] = float((z.loc[:, MAIN_CASES].to_numpy() @ CONTRAST[j]).mean()*10000)
            for length in BLOCKS:
                if label == PRIMARY:
                    cc = ci[name, length]
                    if not np.isclose(out["delta_sharpe"], cc["delta_sharpe"], atol=1e-12, rtol=1e-12):
                        raise ValueError("Bootstrap point and reported Sharpe contrast differ")
                    out[f"sharpe_simultaneous_lower_{length}"] = cc["simultaneous_lower"]
                    out[f"sharpe_simultaneous_upper_{length}"] = cc["simultaneous_upper"]
                    out[f"sharpe_degenerate_{length}"] = cc["degenerate_zero_contrast"]
            rows.append(out)
    return pd.DataFrame(rows)


def plot_years(results, destination):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    years = [str(y) for y in range(2015, 2020)]
    fig, axes = plt.subplots(2, 1, figsize=(11, 7), constrained_layout=True)
    x = np.arange(5); width = .15
    colors = ["#4C78A8", "#F58518", "#54A24B", "#B279A2", "#7F7F7F"]
    for k, case in enumerate(CASES):
        y = results.loc[(results.case == case)&results.period.isin(years)].set_index("period").loc[years]
        axes[0].bar(x+(k-2)*width, y.return_pct, width=width, color=colors[k], label=case)
        axes[1].plot(x, y.sharpe_bil, marker="o", color=colors[k], label=case)
    for ax in axes:
        ax.axhline(0, color="black", lw=.6); ax.set_xticks(x, years); ax.grid(axis="y", alpha=.2)
    axes[0].set_ylabel("Net return (%)"); axes[0].legend(ncol=5)
    axes[1].set_ylabel("Sharpe: BIL adjusted-return proxy")
    fig.suptitle("Continuous native accounts: yearly development results (2015–2019)")
    fig.savefig(destination, dpi=180); plt.close(fig)


def run(root=ROOT, data_dir=None, receipt_dir=None, output_dir=None):
    data_dir = Path(data_dir or root/"data")
    receipt_dir = Path(receipt_dir or data_dir)
    output_dir = Path(output_dir or root/"results")
    # No partial winner tables/inference: every required account must pass first.
    accounts, provenance = verified_accounts(root, data_dir, receipt_dir)
    prices = pd.read_csv(root/"close.csv", index_col=0, parse_dates=True)
    expected = prices.index[(prices.index >= "2010-01-01") & (prices.index <= "2019-12-31")]
    if len(expected) != 2516:
        raise ValueError("Unexpected frozen input calendar")
    bil = prices.BIL.pct_change(fill_method=None)
    rows, frames = [], {}
    for case, account in accounts.items():
        d, f = account_frames(account)
        if not d.index.equals(expected):
            raise ValueError(f"{case}: incomplete or changed native calendar")
        frames[case] = d
        for label, start, end in PERIODS:
            rows.append(period_metrics(d, f, bil, case, label, start, end))
    results = pd.DataFrame(rows)
    paired = pd.DataFrame({case:frames[case].return_net for case in CASES})
    paired["BIL_proxy"] = bil.reindex(paired.index)
    primary = paired.loc["2015-01-01":"2019-12-31"]
    intervals = []
    for length in BLOCKS:
        intervals.extend(paired_bootstrap(primary.loc[:, MAIN_CASES].to_numpy(), primary.BIL_proxy.to_numpy(), length))
    effects = make_effects(results, paired, intervals)
    daily_contrasts = pd.DataFrame(paired.loc[:, MAIN_CASES].to_numpy() @ CONTRAST.T, index=paired.index, columns=CONTRAST_NAMES)
    output_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(output_dir/"results.csv", index=False)
    effects.to_csv(output_dir/"effects.csv", index=False)
    paired.to_csv(output_dir/"paired_daily_returns.csv", index_label="date")
    daily_contrasts.to_csv(output_dir/"daily_return_contrasts.csv", index_label="date")
    pd.DataFrame(intervals).to_csv(output_dir/"primary_sharpe_intervals.csv", index=False)
    plot_years(results, output_dir/"yearly_results.png")
    methods = """# Native A/B/C/D analysis methods

All A/B/C/D and diagnostic EW accounts must pass the separate native ledger/source audit before these outputs exist. No synthetic account path, partial candidate selection, refitting or new backtest is performed here.

2010–2019 includes fallback; 2010–2014 is fallback development. Primary 2015–2019 and each 2015–2019 calendar-year slice retain real prior-close NAV and positions. In particular the primary anchor is 2014-12-31, not an invented reset. 2015-01-02 still trades the 2014-12-31 fallback signal. Return/CAGR and daily returns include recorded transaction/funding costs once, with no second deduction. CAGR uses 252/n observed sessions. Volatility and Sharpe use sample standard deviation (ddof=1); zero dispersion means undefined Sharpe.

The reference is BIL's same-source QC ADJUSTED close ratio from close.csv, a distribution-adjusted proxy rather than independently established exact dividend-reinvestment cash accounting. Sharpe uses mean(daily net return minus BIL proxy return)/sample std of that excess, times sqrt(252).

Drawdown includes each slice's actual preceding NAV as a local peak anchor. Equal highs reset the peak. Calendar duration runs from peak to first recovered close, or final observed close if unrecovered. Longest-episode censoring and a separate terminal-underwater flag/duration are both reported; a shorter unfinished tail is never hidden by an older completed longest episode. Windows do not inherit pre-window drawdown peaks.

Turnover is sum of 0.5*absolute actual fill notional/prior-session native NAV, annualized by 252/n. It includes BIL; equity-only is separate. Ex-initial versions remove only the full account's earliest fill date, never the first trade of every year. Zero transaction fee does not imply zero turnover. Costs are period increments of native cumulative costs; average equity is mean of observed equity/NAV. Turnover units are portfolio multiples per year, not percent. Event book migration is not turnover.

Five prespecified factorial contrasts: B−A, D−C, C−A, D−B, D−B−C+A. Metric contrasts are differences of account metrics, including differences of Sharpe/MDD, not metrics of an invented long-short strategy. Daily return contrasts are separately saved and not compounded into purported tradable profit. EW remains diagnostic and is outside the five-contrast inference family.

Primary inference is 2015–2019 delta Sharpe with paired circular fixed-length blocks: 21 sessions primary; 63 sensitivity; 2,000 draws each, seed58510 initialized separately per length. All four accounts and BIL share each resampled date index. Account Sharpes are recomputed before applying contrasts. A single bootstrap SD per contrast standardizes bootstrap-minus-observed errors; the 95th percentile of the maximum absolute error across all five contrasts gives a simultaneous symmetric interval. This is one-layer resampling, not a double-bootstrap studentized method. Empirically identical zero contrasts are flagged degenerate, not promoted as affirmative evidence. Coverage is within these five contrasts for the primary period, one metric and one block length; not jointly over two block lengths or all historical strategy searches.

Resampling the realized net return vectors does not rerun trading, integer sizing, model fitting, funding or corporate actions. Years and all losing periods are descriptive development diagnostics. Already viewed historical data remain contaminated for new-OOS claims. Native acceptance limitations, including the observed-close funding approximation, continue to apply.
"""
    (output_dir/"methods.md").write_text(methods, encoding="utf8")
    outputs = ["results.csv", "effects.csv", "paired_daily_returns.csv", "daily_return_contrasts.csv",
               "primary_sharpe_intervals.csv", "yearly_results.png", "methods.md"]
    receipt = dict(status="COMPLETE_ACCEPTED_NATIVE_ABCD_ANALYSIS", created_utc=datetime.now(timezone.utc).isoformat(),
                   analysis_source_sha256=sha(Path(__file__)), frozen_manifest_sha256=sha(root/"manifest_frozen.json"),
                   input_sha256=sha(root/"input.json"), close_csv_sha256=sha(root/"close.csv"), accounts=provenance,
                   result_rows=len(results), effect_rows=len(effects), primary_sessions=len(primary),
                   bootstrap_replicates=REPLICATES, blocks=list(BLOCKS), seed=SEED, contrasts=list(CONTRAST_NAMES),
                   output_sha256={f:sha(output_dir/f) for f in outputs})
    (output_dir/"analysis_receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf8")
    return receipt


class BoundaryFixtures(unittest.TestCase):
    def test_official_or_independently_pinned_archive_sha(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"A.json";p.write_text('{"fixture":true}',encoding="utf8")
            digest=sha(p);accepted={"account_sha256":digest}
            official={"account_sha256":digest,"parameters":{"output_key":"project/A.json"}}
            self.assertEqual(verify_account_hash_pin(p,official,accepted,"A"),(digest,None))
            del official["account_sha256"]
            export=p.parent/"export_receipt_A.json"
            record={"case":"A","output_key":"project/A.json","raw_sha256":digest}
            export.write_text(json.dumps(record),encoding="utf8")
            with self.assertRaises(ValueError):verify_account_hash_pin(p,official,accepted,"A")
            accepted["export_receipt_sha256"]=sha(export)
            self.assertEqual(verify_account_hash_pin(p,official,accepted,"A"),(digest,sha(export)))
            # A contradictory official hash must not silently use the fallback.
            official["account_sha256"]="wrong"
            with self.assertRaises(ValueError):verify_account_hash_pin(p,official,accepted,"A")
            del official["account_sha256"]
            for field,value in [("case","B"),("output_key","other"),("raw_sha256","wrong")]:
                bad={**record,field:value};export.write_text(json.dumps(bad),encoding="utf8")
                accepted["export_receipt_sha256"]=sha(export)
                with self.assertRaises(ValueError):verify_account_hash_pin(p,official,accepted,"A")
            export.write_text(json.dumps(record),encoding="utf8")
            accepted["export_receipt_sha256"]="unbound"
            with self.assertRaises(ValueError):verify_account_hash_pin(p,official,accepted,"A")

    def test_completed_longest_and_short_censored_tail(self):
        nav = pd.Series([90., 100., 95.], index=pd.to_datetime(["2015-01-02", "2015-01-10", "2015-01-11"]))
        d = drawdown_details(nav, 100, "2015-01-01")
        self.assertAlmostEqual(d["maxdd_pct"], 10)
        self.assertEqual(d["longest_calendar_days"], 9)
        self.assertFalse(d["longest_censored"])
        self.assertTrue(d["terminal_underwater"])
        self.assertEqual(d["terminal_underwater_calendar_days"], 1)

    def test_unrecovered_and_equal_high_reset(self):
        nav = pd.Series([100., 90., 80.], index=pd.to_datetime(["2015-01-05", "2015-01-06", "2015-01-12"]))
        d = drawdown_details(nav, 100, "2014-12-31")
        self.assertEqual(d["longest_peak_date"], "2015-01-05")
        self.assertEqual(d["longest_calendar_days"], 7)
        self.assertTrue(d["longest_censored"])

    def test_continuous_anchor_zero_fee_turnover_and_initial_once(self):
        dates = ["2014-12-31", "2015-01-02", "2015-01-05"]
        a = dict(initial_cash=100, daily=[dict(date=d,nav=v,cash=v,equity=0,bil=0,fees=0,funding=0)
                                         for d,v in zip(dates,[100.,110.,121.])],
                 fills=[dict(date=dates[0],ticker="AAA",quantity=20,price=10,notional=200,fee=0),
                        dict(date=dates[2],ticker="AAA",quantity=11,price=2,notional=22,fee=0)])
        daily, fills = account_frames(a)
        bil = pd.Series(0., index=daily.index)
        m = period_metrics(daily, fills, bil, "A", "2015", "2015-01-01", "2015-12-31")
        self.assertEqual(m["anchor_date"], "2014-12-31")
        self.assertAlmostEqual(m["return_pct"], 21.)
        self.assertEqual(m["trade_fees_usd"], 0)
        self.assertAlmostEqual(m["half_turnover_annualized"], .1*126)
        self.assertEqual(m["half_turnover_annualized"], m["ex_initial_half_turnover_annualized"])
        self.assertFalse(m["initial_deployment_in_period"])

    def test_joint_blocks_preserve_identical_account_contrasts(self):
        x = .001+.01*np.sin(np.arange(100)/4)
        r = np.repeat(x[:,None],4,axis=1)
        a = paired_bootstrap(r, np.zeros(100), 21, replicates=40, seed=7)
        b = paired_bootstrap(r, np.zeros(100), 21, replicates=40, seed=7)
        self.assertEqual(a,b)
        self.assertTrue(all(z["degenerate_zero_contrast"] for z in a))
        self.assertTrue(all(z["delta_sharpe"]==z["simultaneous_lower"]==z["simultaneous_upper"]==0 for z in a))

    def test_sharpe_contrast_is_difference_of_account_sharpes(self):
        t=np.arange(140,dtype=float)
        base=.001+.01*np.sin(t/4)
        r=np.column_stack([base,base+.0002,.8*base+.002*np.cos(t/11),
                           .85*base+.0003+.001*np.cos(t/9)])
        rf=.00005+.00001*np.sin(t/31)
        expected=CONTRAST@sharpe(r,rf[:,None],axis=0)
        rows=paired_bootstrap(r,rf,21,replicates=80,seed=9)
        np.testing.assert_allclose([x["delta_sharpe"] for x in rows],expected,rtol=0,atol=1e-13)
        self.assertEqual(len(rows),5)
        self.assertTrue(all(x["simultaneous_lower"]<=x["delta_sharpe"]<=x["simultaneous_upper"] for x in rows))
        spread_sharpe=float(sharpe(r[:,1]-r[:,0],np.zeros(len(r))))
        self.assertFalse(np.isclose(expected[0],spread_sharpe))


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--data-dir",type=Path)
    parser.add_argument("--receipt-dir",type=Path)
    parser.add_argument("--output-dir",type=Path)
    args=parser.parse_args()
    if args.self_test:
        suite=unittest.defaultTestLoader.loadTestsFromTestCase(BoundaryFixtures)
        outcome=unittest.TextTestRunner(verbosity=2).run(suite)
        raise SystemExit(0 if outcome.wasSuccessful() else 1)
    print(json.dumps(run(data_dir=args.data_dir,receipt_dir=args.receipt_dir,output_dir=args.output_dir),indent=2))
