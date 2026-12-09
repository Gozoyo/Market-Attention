# Round 11: attention narrative, ML for diversification, long-short hedges

Exploration round on top of F3 (F3's own files are unchanged).

| File | Content |
|---|---|
| `narrative.md` | The story ("follow the crowd when it is calm, hedge the crowd when it panics"), the crowd in history before technology, the rule-by-rule mapping and the intuition behind every parameter, references |
| `protocol.md` | Variants, panic definition, selection rule, fixed before the runs; Record 1 (trial fixes) and Amendment 1 (phase-3 list, fixed before phase 3) |
| `report.md` | Results: screening 2010–19, out-of-sample 2000–09 and 2020–26, the six course windows, bootstrap, bear-market panic hedges, neighbours, conclusions |
| `attempts.md` | Every QuantConnect backtest with its id (project `R11 Crowd`, 40704907) |
| `code/main.py` | One engine; the project parameter `v` selects the variant. The default string reproduces F3 exactly |
| `code/qc_page_r11.js` | Browser helper used to drive QuantConnect's API from the logged-in page and compute the statistics |
| `code/make_tables.py` | Converts exported statistics to tables |
| `results/runs.json` | Run list |

**Headline.** No variant beats F3 in a way the data can show. HRP sizing helps only in 2010–19 (a defensive tilt). Shorting the crowd names without fundamental support *in panic* (B4) turned 2008 from −22.8% into +4.5% and cut the 2000–09 drawdown from 48.5% to 32.3%, but costs in V-shaped corrections (2010–19 Sharpe 0.87 vs 1.07).
