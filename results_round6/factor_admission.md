# Stage A admission (IC v2.1, QC project 39074712; top-50 by dollar volume; monthly Spearman IC with next-month return)
Rule (PROTOCOL 4): IS mean IC > 0, NW t >= 1.5, both IS halves > 0; veto if pre or S mean IC < 0 with t <= -1.5.

| factor | IS mean | IS t | halves | coverage | pre mean | S mean (t) | decision |
|---|---:|---:|---|---:|---:|---|---|
| dv (anchor, fixed 50%) | 0.044 | 1.68 | 0.083 / 0.002 | 1.00 | -0.031 | -0.029 (-1.78) | anchor; would be vetoed as an ordinary factor |
| gpa | 0.044 | 2.01 | 0.020 / 0.069 | 0.89 | 0.004 | 0.022 (0.94) | ADMIT |
| accr | 0.038 | 1.66 | 0.051 / 0.025 | 0.98 | 0.036 | 0.014 (0.87) | ADMIT |
| op | -0.003 | -0.15 | -0.025 / 0.020 | 0.86 | 0.001 | 0.033 (2.16) | no (IS); long-bear candidate |
| evol | -0.005 | -0.26 | | 0.93 | -0.033 | 0.040 (2.24) | no; veto (pre t -1.65) |
| fcfp | 0.023 | 1.10 | 0.013 / 0.033 | 0.99 | -0.010 | 0.055 (3.23) | no (IS); long-bear candidate |
| ep | -0.077 | -2.67 | | 0.99 | -0.052 | 0.009 | no; veto |
| bm | -0.049 | -1.68 | | 0.96 | -0.047 | 0.016 | no |
| others (mcap, lev, ag, mom, hi52, lowvol, lowbeta, shy, rev21) | between -0.03 and +0.03 | < 1.2 | | | | | no |
| sue | NaN in v2.1 (per-share basis not verifiable) | | | | | | dropped |
Composite fixed by PROTOCOL 5: dv 0.5, gpa 0.25, accr 0.25.
