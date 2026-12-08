"""Generate research reports from accepted aggregate tables only."""
from pathlib import Path
import json
import pandas as pd
root=Path(__file__).resolve().parent
r=pd.read_csv(root/'results/results.csv');cases=['B','EW','G','H','IV']
p=r[r.period=='primary_2015_2019_continuous'].set_index('case').loc[cases]
full=r[r.period=='full_2010_2019_with_fallback'].set_index('case').loc[cases]
names={'B':'Elastic Net','EW':'Equal weight','G':'Shallow GBDT','H':'Capped HRP','IV':'Capped inverse variance'}
def table(frame):
    lines=['| Arm | Net total return | Net CAGR | Sharpe | Max DD | Longest DD, days | Turnover/year | Daily vol |',
           '|---|---:|---:|---:|---:|---:|---:|---:|']
    for c,z in frame.iterrows():
        lines.append(f'| {c}: {names[c]} | {z.return_pct:.2f}% | {z.cagr_252_pct:.2f}% | {z.sharpe_bil:.3f} | {z.maxdd_pct:.2f}% | {z.longest_calendar_days:.0f} | {z.half_turnover_annualized:.2f}× | {z.daily_vol_pct:.3f}% |')
    return '\n'.join(lines)
ci=pd.read_csv(root/'results/primary_sharpe_intervals.csv')
ci21=ci[ci.block_length==21]
ci_table='| Contrast | Δ Sharpe | Simultaneous 95% interval |\n|---|---:|---:|\n'+'\n'.join(
    f'| {z.contrast} | {z.delta_sharpe:+.3f} | [{z.simultaneous_lower:.3f}, {z.simultaneous_upper:.3f}] |' for z in ci21.itertuples())
