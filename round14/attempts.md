# Round 14 attempts log

QuantConnect project `R14 Regime` (id 40725242). Engine `code/main.py`, SHA-256 prefix 325ebd45d5ffb4c9. Every run starts from USD 10 million in cash, with 10 bp per side. The design was registered in `protocol.md` before the first run. Amendment 1 (G1q) was added after the trial run T14 and before any screening run.

| # | Label | Parameter v | Start | End | Backtest id |
|---|---|---|---|---|---|
| 1 | T14 | `regime=on;uni=top500` | 2007-06-01 | 2009-06-30 | `81eb4aa13d84d96bf6ae1e6d856ae159` |
| 2 | G1@IS | `regime=on` | 2015-01-01 | 2019-12-31 | `d9cf85c64f1803fc655c0421956778b6` |
| 3 | G1@L00 | `regime=on;uni=top500` | 2000-01-01 | 2009-12-31 | `b783ec9f1c28281944c06c72cab6694a` |
| 4 | G1@L10 | `regime=on` | 2010-01-01 | 2019-12-31 | `fde921e8d82a34f2bd29049d2c850f20` |
| 5 | G1@L20 | `regime=on` | 2020-01-01 | 2026-12-03 | `9412c9f7ec6fddf6d8a1789531a38102` |
| 6 | G1q@IS | `regime=on;sup=q` | 2015-01-01 | 2019-12-31 | `416a33237aaac8a587b891077a33eb3d` |
| 7 | G1q@L00 | `regime=on;sup=q;uni=top500` | 2000-01-01 | 2009-12-31 | `a8dfcc9f8ed9d2702047a8bd8dd720f8` |
| 8 | G1q@L10 | `regime=on;sup=q` | 2010-01-01 | 2019-12-31 | `551e52aa3d2dca688c7b759864c43cc1` |
| 9 | G1q@L20 | `regime=on;sup=q` | 2020-01-01 | 2026-12-03 | `aae91cac945a0760f3bb19e3112e193b` |
| 10 | G2@CV | `regime=on;cap=on` | 2020-02-01 | 2020-08-01 | `13daef405d2e30b6c9f806652d930054` |
| 11 | G2@IS | `regime=on;cap=on` | 2015-01-01 | 2019-12-31 | `55208851244eedbc4fea6d601c0c0bcb` |
| 12 | G2@L00 | `regime=on;cap=on;uni=top500` | 2000-01-01 | 2009-12-31 | `fb31ce4258478adc54d22d3e15c83bdd` |
| 13 | G2@L10 | `regime=on;cap=on` | 2010-01-01 | 2019-12-31 | `ff60f0ba33edec2bf95bdb574c053d87` |
| 14 | G2@L20 | `regime=on;cap=on` | 2020-01-01 | 2026-12-03 | `fbbdc055f91026fdfc84c70b8ec01f77` |
| 15 | G2@LD | `regime=on;cap=on` | 2025-01-01 | 2025-07-01 | `7cf7ae38cc71b976c74c679179ecd7ac` |
| 16 | G2@OA | `regime=on;cap=on` | 2024-01-01 | 2024-07-01 | `84131cabc9d35366cbf641168a610276` |
| 17 | G2@OB | `regime=on;cap=on` | 2022-04-01 | 2022-10-01 | `da5604c92eec8225cdce6ea563d41d77` |
| 18 | G2@OC | `regime=on;cap=on` | 2026-05-01 | 2026-11-01 | `5a9b74d0254b173c85a2dd8f6ecb4b9e` |
| 19 | G3@IS | `regime=on;rsize=fixed;size=dv` | 2015-01-01 | 2019-12-31 | `4a69dce73893f20a0fde05af0d0c5ef0` |
| 20 | G3@L00 | `regime=on;rsize=fixed;size=dv;uni=top500` | 2000-01-01 | 2009-12-31 | `e06a0c8b952f49a4be47b073414fbdf4` |
| 21 | G3@L10 | `regime=on;rsize=fixed;size=dv` | 2010-01-01 | 2019-12-31 | `1bcb60da7a3f9cb5cad7583532af5d43` |
| 22 | G3@L20 | `regime=on;rsize=fixed;size=dv` | 2020-01-01 | 2026-12-03 | `0ac826bb21148e1f7f2938a2aab71a00` |
| 23 | G4@IS | `regime=on;rhedge=spy` | 2015-01-01 | 2019-12-31 | `6c2eb23774879c7317153394e97a0e65` |
| 24 | G4@L00 | `regime=on;rhedge=spy;uni=top500` | 2000-01-01 | 2009-12-31 | `a7f6e63f675e77e26bdd60b1d7493a17` |
| 25 | G4@L10 | `regime=on;rhedge=spy` | 2010-01-01 | 2019-12-31 | `91d17bcaa226eba395b6a5d54299a975` |
| 26 | G4@L20 | `regime=on;rhedge=spy` | 2020-01-01 | 2026-12-03 | `08e10514cf36d8c00d0121bdb2f978be` |
| 27 | G5@IS | `size=mix;hedge=junkp` | 2015-01-01 | 2019-12-31 | `33d31b612d41b6e21428d81e468be321` |
| 28 | G5@L00 | `size=mix;hedge=junkp;uni=top500` | 2000-01-01 | 2009-12-31 | `669a7e4d45ffcb6d19fa3a0289cfbe23` |
| 29 | G5@L10 | `size=mix;hedge=junkp` | 2010-01-01 | 2019-12-31 | `81c9ffc8e5b0fd3f6314804aee0ab49e` |
| 30 | G5@L20 | `size=mix;hedge=junkp` | 2020-01-01 | 2026-12-03 | `867e70afa418060b1203cac3e5ee9380` |

Notes
- T14 is a code and indicator check; its returns are not used. It showed the TTM support share at 26–39% through 2007–09, first above one half in May 2009.
- Rejected orders, all on hedge days (BIL buys and a few long top-ups when the short leg used margin): G1 3 (2000–09) and 1 (2020–26); G1q 1 (2020–26); G2 3 (2000–09); G3 1 (2000–09); G4 3 (2000–09) and 2 (2020–26); G5 15–20 per long run, because its hedge is on in every panic. F3 and F5 had none. A rejected order leaves the position as it was, so the effect is small; it is disclosed rather than corrected.
- All statistics in the README were recomputed from the daily series by `final_f5/analysis/metrics.py`.
