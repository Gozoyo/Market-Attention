"""All configurations in the first public-model round, with sources.

`variant_of` marks configurations that are the same model with one parameter changed,
so independent strategies and parameter variants are never counted together.
"""
from strategies import (BuyHold, Momentum, High52, FrogInPan, Clenow, MarketFilter,
                        ResidualMomentum, ETFRotation, SectorLeaders, Breakout, MLRank, MADistance, load_ff3)

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def tag(s, variant_of=None, group="stock"):
    s.variant_of = variant_of
    s.group = group
    return s


def build_registry(ff_path):
    ff = load_ff3(ff_path)
    R = {}

    def add(s, **kw):
        R[s.name] = tag(s, **kw)

    add(BuyHold("SPY"), group="benchmark")
    add(BuyHold("RSP"), group="benchmark")

    jt = "Jegadeesh & Titman (1993) J. Finance 48(1); 12-1 formation as in Fama-French UMD"
    add(Momentum("JT_MOM12_1_top50_M", n=50, schedule="M", source=jt,
                 rules="Month end: rank by return t-252..t-21; hold top 50 (~10%) equal weight; reset monthly."))
    add(Momentum("JT_MOM12_1_top50_Q", n=50, schedule="Q", source=jt,
                 rules="Same score; rebalance only at quarter end."), variant_of="JT_MOM12_1_top50_M")
    add(Momentum("NM_MOM12_7_top50_M", look=252, skip=147, n=50, source="Novy-Marx (2012) J. Fin. Econ. 103(3), 'Is momentum really momentum?'",
                 rules="Month end: rank by return t-252..t-147 (months 12 to 7); top 50 equal weight."))
    add(High52("GH_52wHigh_top30pct_K6", n=150, cohorts=6, source="George & Hwang (2004) J. Finance 59(5), '52-week high and momentum investing'",
               rules="Month end: rank by close / max close of the last 252 days; new cohort = top 150 (~30%) EW, each cohort held 6 months (overlapping, K=6)."))
    add(ResidualMomentum("BHM_ResidMom_top50_M", ff=ff, n=50,
                         source="Blitz, Huij & Martens (2011) J. Empirical Finance 18(3), 'Residual momentum'; Ken French factors",
                         rules="Month end: FF3 regression on 36 monthly returns; score = sum/std of residuals in months t-12..t-2; top 50 EW."))
    add(FrogInPan("GV_QuantMom_FIP_top25_Qs", pre_n=50, n=25, schedule="Qs",
                  source="Gray & Vogel (2016) 'Quantitative Momentum'; Da, Gurun & Warachka (2014) RFS 27(11) 'Frog in the pan'",
                  reproduction="public rules; 500-stock universe so 50 -> 25 instead of 100 -> 50",
                  rules="End of Feb/May/Aug/Nov: top 50 (10%) by 12-1 return, keep the 25 with lowest information discreteness; EW."))
    add(Clenow())
    add(Momentum("BSC_VolTarget_MOM12_1_top50_M", n=50,
                 exposure=MarketFilter.vol_target(0.12, 126),
                 source="Barroso & Santa-Clara (2015) J. Fin. Econ. 116(1), 'Momentum has its moments' (12% target, 6-month realised vol)",
                 reproduction="approximation: long-only basket scaled instead of long-short WML",
                 rules="JT basket; invested fraction = min(1, 12% / realised 126-day vol of the basket); rest cash."),
        variant_of=None)
    add(Momentum("Faber_SPYfilter_MOM12_1_top50_M", n=50, exposure=MarketFilter.spy_sma(10),
                 source="Faber (2007) J. Wealth Mgmt 'A quantitative approach to tactical asset allocation' (10-month SMA) on the JT basket",
                 reproduction="composite of two public rules",
                 rules="JT basket when SPY >= its 10-month SMA at month end, otherwise all cash."))
    add(Momentum("CGH_State36_MOM6_K6", look=126, skip=21, n=50, cohorts=6, exposure=MarketFilter.market_state(36),
                 source="Cooper, Gutierrez & Hameed (2004) J. Finance 59(3) 'Market states and momentum'; QC Strategy Library #37",
                 reproduction="long-only adaptation: winners only; DOWN state = cash (0%)",
                 rules="Month end: if SPY total return over the past 36 months >= 0, add a top-50 cohort by 6-1 momentum held 6 months (overlapping); otherwise all cash."))
    add(MADistance("AKS_MAD21_200_top50_M", n=50,
                   source="Avramov, Kaplanski & Subrahmanyam (2021) Management Science 67(11) 'Moving average distance as a predictor of equity returns'",
                   rules="Month end: rank by 21-day MA / 200-day MA; top 50 (~10%) EW."))
    add(Momentum("NMV_Buffer_MOM12_1_buy50_hold100_M", n=50, hold_n=100, source=
                 "Novy-Marx & Velikov (2016) RFS 29(1) 'A taxonomy of anomalies and their trading costs' (buy/hold spread)",
                 rules="JT score; buy top 50, keep a holding while it ranks in the top 100; reset to equal weight monthly."),
        variant_of="JT_MOM12_1_top50_M")

    add(SectorLeaders("MG_SectorLeaders_3x10_M", k_sec=3, per_sec=10, sectors=SECTORS + ["XLRE", "XLC"],
                      source="Moskowitz & Grinblatt (1999) J. Finance 54(4) 'Do industries explain momentum?' + within-industry 12-1 momentum",
                      reproduction="approximation: sectors inferred from return co-movement with SPDR ETFs",
                      rules="Month end: top 3 SPDR sectors by mean 3/6/12-month return; in each, the 10 stocks with best 12-1 momentum; 30 names EW."))
    add(Breakout("WC_Breakout_ATH_10ATR42", entry_look=None, atr_mult=10, atr_n=42, max_pos=30,
                 source="Wilcox & Crittenden (2005) 'Does trend following work on stocks?'; ATR 42 from Zarattini, Pagani & Wilcox (2025) SSRN 5084316",
                 reproduction="public rules on S&P 500 members; ATR from closes; 30 equal slots instead of undisclosed/vol-target sizing; fills at next close not open",
                 rules="Daily: buy a member closing at its all-time high (history since 1996) if one of 30 slots is free; exit when the close falls 10 x ATR(42) below its peak since entry, or it leaves the index."))
    add(MLRank("GKX_Ridge_top50_M", model="ridge", n=50,
               source="Gu, Kelly & Xiu (2020) RFS 33(5) 'Empirical asset pricing via machine learning' (price-feature subset)",
               reproduction="approximation: 10 price features, ridge, annual expanding refit",
               rules=MLRank.__doc__))
    add(MLRank("GKX_GBRT_top50_M", model="gbrt", n=50,
               source="Gu, Kelly & Xiu (2020) RFS 33(5); gradient-boosted trees",
               reproduction="approximation: same features as GKX_Ridge, sklearn HistGradientBoosting",
               rules=MLRank.__doc__), variant_of="GKX_Ridge_top50_M")

    add(ETFRotation("Faber_SectorRS_top3_M", SECTORS, cash=["SHY"], k=3, score="avg1_3_6_9_12",
                    source="Faber (2010) 'Relative Strength Strategies for Investing' (SSRN 1585517)",
                    reproduction="public rules; 9 SPDR sector ETFs instead of 10 Fama-French sectors",
                    rules="Month end: rank 9 SPDR sectors by mean of 1,3,6,9,12-month returns; hold top 3 EW."), group="etf")
    add(ETFRotation("Antonacci_GEM_M", ["SPY", "EFA"], cash=["AGG"], k=1, score="ret12", absolute="tbill_first",
                    tbill=["BIL", "SHY"], source="Antonacci (2014) 'Dual Momentum Investing' (Global Equities Momentum), p.101 flowchart",
                    reproduction="public rules; EFA instead of ACWX (longer history); SHY as T-bill before BIL exists (2007)",
                    rules="Month end: if SPY 12m return > T-bill 12m return, hold the better of SPY/EFA by 12m return, else AGG."),
        group="etf")
    add(ETFRotation("Keller_VAA_G4_M", ["SPY", "EFA", "EEM", "AGG"], cash=["LQD", "IEF", "SHY"], k=1, score="13612w",
                    absolute="breadth_all",
                    source="Keller & Keuning (2017) SSRN 3002624 'Breadth momentum and vigilant asset allocation' (VAA-G4)",
                    rules="Month end: 13612W momentum; if all 4 risky > 0 hold the best risky, else the best of LQD/IEF/SHY."),
        group="etf")
    add(ETFRotation("Faber_SectorTrend_SMA10_M", SECTORS, cash=["SHY"], k=9, score="ret12", absolute="sma10",
                    source="Faber (2007) 10-month SMA timing applied to the 9 SPDR sectors",
                    rules="Month end: each sector gets 1/9 if above its 10-month SMA, otherwise that 1/9 sits in SHY."),
        group="etf")
    return R


