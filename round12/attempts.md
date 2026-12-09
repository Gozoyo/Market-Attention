# Round 12 attempts: every QuantConnect backtest

Project `R12 Crowd`, id 40706836. Variant strings are relative to F3's default; T12 is a code-path trial whose returns are not used.

| Label | Variant | Start | End | Backtest id | Status |
|---|---|---|---|---|---|
| T12 | `size=mix;cap=har;hedge=junk2;pd=3;pvol=0.10` | 2010-01-01 | 2010-09-30 | bddf8eaabacb9bf7f58ed318862e090f | Completed |
| M1 | `size=mix` | 2010-01-01 | 2019-12-31 | 962a73dbb027521e26940dee9d7af261 | Completed |
| H1 | `cap=har` | 2010-01-01 | 2019-12-31 | 58d2815ed04f9ed59816e68d890b153c | Completed |
| H2 | `size=hrp;cap=har` | 2010-01-01 | 2019-12-31 | 08823029a21a4fcbb847a760456a2f79 | Completed |
| P1 | `hedge=spy;pd=10` | 2010-01-01 | 2019-12-31 | 408376fceb88f0abc74cce08ea107cad | Completed |
| P2 | `hedge=junkp;pd=10` | 2010-01-01 | 2019-12-31 | f8f76e0e15c28774b4e034166045ec01 | Completed |
| J2 | `hedge=junk2` | 2010-01-01 | 2019-12-31 | 02aaac0179ce1b20ca0038cdf7b6afd3 | Completed |
| C1 | `size=mix;hedge=junk` | 2010-01-01 | 2019-12-31 | c16c68a92b4d9ecdef0d8c2c32715581 | Completed |
| C2 | `size=hrp;hedge=junk2` | 2010-01-01 | 2019-12-31 | b457075fd8eb3d8298cb72068893b5ee | Completed |
| M1@L00 | `size=mix;uni=top500` | 2000-01-01 | 2009-12-31 | 4a8068533a34bcee3723eaa11aa030dd | Completed |
| H1@L00 | `cap=har;uni=top500` | 2000-01-01 | 2009-12-31 | a5309aa9b26a5cea847b60ff9cc4fc45 | Completed |
| H2@L00 | `size=hrp;cap=har;uni=top500` | 2000-01-01 | 2009-12-31 | 2741e1ff9e5acaeb22676e2cf4373e06 | Completed |
| P1@L00 | `hedge=spy;pd=10;uni=top500` | 2000-01-01 | 2009-12-31 | b895357e3858f22b0abe3eff047bb134 | Completed |
| P2@L00 | `hedge=junkp;pd=10;uni=top500` | 2000-01-01 | 2009-12-31 | 059240cac0543e65edeb400d53f3525f | Completed |
| J2@L00 | `hedge=junk2;uni=top500` | 2000-01-01 | 2009-12-31 | 1bb4c15a0c91282ee45a286cf0915fd2 | Completed |
| C1@L00 | `size=mix;hedge=junk;uni=top500` | 2000-01-01 | 2009-12-31 | 6172a477d3790184840f3626d598bf33 | Completed |
| C2@L00 | `size=hrp;hedge=junk2;uni=top500` | 2000-01-01 | 2009-12-31 | 3bff7079607b1b547728e96d9c4135b7 | Completed |
| M1@L20 | `size=mix` | 2020-01-01 | 2026-12-03 | 8ddee2955c679d755b102739e43b3047 | Completed |
| H1@L20 | `cap=har` | 2020-01-01 | 2026-12-03 | 009662f81977e7a7e5f6a49eb1521832 | Completed |
| H2@L20 | `size=hrp;cap=har` | 2020-01-01 | 2026-12-03 | 81082b479744fe8a38a7729cd3d4ae86 | Completed |
| P1@L20 | `hedge=spy;pd=10` | 2020-01-01 | 2026-12-03 | 00845226ed577d5685df1d1cf260effa | Completed |
| P2@L20 | `hedge=junkp;pd=10` | 2020-01-01 | 2026-12-03 | 57eabc30c0f4352257391747ce2db9bb | Completed |
| J2@L20 | `hedge=junk2` | 2020-01-01 | 2026-12-03 | aaa35ea9cf722d8458132d304380e384 | Completed |
| C1@L20 | `size=mix;hedge=junk` | 2020-01-01 | 2026-12-03 | ef699b14dc2a61186f85e6f18fbcc7e6 | Completed |
| C2@L20 | `size=hrp;hedge=junk2` | 2020-01-01 | 2026-12-03 | b17c699d919d5d670a070abc0b5af0ce | Completed |

## Added for Round 13 (course windows of M1 and H1, run after the team asked for ML versions)

| Label | Variant | Start | End | Backtest id | Status |
|---|---|---|---|---|---|
| M1@IS | `size=mix` | 2015-01-01 | 2019-12-31 | b985812965202e07f9581aa2cc02d3f8 | Completed |
| H1@IS | `cap=har` | 2015-01-01 | 2019-12-31 | adfb3ccc780f69556ed695de1f6c37a3 | Completed |
| M1@OA | `size=mix` | 2024-01-01 | 2024-07-01 | f478c06ef94f3a1287b7d868d070aa2d | Completed |
| H1@OA | `cap=har` | 2024-01-01 | 2024-07-01 | 80d82089c70c7ef02b50bc3ee62e07ae | Completed |
| M1@OB | `size=mix` | 2022-04-01 | 2022-10-01 | 013d64b3d2d347569a297217db224550 | Completed |
| H1@OB | `cap=har` | 2022-04-01 | 2022-10-01 | 46cb69e5f42e6ba1f6ae0af25088e316 | Completed |
| M1@OC | `size=mix` | 2026-05-01 | 2026-11-01 | f504db6a2216f3df761c38f1bb30b573 | Completed |
| H1@OC | `cap=har` | 2026-05-01 | 2026-11-01 | 770d34f909d397acf2169ddd59fab35d | Completed |
| M1@CV | `size=mix` | 2020-02-01 | 2020-08-01 | c76a0e2b11d41657f681b1a04e1a448d | Completed |
| H1@CV | `cap=har` | 2020-02-01 | 2020-08-01 | 01db05efd87042d76612aa553c233c3c | Completed |
| M1@LD | `size=mix` | 2025-01-01 | 2025-07-01 | 3ee1a366d731d5af3417e6f28ab53d42 | Completed |
| H1@LD | `cap=har` | 2025-01-01 | 2025-07-01 | 18bf7eb4807435bfa6a725b377e3568c | Completed |
