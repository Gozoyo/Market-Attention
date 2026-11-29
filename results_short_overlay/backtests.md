# F1.5 — Backtest ledger

All cloud runs below use QuantConnect project **39649459** (ethan2). Each linked manifest records the submitted parameters, source hashes and compile ID. Its directory holds the saved result and, where available, diagnostics. Failed runs remain in the ledger for reproducibility.

The [research report](../docs/23_us_stock_factors_and_short_overlay.md) explains which results inform the conclusions. Combined allocations and market-signal tests replay the source sleeves and have no separate QuantConnect backtest IDs.

## All-U.S.-stock study

| Saved run | Parameters | Backtest ID | Status |
|---|---|---|---|
| [bottom_decile_audit](../research/ethan2/us_stock_factors/runs/bottom_decile_audit/run.json) | `source_run=e17e9adea729f7e91c6a8ed8af3c503c` | `34b7e8877320c3cf3ea27c1483b1439f` | Completed |
| [combinations_full](../research/ethan2/us_stock_factors/runs/combinations_full/run.json) | `factor_library=combinations, first=2015-01, last=2026-09` | `e17e9adea729f7e91c6a8ed8af3c503c` | Completed |
| [combinations_pilot](../research/ethan2/us_stock_factors/runs/combinations_pilot/run.json) | `factor_library=combinations` | `e8648132bd6bde8ee7820c70940d33da` | Completed |
| [expanded_full](../research/ethan2/us_stock_factors/runs/expanded_full/run.json) | `factor_library=round6, first=2015-01, last=2026-09` | `a97227544a7bf54dd700a00d4e9074a3` | Runtime error |
| [expanded_pilot](../research/ethan2/us_stock_factors/runs/expanded_pilot/run.json) | `factor_library=round6` | `0fe0f7925dc5c0040794c206d941525b` | Completed |
| [expanded_staged](../research/ethan2/us_stock_factors/runs/expanded_staged/run.json) | `factor_library=round6, first=2015-01, last=2026-09` | `f0a00c9090867adbe5ba81960e127501` | Completed |
| [full](../research/ethan2/us_stock_factors/runs/full/run.json) | `first=2015-01, last=2026-09` | `acb1e693c21dc06a5e5cc9af51ec7893` | Completed |
| [ma_context_full](../research/ethan2/us_stock_factors/runs/ma_context_full/run.json) | `factor_library=profit_sma_context, first=2015-01, last=2026-09` | `c12a464dc01160b2fb9a74c5c418cb91` | Completed |
| [ma_context_pilot](../research/ethan2/us_stock_factors/runs/ma_context_pilot/run.json) | `factor_library=profit_sma_context` | `d601a698641135fb7fbee336541b93bc` | Completed |
| [pilot](../research/ethan2/us_stock_factors/runs/pilot/run.json) | `Defaults` | `c249aa3aa0fa5eafdb3df018d11a02f5` | Runtime error |
| [pilot_audited](../research/ethan2/us_stock_factors/runs/pilot_audited/run.json) | `Defaults` | `dc7ae07a37de9add6f19b5dc69d2d650` | Completed |
| [pilot_v2](../research/ethan2/us_stock_factors/runs/pilot_v2/run.json) | `Defaults` | `cf2461565295d1b73e1e16af5b715bf3` | Runtime error |
| [pilot_v3](../research/ethan2/us_stock_factors/runs/pilot_v3/run.json) | `Defaults` | `eab2ab25316428089da21f076a769f4e` | Completed |
| [pilot_validation](../research/ethan2/us_stock_factors/runs/pilot_validation/run.json) | `Defaults` | `92eba9cc870290936e8762cdb42b2b41` | Completed |
| [profit_sma_full](../research/ethan2/us_stock_factors/runs/profit_sma_full/run.json) | `factor_library=profit_sma, first=2015-01, last=2026-09` | `22205d2654d6aa1970c213eb20e4511c` | Completed |
| [profit_sma_pilot](../research/ethan2/us_stock_factors/runs/profit_sma_pilot/run.json) | `factor_library=profit_sma` | `39af342d718fb5e98766a5bc8dc83747` | Completed |

## Short sleeve, stops and position weighting

