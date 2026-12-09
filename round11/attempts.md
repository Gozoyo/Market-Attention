# Round 11 attempts: every QuantConnect backtest

Project `R11 Crowd`, id 40704907. Variant strings are relative to F3's default (`sel=f3;k=6;bud=dv;size=dv;rank=fixed;hedge=none;cap=on;short=0.30;hr=1.0;pvol=0.15;ptr=200;uni=sp500`). Runs marked *void* were submitted on code that was then fixed (Record 1 in `protocol.md`); T* runs are trials whose returns are not used.

| Label | Variant | Start | End | Backtest id | Status |
|---|---|---|---|---|---|
| T_clu_hrp | `sel=clu;bud=dvrp;size=hrp` | 2010-01-01 | 2010-06-30 | f21c775bc0521ff85871652e16141c1a | void |
| T_etf | `hedge=etf;pvol=0.10` | 2010-01-01 | 2010-09-30 | 599bd870cee0cca09cece635bd8667b3 | void |
| T_junkp | `hedge=junkp;pvol=0.10` | 2010-01-01 | 2010-09-30 | 400cc064983a6014caff46027c10cf8c | void |
| T_ml | `rank=ml;hedge=junk` | 2010-01-01 | 2012-04-30 | a98eaf80ebc7b2d41e6be58f5e819bd4 | Completed |
| T2_clu | `sel=clu;bud=dvrp;size=hrp` | 2010-01-01 | 2010-06-30 | f17ac0a91b114e26cabd6862698b24e8 | Completed |
| T2_junkp | `hedge=junkp;pvol=0.10` | 2010-01-01 | 2010-09-30 | f9558d750956e9f12ae26cfb7b927a87 | Completed |
| T3_junkp | `hedge=junkp;pvol=0.10` | 2010-01-01 | 2010-09-30 | 1bafc8f8fcac85d7893d3659dd072875 | Completed |
| A0 | (F3) | 2010-01-01 | 2019-12-31 | 2ff6606da47a7a410c25333477af7b02 | Completed |
| B1 | `hedge=spy` | 2010-01-01 | 2019-12-31 | 3bd34bd4d9becccca669b2f63d0d7e07 | Completed |
| A3 | `sel=clu;bud=dvrp` | 2010-01-01 | 2019-12-31 | 82bb3196176d1f6e5c0f35323543cd1d | Completed |
| B4 | `hedge=junkp` | 2010-01-01 | 2019-12-31 | 468ca5a4b0ee3ed0e757d89d6a109fbb | Completed |
| A2 | `sel=clu;bud=rp` | 2010-01-01 | 2019-12-31 | 9cae0cef52be9d64530f2847f2bd01fb | Completed |
| B2 | `hedge=etf` | 2010-01-01 | 2019-12-31 | e6b0ff50abf0e69ea2f8ce03c660ccc7 | Completed |
| A1 | `size=hrp` | 2010-01-01 | 2019-12-31 | 535404f9e36c344fac3c7bd622164cae | Completed |
| B3 | `hedge=junk` | 2010-01-01 | 2019-12-31 | f11a8a09e7c4f470c84287c9b435319f | Completed |
| A4 | `sel=clu;bud=dvrp;size=hrp` | 2010-01-01 | 2019-12-31 | 3279035e22baa41371ea9fe9b8a9e35f | Completed |
| B5 | `hedge=spy;cap=off` | 2010-01-01 | 2019-12-31 | 5db8ade81c4d196a338b7aa575ed21ae | Completed |
| A5 | `rank=ml` | 2010-01-01 | 2019-12-31 | 70939795b3e52586f6189a15948c8085 | Completed |
| A0nc | `cap=off` | 2010-01-01 | 2019-12-31 | 24254a95278b25df0ca80869e68086c4 | Completed |
| F4 | `size=hrp;hedge=junk` | 2010-01-01 | 2019-12-31 | 4eb0f03cde366f3de2562f1f5ce67673 | Completed |
| F4@L00 | `size=hrp;hedge=junk;uni=top500` | 2000-01-01 | 2009-12-31 | 7d8a069be4f20035f33c10b8f4ae9be7 | Completed |
| A1@L00 | `size=hrp;uni=top500` | 2000-01-01 | 2009-12-31 | a861a4e72ba3d8b29dd4ee6f13b76be6 | Completed |
| A0@L00 | `;uni=top500` | 2000-01-01 | 2009-12-31 | 78245038c227484fa8358ad24e181361 | Completed |
| B3@L00 | `hedge=junk;uni=top500` | 2000-01-01 | 2009-12-31 | 033ef796b2cb17d865a04944441eb58a | Completed |
| F4@L20 | `size=hrp;hedge=junk` | 2020-01-01 | 2026-12-03 | f9972a9b6f4a58d3b75c610e0694bbed | Completed |
| A1@L20 | `size=hrp` | 2020-01-01 | 2026-12-03 | 03e1822c8421caf37c16816c67a94480 | Completed |
| A0@L20 | (F3) | 2020-01-01 | 2026-12-03 | 7ef1816bdfabbd1e6933f10572e637b7 | Completed |
| B3@L20 | `hedge=junk` | 2020-01-01 | 2026-12-03 | 03bdc805b1fa35aa5018c42110c057c3 | Completed |
| F4@OB | `size=hrp;hedge=junk` | 2022-04-01 | 2022-10-01 | a1af037f1dcc8e3c1e36619d1db66dfc | Completed |
| A1@OB | `size=hrp` | 2022-04-01 | 2022-10-01 | d80f4ec46fab8167d357d93783d5f124 | Completed |
| A0@OB | (F3) | 2022-04-01 | 2022-10-01 | 7ab7eb651f36046ef1252c665cb3b4f9 | Completed |
| B3@OB | `hedge=junk` | 2022-04-01 | 2022-10-01 | 9538de03bfb3f5f7bae1f182987b2fe3 | Completed |
| F4@CV | `size=hrp;hedge=junk` | 2020-02-01 | 2020-08-01 | b15d2c7deb018301566e10fe26a0ee59 | Completed |
| A1@CV | `size=hrp` | 2020-02-01 | 2020-08-01 | 9c47b97d634d765578e58f6ed86a83e8 | Completed |
| A0@CV | (F3) | 2020-02-01 | 2020-08-01 | df1b2de956f25a0af8bddb80afcc7f91 | Completed |
| B3@CV | `hedge=junk` | 2020-02-01 | 2020-08-01 | bec4f00eb95594bb1ec9d4b5d50fe26e | Completed |
| F4@LD | `size=hrp;hedge=junk` | 2025-01-01 | 2025-07-01 | debcb447b9788075011c9311d5b5d8c4 | Completed |
| A1@LD | `size=hrp` | 2025-01-01 | 2025-07-01 | 7644fcb7cec482fb59c45cef9dbc9a46 | Completed |
| A0@LD | (F3) | 2025-01-01 | 2025-07-01 | 624446800d59ee1c5a64b75d625b1947 | Completed |
| B3@LD | `hedge=junk` | 2025-01-01 | 2025-07-01 | 05a7d550b6fafe2db22ff9142b9eeb33 | Completed |
| F4@OA | `size=hrp;hedge=junk` | 2024-01-01 | 2024-07-01 | 8a3abe0ab583c5e67d261b4d98314cbc | Completed |
| A1@OA | `size=hrp` | 2024-01-01 | 2024-07-01 | 06e286e1080927f890556e8711be2744 | Completed |
| A0@OA | (F3) | 2024-01-01 | 2024-07-01 | d1458fce3b0466027347707f0e829062 | Completed |
| B3@OA | `hedge=junk` | 2024-01-01 | 2024-07-01 | 89b1e504c4eae05a0dd31b0698a235ea | Completed |
| F4@OC | `size=hrp;hedge=junk` | 2026-05-01 | 2026-11-01 | cf77a639e899c27f7ce4ba26b4ff665b | Completed |
| A1@OC | `size=hrp` | 2026-05-01 | 2026-11-01 | a51ef065f9b62e702acebc6a3dfe25fb | Completed |
| A0@OC | (F3) | 2026-05-01 | 2026-11-01 | af0376145e259424370c11e228f59039 | Completed |
| B3@OC | `hedge=junk` | 2026-05-01 | 2026-11-01 | f18e94303b9ef325305d306cae34c7d7 | Completed |
| F4@IS | `size=hrp;hedge=junk` | 2015-01-01 | 2019-12-31 | 186386e6ec151c5163cc9743a851cbcf | Completed |
| A1@IS | `size=hrp` | 2015-01-01 | 2019-12-31 | 7470399ed8518224564fcd76680fd547 | Completed |
| A0@IS | (F3) | 2015-01-01 | 2019-12-31 | 59147dff8dff9cc58aef9cdab3418d0a | Completed |
| B3@IS | `hedge=junk` | 2015-01-01 | 2019-12-31 | 0bd5e5b410a2444490d70d241fb3161c | Completed |
| B1@L00 | `hedge=spy;uni=top500` | 2000-01-01 | 2009-12-31 | 614b2c38cbc087f9555c3819b8fab7f9 | Completed |
| B4@L00 | `hedge=junkp;uni=top500` | 2000-01-01 | 2009-12-31 | 0849c498f677a1875483a8100f12a911 | Completed |
| B1@L20 | `hedge=spy` | 2020-01-01 | 2026-12-03 | bdf40fdbd6b45e1194583743ee6d2e3c | Completed |
| B4@L20 | `hedge=junkp` | 2020-01-01 | 2026-12-03 | 7f77c1b8f9e3d3ea95590a43fd5c7586 | Completed |
| F4s20 | `size=hrp;hedge=junk;short=0.20` | 2010-01-01 | 2019-12-31 | 4f473c135a635c3643eb8135075f4f27 | Completed |
| F4s50 | `size=hrp;hedge=junk;short=0.50` | 2010-01-01 | 2019-12-31 | 21a877b25923698b4685cc4980f33b7a | Completed |
