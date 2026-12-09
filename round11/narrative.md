# Round 11 narrative: attention, fundamental support, and the crowd's two states

> One-line version: **"Follow the crowd when it is calm, hedge the crowd when it panics."**
> One indicator runs through the whole strategy — **market attention, measured by dollar volume** — and every rule answers one question about the crowd: *where is it*, *is it right*, *how much of it*, *is it panicking*.

## 1. Why attention, and why this is not "a technology strategy"

F3 ended up as a technology-heavy book, and the obvious objection is that we chose what won in 2010–2026. The narrative has to survive the question "what would this rule have done before technology was the crowd?". History says the crowd has always concentrated somewhere, and the place changes:

| Era | Where the crowd was | What happened | What separated survivors |
|---|---|---|---|
| 1840s, 1900s | Railroads (the largest share of listed US equity around 1900) | Repeated manias and busts | Lines with real traffic and cash flow survived consolidation |
| 1920s | Radio, utilities holding companies | 1929–32 | Leverage and pyramided holding structures failed first |
| 1960s "go-go years" | Conglomerates, "computer" stocks | 1969–70: conglomerates −86% on average, computer stocks −80%, technology stocks −77% (Brooks, *The Go-Go Years*) | Growth manufactured by acquisitions and flexible accounting collapsed (Briloff 1970) — **earnings not backed by cash** |
| 1972–74 | The Nifty Fifty (Xerox, Polaroid, Avon, Coca-Cola, Merck …) | −40% to −90% in 1973–74 | Siegel (1995/1998): consumer and pharmaceutical franchises with real profitability compounded for 25 years; every technology name of the list (IBM, Xerox, Polaroid, Kodak, DEC) underperformed afterwards. The group was only slightly overvalued on average |
| 1980 | Energy | Oil price collapse 1981–86 | — |
| 1999–2000 | Internet, telecom, technology (~31% of the market at the peak) | −78% (Nasdaq) | Firms with gross profits and cash earnings recovered; profitless attention names did not |
| 2006–07 | Banks, housing, energy (~15% of the index in mid-2008) | 2008 | Balance-sheet quality |
| 2020s | Large technology (~32–37% of the US market in 2024–26) | ? | ? |

Two regularities repeat in every row: **(a)** the crowd concentrates in one theme, and a book that follows the crowd concentrates with it; **(b)** attention backed by real, cash-generating profits survives the bust, attention without it does not. Technology is today's crowd, not a law of nature. So the rules must find the crowd from the data each month (not hard-wire five sectors), demand fundamental support, stop any one theme from owning the book, and protect the book when the crowd turns.

## 2. Four facts from the literature, one rule each

| Question about the crowd | Evidence | Rule in the strategy |
|---|---|---|
| **Where is the crowd?** | Attention is a scarce resource; investors buy what grabs attention (Barber & Odean 2008); unusual volume is followed by higher returns (Gervais, Kaniel & Mingelgrin 2001); attention is real price pressure (Da, Engelberg & Gao 2011) | Candidates = the most traded stocks (63-day dollar volume). Themes found by clustering their co-movement (Track A) |
| **Is the crowd right?** | High-volume stocks behave like glamour stocks and reverse fastest (Lee & Swaminathan 2000); gross profitability predicts returns (Novy-Marx 2013); accrual-heavy earnings disappoint (Sloan 1996); overpricing sits in the short leg because shorting is hard (Stambaugh, Yu & Yuan 2012) | Long only attention **with** fundamental support (gross profitability, low accruals). Short attention **without** it (Track B, B3/B4) |
| **How much of the crowd?** | One theme can be 77% of the trading (technology, 2000). Risk, unlike return, is predictable: volatility clusters (Engle 1982) and co-movement structure is stable enough to estimate (López de Prado 2016, HRP) | Budget themes by risk, tilted by attention, not by attention alone (Track A); volatility cap |
| **Is the crowd calm or panicking?** | Momentum/crowd-following profits are high after up markets and among high-volume stocks (Cooper, Gutierrez & Hameed 2004; Hou, Peng & Xiong 2009), and crash in "panic states" after declines with high volatility (Daniel & Moskowitz 2016) | Calm = follow the crowd fully. Panic (SPY below its 200-day average **and** 21-day volatility above 15%) = hedge the crowd's exposure (Track B) |

## 3. "Calm follow, panic hedge" mapped onto the actual rules