| Saved run | Parameters | Backtest ID | Status |
|---|---|---|---|
| [full](../research/ethan2/short_book/runs/full/run.json) | `Defaults` | `dbbe21351acd120fe427c322dcc30db8` | Runtime error |
| [full_v2](../research/ethan2/short_book/runs/full_v2/run.json) | `Defaults` | `412ccdf34ba6992eec9ed537bb3b80b9` | Completed |
| [pilot](../research/ethan2/short_book/runs/pilot/run.json) | `start=2022-01-03, end=2022-04-29` | `f9f8b1f47ebaef069bd385038cadf9eb` | Completed |
| [stop_control](../research/ethan2/short_book/runs/stop_control/run.json) | `stops=control` | `408abe9654b8b7f9b7e72157c11a966a` | Completed |
| [stop_pilot](../research/ethan2/short_book/runs/stop_pilot/run.json) | `start=2022-01-03, end=2022-02-28, stops=tight` | `0072ba77adc1a7d36c8c7da71d2329aa` | Completed |
| [stop_rearm_pilot](../research/ethan2/short_book/runs/stop_rearm_pilot/run.json) | `start=2021-01-04, end=2021-03-31, stops=tight` | `b638eb82e31721967fc16915c39a4d78` | Completed |
| [stop_tight](../research/ethan2/short_book/runs/stop_tight/run.json) | `stops=tight` | `6df900c1f4d0c83c30c84baf039707a0` | Runtime error |
| [stop_tight_v2](../research/ethan2/short_book/runs/stop_tight_v2/run.json) | `stops=tight` | `a01dbc8c1f807ea7a7e227f0fa24a35d` | Completed |
| [stop_vol](../research/ethan2/short_book/runs/stop_vol/run.json) | `stops=vol` | `25da8f2a430b6a48612500b0134e7e14` | Completed |
| [stop_wide](../research/ethan2/short_book/runs/stop_wide/run.json) | `stops=wide` | `39d5b5ce2fa94bf92e70224576c30257` | Completed |
| [vol_weighting_pilot](../research/ethan2/short_book/runs/vol_weighting_pilot/run.json) | `start=2020-01-02, end=2020-03-31, weighting=strength_inv_vol, names=30, selection=sma` | `d4f2c1db61b6d68b721bad9e6463b258` | Completed |
| [weighting/profit_equal_30](../research/ethan2/short_book/runs/weighting/profit_equal_30/run.json) | `selection=profit, weighting=equal, names=30` | `7308ac8871a259f4d0d7a2a241624fc7` | Completed |
| [weighting/sma_cap_30](../research/ethan2/short_book/runs/weighting/sma_cap_30/run.json) | `selection=sma, weighting=cap, names=30` | `76e847287bb75915633ef72403c0cf2f` | Completed |
| [weighting/sma_equal_20](../research/ethan2/short_book/runs/weighting/sma_equal_20/run.json) | `selection=sma, weighting=equal, names=20` | `bd0f0a3c39c2ce52f8f1b95df72798c7` | Completed |
| [weighting/sma_equal_30](../research/ethan2/short_book/runs/weighting/sma_equal_30/run.json) | `selection=sma, weighting=equal, names=30` | `5740ba8458f65a2a14f1d8f441bde52c` | Completed |
| [weighting/sma_equal_45](../research/ethan2/short_book/runs/weighting/sma_equal_45/run.json) | `selection=sma, weighting=equal, names=45` | `3a88ffa56916aea106b2724d120de010` | Completed |
| [weighting/sma_inv_vol_30](../research/ethan2/short_book/runs/weighting/sma_inv_vol_30/run.json) | `selection=sma, weighting=inv_vol, names=30` | `04f4fc66e516ef513316ed3020125432` | Completed |
| [weighting/sma_rank_30](../research/ethan2/short_book/runs/weighting/sma_rank_30/run.json) | `selection=sma, weighting=rank, names=30` | `2dada0c136842c3cc34c8e38227a0863` | Completed |
| [weighting/sma_rank_cap_30](../research/ethan2/short_book/runs/weighting/sma_rank_cap_30/run.json) | `selection=sma, weighting=rank_cap, names=30` | `a977f5fc6cf10fe7f0bac05f1f7bfb82` | Completed |
| [weighting/sma_strength_30](../research/ethan2/short_book/runs/weighting/sma_strength_30/run.json) | `selection=sma, weighting=strength, names=30` | `63015da6f5e93a2bff4feefa7b0ee7d8` | Completed |
| [weighting/sma_strength_inv_vol_30](../research/ethan2/short_book/runs/weighting/sma_strength_inv_vol_30/run.json) | `selection=sma, weighting=strength_inv_vol, names=30` | `8c679a0d8f14aa05fb3a5728e2a96469` | Completed |
| [weighting_pilot](../research/ethan2/short_book/runs/weighting_pilot/run.json) | `start=2020-01-02, end=2020-06-30, weighting=equal, names=30, selection=sma` | `5dc7068b5310bff1cb5bc1a40de51ed8` | Completed |

