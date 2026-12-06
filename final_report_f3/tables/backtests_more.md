# QuantConnect backtests behind the tables: course windows, costs, neighbouring values, information coefficients

**The twelve course-window runs, each window started on its own (project `R9 Sector`, 40439778).**

<!-- table: windows -->
| Window | Course dates | Version | Backtest label | Backtest id (first 8 characters) | Run (US Eastern) | LEAN version |
|---|---|---|---|---|---|---|
| In-sample | 2015-01-01 to 2020-01-01 | F3 | `F3w` | `ea2998f4` | 2026-12-05 15:49 | 2.5.0.0.18312 |
| In-sample | 2015-01-01 to 2020-01-01 | F1 | `F1w` | `63b6860d` | 2026-12-05 15:58 | 2.5.0.0.18312 |
| OOS A | 2024-01-01 to 2024-07-01 | F3 | `F3w` | `d32d845e` | 2026-12-05 15:49 | 2.5.0.0.18312 |
| OOS A | 2024-01-01 to 2024-07-01 | F1 | `F1w` | `465473c8` | 2026-12-05 15:51 | 2.5.0.0.18312 |
| OOS B | 2022-04-01 to 2022-10-01 | F3 | `F3w` | `01e9ba0d` | 2026-12-05 15:56 | 2.5.0.0.18312 |
| OOS B | 2022-04-01 to 2022-10-01 | F1 | `F1w` | `3e5b59fa` | 2026-12-05 15:58 | 2.5.0.0.18312 |
| OOS C | 2026-05-01 to 2026-11-01 | F3 | `F3w` | `7e83d906` | 2026-12-05 16:03 | 2.5.0.0.18312 |
| OOS C | 2026-05-01 to 2026-11-01 | F1 | `F1w` | `6ef0838f` | 2026-12-05 16:05 | 2.5.0.0.18312 |
| Covid stress | 2020-02-01 to 2020-08-01 | F3 | `F3w` | `1e4697e9` | 2026-12-05 16:08 | 2.5.0.0.18312 |
| Covid stress | 2020-02-01 to 2020-08-01 | F1 | `F1w` | `cbac1138` | 2026-12-05 16:10 | 2.5.0.0.18312 |
| Liberation Day stress | 2025-01-01 to 2025-07-01 | F3 | `F3w` | `452edbeb` | 2026-12-05 16:11 | 2.5.0.0.18312 |
| Liberation Day stress | 2025-01-01 to 2025-07-01 | F1 | `F1w` | `c947f626` | 2026-12-05 16:14 | 2.5.0.0.18312 |

**Cost runs, neighbouring values on the F1 structure, the information-coefficient job and the reference decade.**