| State | Measured how (yesterday's close, daily) | What the book does | Why |
|---|---|---|---|
| **Calm** | SPY above its 200-day average, or SPY's 21-day volatility at or below 15% | Hold the 15 supported crowd leaders, sized by attention within risk budgets; volatility cap keeps total risk ≤ 15% | Crowd-following pays in up/calm states (Cooper et al.; Hou et al.) |
| **Panic** | SPY below its 200-day average **and** 21-day volatility above 15% | Keep the quality names but short the crowd against them (index, crowd sector ETFs, or the unsupported crowd names); the cap is measured on the hedged book, so it cuts less stock | Crowd-following crashes in panic states (Daniel & Moskowitz); a hedge removes the crowd's direction while keeping the selection, and it is lifted the day the state ends — no slow rebuild like the cap (Covid 2020: F3 earned 8.8% while SPY rose 38.9% from the low) |

The two conditions of the panic state each mean something: the 200-day average is the crowd's long-run consensus price (falling below it means the crowd has turned seller), and 15% is the market's long-run average volatility (above it the crowd is moving faster than normal). Either alone is common and noisy; together they mark the state the literature identifies.

## 4. Parameter intuition (the story behind every number)

| Parameter | Value | Concrete intuition | Neighbours tested |
|---|---|---|---|
| Dollar-volume window | 63 trading days | One earnings quarter: attention resets with each report; shorter windows chase news days, longer ones lag the theme | (inherited) |
| Number of names | 15 | Enough to hold 4–6 themes with 2–4 names each; with 10 names one theme is one stock, with 30 the book becomes the index (F1 test: 10 → Sharpe 1.07, 20 → 0.97) | 10 / 20 (Round 9) |
| Candidate pool | 100 most traded (themes) / slots × 10⁄3 (per theme) | 100 ≈ the stocks that carry ~60% of S&P 500 trading — "the crowd"; the 10⁄3 ratio means every slot has ~3 candidates to choose from | 30 / 75 / 100 (Round 9: flat) |
| Number of themes K | 6 | After removing the market factor, US large caps split into ~5–6 co-moving blocks (growth/tech, healthcare-staples, financials, energy-materials, industrials-cyclicals, utilities-rates). Fewer merges defensives into one blob; more creates themes of 2–3 stocks | 4 / 8 |
| Composite weights | 0.50 / 0.25 / 0.25 | Attention is the main line (half); the two support checks — "does the business earn on its assets" and "is the profit cash" — get equal say | Round 9 table |
| Keep rule | rank within 2 × slots | A name is sold only when it is no longer even in the top half of the candidates: turnover is spent only on real changes, not rank noise | (inherited) |
| Single-name cap | 20% | No stock can do more than a fifth of the damage; similar in spirit to the 25%/5% diversification rule of US funds | (inherited) |
| Volatility target | 15% | The market's long-run average volatility: the cap only bites when the book is riskier than an ordinary market | 10–20% (Round 9) |
| Volatility window | 21 days | One month: long enough to measure, short enough to react inside a crash (volatility half-life is a few weeks) | (inherited) |
| Trade band | 0.10 | A 10-point exposure change costs ~2 bp at 10 bp a side; smaller moves are noise, not information | (inherited) |
| Panic trend | 200 days | The most-watched long-run trend line: when the crowd's own reference breaks, behaviour changes | 100 |
| Panic volatility | 15% | Same as the target: "faster than a normal market" | 12% / 20% |
| Hedge ratio | 1.0 × beta | Removes the crowd's direction exactly, keeps the stock selection | 0.5 |
| Short leg size | 30% of the stock book | Large enough to matter (≈ beta 0.3 offset), small enough that one bad short squeeze costs < 1% of NAV | 20% / 50% |
| Junk basket | 10 names | Spread the idiosyncratic risk of shorts (one short can rise without limit) | — |
| Borrow fee | 0.50% stocks, 0.25% ETFs per year | General-collateral rates for liquid large caps and sector ETFs | — |

## References (new in Round 11)

- Barber, B. & Odean, T. (2008). All that glitters. *Review of Financial Studies*.
- Briloff, A. (1970). Accounting practices and the merger movement. *Notre Dame Law Review*.
- Brooks, J. (1973). *The Go-Go Years*.
- Cooper, M., Gutierrez, R. & Hameed, A. (2004). Market states and momentum. *Journal of Finance*.
- Da, Z., Engelberg, J. & Gao, P. (2011). In search of attention. *Journal of Finance* 66(5).
- Daniel, K. & Moskowitz, T. (2016). Momentum crashes. *Journal of Financial Economics*.
- Gervais, S., Kaniel, R. & Mingelgrin, D. (2001). The high-volume return premium. *Journal of Finance* 56(3).
- Hou, K., Peng, L. & Xiong, W. (2009). A tale of two anomalies: the implications of investor attention for price and earnings momentum. Working paper.
- Lee, C. & Swaminathan, B. (2000). Price momentum and trading volume. *Journal of Finance* 55(5).
- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management*.
- Siegel, J. (1995). The Nifty-Fifty revisited: do growth stocks ultimately justify their price? *Journal of Portfolio Management*.
- Stambaugh, R., Yu, J. & Yuan, Y. (2012). The short of it: investor sentiment and anomalies. *Journal of Financial Economics*.
- Plus the F3 report's references (Novy-Marx 2013; Sloan 1996; Engle 1982; Moreira & Muir 2017; …).