## Long and short sleeves used in the combined simulations

| Saved run | Parameters | Backtest ID | Status |
|---|---|---|---|
| [inverse_short7](../research/ethan2/combined_book/runs/inverse_short7/run.json) | `selection=sma, weighting=inv_vol, names=30` | `ca664d2e44e3b4c40e3c3766c31e660a` | Completed |
| [round63_vc7](../research/ethan2/combined_book/runs/round63_vc7/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20_vc7@all` | `11e74c6062c96f3ed41a9cb0de108470` | Completed |
| [short_vc7_control](../research/ethan2/combined_book/runs/short_vc7_control/run.json) | `stops=control, vol_target=0.07` | `a5554eb22b44cd1850b5347744e34120` | Completed |
| [short_vc7_wide](../research/ethan2/combined_book/runs/short_vc7_wide/run.json) | `stops=wide, vol_target=0.07` | `85e8220740e58fab2a31bf76a37a5c1f` | Completed |

## Baseline F1 diagnostic runs

| Saved run | Parameters | Backtest ID | Status |
|---|---|---|---|
| [all](../research/ethan2/runs/all/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all` | `deaa421e0c935ae08609486dea7f8aa5` | Completed |
| [fwd](../research/ethan2/runs/fwd/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@fwd` | `c61b0b609468eb1db3b2150d2db65fdb` | Completed |

## Related F1 position-weighting research

| Saved run | Parameters | Backtest ID | Status |
|---|---|---|---|
| [dv](../research/ethan2/f1_volatility/runs/dv/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=dv, cache_formation=yes` | `90fc34361fc90c5af643d77b55711774` | Completed |
| [dv_inv21](../research/ethan2/f1_volatility/runs/dv_inv21/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=dv_inv21, cache_formation=yes` | `d91013964adc8e5cf51ce1adb2c681c1` | Completed |
| [dv_uncached](../research/ethan2/f1_volatility/runs/dv_uncached/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=dv, cache_formation=yes` | `232fb0d0f42fecf62b547e376b0fc066` | Completed |
| [equal](../research/ethan2/f1_volatility/runs/equal/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=equal, cache_formation=yes` | `d4356b8bee1b4e212ec1933e0d2cacbe` | Completed |
| [equal_before_id_check](../research/ethan2/f1_volatility/runs/equal_before_id_check/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=equal, cache_formation=yes` | `2e6ffef3d6d8004ae0dca919e1549200` | Completed |
| [inv21](../research/ethan2/f1_volatility/runs/inv21/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=inv21, cache_formation=yes` | `6453cf30f50a1186e97a06ffbec20632` | Completed |
| [inv63](../research/ethan2/f1_volatility/runs/inv63/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=inv63, cache_formation=yes` | `a2eb3d2e4df9d31d77d9e42f312328d8` | Completed |
| [pilot](../research/ethan2/f1_volatility/runs/pilot/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@oosB, position_weighting=inv21, cache_formation=yes` | `ee06f18e5f7ddd11b8aa7c8ca1a67042` | Completed |
| [target07/dv](../research/ethan2/f1_volatility/runs/target07/dv/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=dv, cache_formation=yes, vol_target_pct=7` | `09e0d57498afc10c7196c4293462811b` | Completed |
| [target07/dv_inv21](../research/ethan2/f1_volatility/runs/target07/dv_inv21/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=dv_inv21, cache_formation=yes, vol_target_pct=7` | `10f8b4a93f08b156deca42eb992fb315` | Completed |
| [target07/equal](../research/ethan2/f1_volatility/runs/target07/equal/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=equal, cache_formation=yes, vol_target_pct=7` | `7c65d0486421ec345b4e374d0dd164ab` | Completed |
| [target07/inv21](../research/ethan2/f1_volatility/runs/target07/inv21/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=inv21, cache_formation=yes, vol_target_pct=7` | `7748b055fa852a9abc5159df7894537b` | Completed |
| [target07/inv63](../research/ethan2/f1_volatility/runs/target07/inv63/run.json) | `run=F1\|dv=0.5,gpa=0.25,accr=0.25\|p50_k15_b30_cap20@all, position_weighting=inv63, cache_formation=yes, vol_target_pct=7` | `68fa0fdd6c44f173082a1ab6f49341b4` | Completed |