<!-- table: others -->
| Used for | Version or setting | Backtest label | QuantConnect project | Backtest id (first 8 characters) | Run (US Eastern) | LEAN version |
|---|---|---|---|---|---|---|
| Trading costs (Section 7.1) | F3 at 20 basis points per side | `F3c20` | `R9 Sector` (40439778) | `d92c53d3` | 2026-12-05 16:31 | 2.5.0.0.18312 |
| Trading costs (Section 7.1) | F3 at 30 basis points per side | `F3c30` | `R9 Sector` (40439778) | `e2a79578` | 2026-12-05 16:38 | 2.5.0.0.18312 |
| Neighbouring values (Section 8.2) | F1, the settings in use | `F1` | `R9 Ten Year` (40431304) | `e473b3e5` | 2026-12-03 17:47 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: 0.35 / 0.35 / 0.30 | `W35` | `R9 Ten Year` (40431304) | `00c6abe5` | 2026-12-03 20:13 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: Equal thirds | `WEQ` | `R9 Ten Year` (40431304) | `8c350924` | 2026-12-03 20:28 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: 0.072 / 0.385 / 0.543 | `W10Y` | `R9 Ten Year` (40431304) | `08f31312` | 2026-12-03 20:32 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: Dollar volume only | `WDV` | `R9 Ten Year` (40431304) | `60035dda` | 2026-12-03 20:43 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Score weights: Quality only (0 / 0.5 / 0.5) | `WQ` | `R9 Ten Year` (40431304) | `0de3f750` | 2026-12-03 20:48 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: 10% | `VC10` | `R9 Ten Year` (40431304) | `058c7165` | 2026-12-03 21:05 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: 12.5% | `VC125` | `R9 Ten Year` (40431304) | `8cbf3863` | 2026-12-03 21:10 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: 17.5% | `VC175` | `R9 Ten Year` (40431304) | `9be90bdc` | 2026-12-03 21:22 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: 20% | `VC20` | `R9 Ten Year` (40431304) | `98233449` | 2026-12-03 21:26 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Volatility cap: No cap | `VCN` | `R9 Ten Year` (40431304) | `000bace6` | 2026-12-03 21:02 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Number of names: 10 | `K10` | `R9 Ten Year` (40431304) | `cabf25ce` | 2026-12-03 21:32 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Number of names: 20 | `K20` | `R9 Ten Year` (40431304) | `bbdc344b` | 2026-12-03 21:39 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Candidate pool: 30 | `P30` | `R9 Ten Year` (40431304) | `8e9253d2` | 2026-12-03 21:50 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Candidate pool: 75 | `P75` | `R9 Ten Year` (40431304) | `cebd2edf` | 2026-12-03 21:59 | 2.5.0.0.18298 |
| Neighbouring values (Section 8.2) | Candidate pool: 100 | `P100` | `R9 Ten Year` (40431304) | `75b31d7b` | 2026-12-03 22:07 | 2.5.0.0.18298 |
| Information coefficients (Section 4.2) | Read-only panel of the F1 pool, 120 months; places no orders | `PANEL` | `R9 Panel` (40431537) | `38501a26` | 2026-12-03 20:14 | 2.5.0.0.18307 |
| Reference decade 2000–2009 (Section 6.4) | F3; universe: the 500 most traded stocks of the day | `F3` | `R9 Sector` (40439778) | `d1ba4f09` | 2026-12-05 17:45 | 2.5.0.0.18312 |
| Reference decade 2000–2009 (Section 6.4) | F3 + switch; universe: the 500 most traded stocks of the day | `F3sw` | `R9 Sector` (40439778) | `6acc0a93` | 2026-12-05 18:18 | 2.5.0.0.18312 |
| Reference decade 2000–2009 (Section 6.4) | F1; universe: the 500 most traded stocks of the day | `F1` | `R9 Sector` (40439778) | `b256512d` | 2026-12-05 17:14 | 2.5.0.0.18312 |
| Reference decade 2000–2009 (Section 6.4) | F1 + switch (F2); universe: the 500 most traded stocks of the day | `F1sw` | `R9 Sector` (40439778) | `5ebbc42d` | 2026-12-05 17:48 | 2.5.0.0.18312 |

**The delivered code (project `R9 F3 Final`, 40528275) and the engine backtest each run was compared with.**

<!-- table: delivered -->
| Period or window | Dates | Delivered code, backtest id | Engine, backtest id | Run (US Eastern) | LEAN version |
|---|---|---|---|---|---|
| 2010–2019 | 2010-01-01 to 2019-12-31 | `dfffdd7e` | `4065d25a` | 2026-12-05 16:16 | 2.5.0.0.18312 |
| 2 January 2020 to 3 December 2026 | 2020-01-01 to 2026-12-03 | `c0799854` | `60f33040` | 2026-12-05 16:22 | 2.5.0.0.18312 |
| In-sample | 2015-01-01 to 2019-12-31 | `d06b1144` | `ea2998f4` | 2026-12-05 16:31 | 2.5.0.0.18312 |
| OOS A | 2024-01-01 to 2024-07-01 | `7bea66c9` | `d32d845e` | 2026-12-05 16:17 | 2.5.0.0.18312 |
| OOS B | 2022-04-01 to 2022-10-01 | `4f42407d` | `01e9ba0d` | 2026-12-05 16:20 | 2.5.0.0.18312 |
| OOS C | 2026-05-01 to 2026-11-01 | `30fd8b64` | `7e83d906` | 2026-12-05 16:28 | 2.5.0.0.18312 |
| Covid stress | 2020-02-01 to 2020-08-01 | `89f97010` | `1e4697e9` | 2026-12-05 16:18 | 2.5.0.0.18312 |
| Liberation Day stress | 2025-01-01 to 2025-07-01 | `14575b33` | `452edbeb` | 2026-12-05 16:29 | 2.5.0.0.18312 |

Notes.

- The continuous backtests of 2010–2019 and 2020–2026 are listed in `tables/backtests_used.md`; the nine backtests with the credit-spread switch in `tables/switch_on_f3.md`, panel `record`. F3 at 10 basis points is the continuous 2010–2019 backtest `S3n15g` of that list.
- Part A (project `R9 Ten Year`): the F1 reference was re-run twice the same evening (`F1b`, `F1c`) and was identical day by day; the first run is listed.
- Full ids, run times and the status of every run, including failed and cancelled ones, are in `round9/attempts_C.csv` and `round9/attempts.csv`.
- Source: `round9/tables/f3_a_course_windows_standalone.csv`, `f3_summary.json`, `f3_c_costs.csv`, `a_summary.json`, `a1_weights_summary.json`; run time and LEAN version from the two attempt logs.