years=r[r.period.isin([str(y) for y in range(2015,2020)])].pivot(index='period',columns='case',values='return_pct').loc[:,cases]
year_table='| Year | B | EW | GBDT | HRP | IV |\n|---|---:|---:|---:|---:|---:|\n'+'\n'.join('| '+str(y)+' | '+' | '.join(f'{x:.2f}%' for x in row)+' |' for y,row in years.iterrows())
ids=json.loads((root/'audit/official_completions.json').read_text())
id_table='| Arm | QC backtest ID |\n|---|---|\n'+'\n'.join(f"| {z['case']} | `{z['backtest_id']}` |" for z in ids)
report=f'''# GBDT 行业评分与 HRP 风险配置：QC 实验结论

2026-12-08。**本轮不建议用 GBDT 替换 B。HRP 有缩短最长回撤恢复期的取舍，但未显示优于简单逆方差配置的新增收益或 Sharpe 证据。** 技术实现已经完成，负结果应如实进入项目研究，而不能为了技术分宣称有 alpha。

## 主要比较期：2015–2019

{table(p)}

Return 为累计净收益，CAGR 按 252 个交易日年化。Sharpe 使用同期 BIL 调整价收益代理作为无风险参考；最长回撤为高点到首次恢复的**日历天数**。本表五组最长回撤均已恢复。换手为 `0.5 × 实际成交绝对金额 / 前一日净值` 后年化，包含 BIL；日波动为净日收益样本标准差。费用仍是所有 ETF/BIL 成交金额的 10bp；额外滑点为零，融资假设保持原样，五组实际融资费均为零。

![Primary comparison](results/primary_comparison.png)

连续账户从 2010 年运行；B/G 在 2010–2014 使用相同的动量初始化规则，2015 年起才有季度滚动拟合的 ML 预测。因此主要 ML 比较使用 2015–2019，并保留 2014 年末真实净值和持仓。2010–2019 已是看过的开发数据，不能包装成全新的未触碰样本外；此前五段课程 OOS/压力窗口未参与本轮请求、训练、验证或调参。

## GBDT 到底有没有贡献

G 相对 B：五年累计收益少 {p.loc['B','return_pct']-p.loc['G','return_pct']:.2f} 个百分点，Sharpe 低 {p.loc['B','sharpe_bil']-p.loc['G','sharpe_bil']:.3f}，最大回撤多 {p.loc['G','maxdd_pct']-p.loc['B','maxdd_pct']:.2f} 个百分点，最长恢复期多 {p.loc['G','longest_calendar_days']-p.loc['B','longest_calendar_days']:.0f} 天。年化换手为 B 的 {p.loc['G','half_turnover_annualized']/p.loc['B','half_turnover_annualized']:.2f} 倍。按成交额/前日净值归一化，额外费用约为每年 {20*(p.loc['G','half_turnover_annualized']-p.loc['B','half_turnover_annualized']):.1f}bp；这只是实际费用强度差，不能当作完整 CAGR 差的精确分解。

59 个已成熟的月初预测截面、573 个 ETF-月观测中，G 相对训练均值预测的 R² 为 **−0.0501%**，B 为 **−0.0809%**：误差改善极小，两者都没有胜过这个简单预测参考。G 的平均截面 rank IC 为 **−0.0133**。B 的 59 个月中有 35 个月为常数预测，24 个可定义 IC 的月份均值为 0.0081；不能把其未定义月份隐去后声称 B 的 IC 很强。2019 年 12 月的完整 21 日预测结局延伸到 2020，因此预测诊断不使用该月；回测收益仍完整包含 2019 年。

20 次季度拟合**全部选择深度 1、50 棵树**。时间验证没有支持更复杂的深度 2 或 100 棵树。树桩能学习单变量非线性阈值，输入中预先存在的动量×DV 特征也可被使用；本轮没有证据证明学习更复杂的变量交互改善了结果。模型使用相同七个特征、相同标签、相同 rank-to-budget 映射和执行规则，未用收益扩展参数网格。

一个待检验的机制解释是：GBDT 即使预测差异很小也产生不同排名，而排名映射会转成明确仓位差；这种做法可能放大弱信号。EN 在多数季度收缩为常数，自动接近 EW。该解释与低预测能力和较高换手相符，但本轮没有额外测试“置信度加权”版本，因此它仍是下一轮假设，不能当成已证实的因果分解。

G 的最长回撤从 **2015-05-21 到 2016-12-07（566 天）**；B 同一高点到 2016-07-08 恢复。GBDT 在五个年度中仅 2018 年收益胜过 B，不宜只挑 2018 年展示。

## HRP 的收益来自哪里

H 相对 EW 的五年累计净收益仅多 **{p.loc['H','return_pct']-p.loc['EW','return_pct']:.2f} 个百分点**，Sharpe 多 **{p.loc['H','sharpe_bil']-p.loc['EW','sharpe_bil']:.3f}**，最长回撤缩短 **{p.loc['EW','longest_calendar_days']-p.loc['H','longest_calendar_days']:.0f} 天**。但在简单 IV 对照面前，H 累计收益少 **{p.loc['IV','return_pct']-p.loc['H','return_pct']:.2f} 个百分点**，Sharpe 低 **{p.loc['IV','sharpe_bil']-p.loc['H','sharpe_bil']:.3f}**，年化换手由 **{p.loc['IV','half_turnover_annualized']:.2f}× 增至 {p.loc['H','half_turnover_annualized']:.2f}×**。其可见收益是最长恢复期由 **377 天缩至 333 天**，最大回撤仅改善约 **0.07 个百分点**。

H 在 2015–2019 平均分配约 18.93% 行业预算给必需消费、14.17% 给公用事业、12.33% 给医疗；IV 对应为 16.70%、11.86%、10.66%。这是行业预算、未乘总股票仓位，后上市 ETF 在此前月份按零计入平均。H 的平均行业 HHI 为 **0.1272**，IV 为 **0.1148**，且 H 有 7/60 个月触发 25% 上限，IV 为 0/60。因此本样本中 H 的行业名义权重更集中；不能用“HRP 天然更分散”作为结果解释。

HRP 的技术内容是相关性距离、层次聚类、递归风险分配，属于**无监督风险配置**。IV 对照用同一 126 日协方差、相同 25% 上限和执行口径，排除了仅因偏向低方差行业而误记成聚类收益的解释。本轮 H−IV 没有显示新增收益优势。共同波动率控制会因行业书本不同而产生不同总股票仓位，因此这些差值衡量可交易策略整体，不能宣称是固定股票敞口下的纯 alpha。

H 的平均股票敞口为 **95.75%**，EW 为 94.10%，IV 为 95.12%；H 的日波动为 **0.674%**，EW 为 0.702%，IV 为 0.682%。这里确实观察到了在较高平均股票敞口下略低的日波动，符合“通过风险配置控制风险”的思路。其改善幅度和收益取舍仍须与简单 IV 一起评估。

## 每一年均保留

{year_table}

![Yearly returns](results/yearly_returns.png)

HRP 在 2018 年仍亏损 6.95%，同期 IV 亏损 6.30%。它没有独立的熊市获利机制，也不是对冲仓位。已有研究支持测试非线性预测与层次配置，但不能代替本样本的比较证据，详见 [文献与方法来源](references.md)。

## 完整 2010–2019：用于披露，不能全部归功于监督学习

{table(full)}

全十年 H/IV 的表现较强，优势较多来自 2010–2014；此阶段 B/G 仍在用共同动量初始化。用全十年的 H−B 结果宣称“HRP 胜过滚动 Elastic Net”会混淆阶段。完整十年、两半和每个年度的 65 行结果均见 [results.csv](results/results.csv)。

## 不确定性与过拟合

{ci_table}

上表为主要期、21 日配对循环区块、2,000 次抽样、seed58510，对五个预先声明的 Sharpe 对比同时构造区间；63 日区块敏感性结果也全部跨零，见 [完整区间](results/primary_sharpe_intervals.csv)。这说明本轮没有足够证据证明新增模块提高 Sharpe，也不构成“真实效果严格等于零”的证明。区间未覆盖此前所有策略搜索，也未在每次抽样中重新拟合模型。

ETF 只有 9–11 个且高度相关，573 个 ETF-月并非 573 个独立市场环境。年度时间切分、标签清洗边界、浅树和最小叶子比例只能控制部分过拟合风险。当前期间已经看过，未来验证必须如实标注其是否真正未被用于研究。这里没有为了改善结果改参数或再打开之前五段窗口。

## 对 main strategy 与技术分的建议

1. **保留 B 作为既有预测对照，暂不升级 GBDT。** 当前数据没有支持更换预测模块；GBDT 的完整实现、时间 CV、负结果和失败原因本身可作为研究贡献。
2. **HRP 保留为风险配置候选，IV 保留为必需的简单对照。** 若项目明确优先缩短恢复时间，H 展示了少量收益和更多换手换取 44 天恢复改善的样本内取舍；当前证据不足以称其整体优于 IV，更不足以单凭技术复杂度选为主策略。
3. **把技术分建立在真实的方法与检验上。** B/GBDT 是监督学习，HRP 是无监督聚类；报告展示适用环节、因果时间顺序、复杂度选择、独立对照和审计。教授是否认可及具体得分不能保证。该 ETF 模块结果也不能直接宣称已改善 Round 9 的 F3 个股组合。

## 验证与可复现性

五组均为 QuantConnect 原生账户，各 2,516 个交易日、零拒单；15 项合成/边界测试通过。5,032 组风险预算以另一种递归和上限求解实现独立复算，最大误差 2.22e−16。原生决策、整股 sizing、实际成交及 10bp 费用、现金/持仓/分红桥接全部通过。

B/EW 与上一轮**每一日净值及全部成交完全一致**。B 的 52 个 distance 日志字段只存在最大 1.11e−16 的求和舍入差；不改变任何交易。详见 [对照复现](results/control_reproduction.json)、[差异说明](results/control_difference_explanation.json) 和 [审计凭据](audit/input_receipt.json)。

{id_table}

项目 [40675207](https://www.quantconnect.com/project/40675207)，LEAN v2.5.0.0.18316。QC 依赖版本、冻结参数、输入与源码 SHA、失败初始化记录和数据传递修正均保留。两次初始化失败没有交易；随后以相同 SHA 的输入在 QC 内部项目资源中传递，未改金融规则。账户文件同步存在延迟，报告只使用全部到齐且通过审计的结果。见 [协议](protocol.md)、[技术修正](transport_amendment.md)、[复现步骤](REPRODUCTION.md)。

原始行情、DV、完整预测和账户/成交明细留在 QC。公开研究包只含源码、汇总、图表和凭据。`data/receipt_*.json` 内的 QC 默认统计仅作官方来源记录；最终比较使用 `results/results.csv` 的统一交易日口径。局限包括信号/BIL 的调整价比率代理、10bp 费用假设、未独立分页比对官方订单事件、未验证 sizing 报价年龄、ETF 历史行业定义变化，以及尚未验证接回 F3 个股组合。
'''
(root/'report_zh.md').write_text(report,encoding='utf8',newline='\n')
readme=f'''# Sector ETF ML experiment: shallow GBDT and capped HRP

**The primary development comparison does not support replacing Elastic Net with GBDT. HRP shortened the longest recovery episode, but did not outperform the simple inverse-variance control on return or Sharpe.** This additive experiment does not change the repository's submitted strategy.

[中文完整解读](report_zh.md) · [Frozen protocol](protocol.md) · [Reproduction](REPRODUCTION.md) · [Sources](references.md)

## Primary forward development comparison, 2015–2019

{table(p)}

All metrics are after 10bp costs on every ETF/BIL fill. Sharpe uses a matched BIL adjusted-return proxy. Turnover is half absolute filled notional divided by prior-close NAV, annualized, including BIL. Drawdown duration uses calendar days; all longest episodes in this table recovered. Monthly allocation and the existing daily volatility cap are common across arms. Native financing costs were zero.

![Primary comparison](results/primary_comparison.png)

Continuous accounts span 2010–2019. B/G use the original momentum fallback during 2010–2014, then quarterly expanding model fits from 2015. The five previously viewed course OOS/stress windows were not used. These are forward-generated predictions within already-observed historical development data, not a new untouched test set.

## Attribution

- **G−B:** −10.40 percentage points total return, −0.129 Sharpe, +2.09 pp maximum drawdown, +152 calendar days longest recovery, and 1.94 times turnover. G beat B in only one of the five primary years. Its mean monthly rank IC was −0.0133 and prediction R² against the trailing training-mean forecast was −0.0501%. All 20 quarterly CV selections chose depth 1 and 50 trees; the grid was not expanded after observing results.
- **H−EW:** only +0.13 pp cumulative return and +0.025 Sharpe, with 81 fewer days in the longest recovery episode. **H−IV:** −1.98 pp return, −0.017 Sharpe, 44 fewer recovery days, approximately 0.07 pp lower MDD and higher turnover. The hierarchy has no demonstrated incremental return benefit over simple variance weighting in this primary period.
- HRP's average sector HHI was 0.1272 versus IV's 0.1148. Its sector weights were more concentrated, with larger staples/utility/healthcare budgets. Do not equate the algorithm's name with an empirical diversification benefit.
- HRP had 95.75% average equity exposure versus EW's 94.10% and IV's 95.12%, while daily volatility was 0.674%, 0.702% and 0.682%, respectively. This is a modest risk-composition benefit observed alongside higher equity exposure, with the return/turnover tradeoff retained.

{ci_table}

Intervals jointly cover the five prespecified Sharpe contrasts at the primary 21-session block length (2,000 paired circular-block draws, seed58510). The 63-session sensitivity intervals also cross zero. They do not correct all preceding model searches or model-refitting uncertainty. A weak result is retained, not relabeled as evidence of no possible effect.

## Full 2010–2019 disclosure

{table(full)}

HRP/IV look stronger over the full decade, partly because the first half compares them against B/G's momentum fallback. Do not attribute that whole-period difference to a supervised-learning comparison. [All 65 period/arm rows](results/results.csv), [effects](results/effects.csv), [prediction diagnostics](results/prediction_summary.csv) and [yearly figure](results/yearly_returns.png) are retained.

## Implementation and verification

GBDT reuses B's seven causal features, next-session-close to t+22-close excess-return label, monthly training observations and purged annual forward CV. Four shallow-tree choices are selected on pooled prediction MSE. HRP uses 126 trailing daily returns, correlation distances, single linkage, recursive bisection and a 25% sector cap. IV uses the same covariance and cap; it is a required non-ML diagnostic. Neither H nor IV predicts returns, and these long-only policies have no independent bear-market profit mechanism.

All five native accounts completed with 2,516 sessions and zero rejected orders. Fifteen synthetic/boundary checks passed in QC. Independent risk-weight replay checked 5,032 budgets with maximum discrepancy 2.22e−16. Cash, positions, dividends, sizing, fills, costs and frozen-source provenance passed the native audits. B/EW reproduced every parent-study NAV and fill exactly; B's 52 distance-log discrepancies are at most 1.11e−16 and do not affect trading.

{id_table}

Project [40675207](https://www.quantconnect.com/project/40675207), LEAN v2.5.0.0.18316. The two pre-trading initialization failures and the unchanged-input transport fix are documented in [transport_amendment.md](transport_amendment.md). Provider data and full ledgers remain in QC; generated `frozen_payload_*.py` and `execution_input.py` contain cloud-only input resources and are intentionally absent here. The manifest records their hashes. Native completion receipts may contain QC default statistics; the comparable final metrics are in `results/results.csv`.

The GBDT implementation is supervised ML and HRP is unsupervised hierarchical risk allocation. They belong in the technical research record. Actual course credit depends on the professor; complexity alone does not establish economic value. Integration into the F3 individual-stock strategy remains untested.
'''
(root/'README.md').write_text(readme,encoding='utf8',newline='\n')
print(p[['daily_vol_pct','avg_equity_pct','trade_fees_usd','funding_usd','longest_peak_date','longest_end_date']].to_string())
print('REPORTS_WRITTEN',len(report),len(readme))