def build_innovation(ff_path):
    """Round 2 (see docs/05_innovation_experiment_protocol.md): buffer variants on two ranking signals. Parameters fixed in advance."""
    ff = load_ff3(ff_path)
    R = {}

    def add(s, variant_of=None):
        R[s.name] = tag(s, variant_of=variant_of, group="innovation")

    add(BuyHold("SPY"))
    nmv = "Novy-Marx & Velikov (2016) buy/hold spread"
    own = "own test (docs/05_innovation_experiment_protocol.md): conditional buffer"
    for sig, mk in (("MOM", lambda name, **kw: Momentum(name, n=50, **kw)),
                    ("RES", lambda name, **kw: ResidualMomentum(name, ff=ff, n=50, **kw))):
        base = f"{sig}_v1_base_top50"
        add(mk(base, source="baseline", rules="Top 50 by score, equal weight, monthly."))
        add(mk(f"{sig}_v2_buffer100", hold_n=100, source=nmv,
               rules="Buy top 50; keep while rank <= 100."), variant_of=base)
        s3 = mk(f"{sig}_v3_condbuffer100_ma200", hold_n=100, source=own,
                rules="Buy top 50; a holding ranked 51-100 is kept only while close > its 200-day SMA; sell beyond 100.")
        s3.trend_keep = 200
        add(s3, variant_of=base)
        add(mk(f"{sig}_v4_ma200filter_top50", ma_filter=200, source="control: MA filter without buffer",
               rules="Top 50 among stocks closing above their 200-day SMA; no buffer."), variant_of=base)
    return R
