"""Render accepted aggregates; never fits or chooses a new strategy parameter."""
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parent

def table(frame,columns,labels):
    lines=['| '+' | '.join(labels)+' |','|'+'|'.join(['---']*len(columns))+'|']
    for _,r in frame.iterrows():
        vals=[]
        for c in columns:
            x=r[c]
            if c=='longest_calendar_days':x=str(int(x))+('†' if r.get('longest_censored',False) else '')
            elif isinstance(x,(float,int)):x=f'{x:.3f}' if 'sharpe' in c else f'{x:.2f}'
            vals.append(str(x))
        lines.append('| '+' | '.join(vals)+' |')
    return '\n'.join(lines)

def main():
    data=json.loads((ROOT/'results/aggregate_analysis.json').read_text())
    assert data['status']=='PASS_NATIVE_F3_REPAIR_EN_ANALYSIS'
    results=pd.DataFrame(data['results']);intervals=pd.DataFrame(data['primary_sharpe_intervals'])
    cols=['case','return_pct','cagr_252_pct','sharpe_bil','maxdd_pct','longest_calendar_days','daily_vol_pct','half_turnover_annualized','avg_equity_pct']
    labels=['组别','净累计收益%','净年化收益%','Sharpe','最大回撤%','最长回撤天数','日波动%','年化单边换手倍数','平均股票仓位%']
    parts=['# 修复 F3 后的 Elastic Net 个股配置对照',
           '本报告只接受通过账户审计的 QuantConnect 原生回测。2010–2019 是已参与先前研究的开发区间，不是新的独立样本外证据。参数与交易成本在运行前锁定，没有使用之前五段评估窗口调整本实验。',
           '三组使用同一套每月选出的15股名单和共同留存状态：DV 按行业股票成交金额配置；EW 行业等权；EN 复用上一轮冻结的 Elastic Net 行业分数。EN 在2015年前使用与EW完全相同的预算，因此主要 ML 比较是2015–2019。零行业预算可能让实际持仓少于15只。',
           '## 主要前向比较：2015–2019',
           table(results[results.period=='primary_2015_2019_continuous'],cols,labels),
           '## 结论与下一步',
           'EN 相比行业等权 EW，2015–2019 净年化收益高0.78个百分点、Sharpe高0.049；最大回撤相同，最长回撤缩短8个日历日，但年化单边换手从2.32倍升至3.32倍，累计交易费从约44.4万美元升至67.0万美元。21日与63日成对区块 bootstrap 的同时95%区间均跨过零，故不能断言ML配置带来稳定改进。',
           'EN 相比非ML的DV行业预算，净年化收益低2.99个百分点、Sharpe低0.181，最大回撤仅低0.19个百分点，最长回撤短35天，换手高0.97倍。2017年EN相对EW受益，但2018年相对EW亏0.78个百分点、换手达到5.25倍；2019年两组收益近似。60个主要比较月份中36个月EN预算与EW相同，模型的有效差异集中在少数年份。',
           '建议继续把DV作为现阶段F3主配置基线；保留已冻结的Elastic Net作为可解释、可审计的ML研究模块与消融对照，但不宣称它已提升个股策略竞争力。若未来要改进ML，应先明确新的经济假设和预注册的独立评估窗口，再考虑成本敏感的预算平滑或不同预测目标；本次不依据这些结果回调参数，也不使用之前五段评估窗口。',
           '这是从2010年连续账户切出的区间，起点使用实际2014年末净值与持仓；没有重新从现金启动。表中指标统一由原生账户日收盘净值计算，最大回撤不是分钟内峰谷回撤。Sharpe 使用同期BIL日收益作为无风险基准；年化使用252个交易日。QC界面内置统计另留在运行凭证中，不混用不同统计定义。',
           '## 全期与初始化阶段']
    for period,title in [('full_2010_2019','2010–2019 全期'),('initialization_2010_2014','2010–2014 初始化/训练阶段')]:
        parts.extend(['### '+title,table(results[results.period==period],cols,labels)])
    parts+=['## 每年结果',table(results[results.period.str.fullmatch(r'\d{4}')],['period']+cols,['年份']+labels),
            '† 表示最长回撤尚未在该观察区间恢复；天数是截至区间末的下限。年度回撤按各年度的前一交易日净值重新锚定，不能与完整连续账户最长回撤互换。换手=0.5×实际成交金额/前日净值，包含BIL及初始建仓；CSV另列剔除初始建仓版本。',
            '## 统计与归因',table(intervals,['contrast','block_length','delta_sharpe','simultaneous_lower','simultaneous_upper'],['对照','区块天数','Sharpe差','同时95%下界','同时95%上界']),
            '同日成对循环区块 bootstrap，21与63个交易日，2,000次，种子58510，同时控制EN−EW及EN−DV两个对照。区间不重新拟合模型，也不校正项目历史上所有策略尝试。包含零不能证明没有效果，但不能据此声称优势已得到统计确认。',
            '三组共同选股使差异可归因于行业资金预算政策及其后续波动缩放、个股上限和费用反馈；这不是固定仓位的纯预测alpha。平均股票仓位与换手一起报告，防止把单纯多承担风险或少交易误认成预测贡献。',
            f"2015–2019 的 {data['en_months']} 个月中，EN有 {data['en_equal_budget_months']} 个月产生与行业等权相同的预算。正则化允许模型在信号不足时收缩，不人为强迫每期产生行业差异。",
            '## ML 的技术内容与可解释性',
            'Elastic Net适用于这里有限、相关的行业特征：63/126日相对动量、价格相对200日均线、21/63日波动率比、63日回撤、成交额变化及动量×成交额交互。它通过L1/L2惩罚控制系数和筛选信息。目标是未来21个区间的行业ETF相对SPY收益；行业评分随后转成股票组合的行业预算。此处没有把个股未来收益反馈给模型重新调参。',
            '每季度只使用当时已经成熟的月度标签扩展训练，年度前向交叉验证，训练折内标准化，训练标签结束日严格早于验证起点；alpha网格与l1_ratio沿用前轮。模型系数可以直接审阅，但标准化系数大小并不等于经济贡献或因果作用。',
            '前轮同一模型的预测诊断已显示20个季度中12个季度所有系数为零；ETF层面的预测误差与截面IC没有显示稳定优势。这里保留这些弱结果，并用新的个股账户验证配置政策能否改善实际收益/回撤/费用。技术内容应由正确的训练、验证与解释支撑，不能把使用ML本身当作收益优势证据。',
            '## 数据修复及其边界',
            '历史行业使用当时行业ETF成员与SPY成员按稳定证券ID相交。采用成员记录实际EndTime，而非被向前延续的每日查询索引；至少滞后7个日历日，最旧不超过62天。ETF权重缺失不等于成员不存在，明确非正权重仍排除。重叠行业成员全部排除，不查询今天的行业标签填补。此方法是历史ETF行业代理，不是恢复了完整历史Morningstar分类。',
            '一般企业继续使用0.50DV+0.25年度毛利/资产+0.25低应计；金融与地产代理组使用0.50DV+0.50年度ROA，避免把不适用/缺失毛利和经营现金流填成中性质量。该替代是事先给出的经济口径，不声称权重经论文证明最优。所有使用的财报期末、披露日、快照日均核对，当前与上年资产按年度端点对齐。',
            '提供商已重建历史基本面，披露时间与历史版本仍依赖供应商，不能把字段检查等同于独立档案验证。历史行业名单完整性也未经第二供应商复核。详见references.md及audit/technical_amendments.md。',
            '## 执行、成本与审计',
            '每笔股票/BIL真实成交计10bp，另加滑点为0；$1,000万起始资本，1%现金缓冲，经济目标资产不超过99%净值。月初第一个交易日收盘信号，下一交易日收盘成交；每日沿用21日波动率与15%目标、0.10调仓阈值。负现金按前次收盘余额、5% ACT/365计费，不含未观测的日内融资。',
            '验收逐笔核对费用、持仓数量、分红、拆股零股现金、现金收支和NAV；检查2516个交易日、输入/源代码哈希、参数、拒单、稳定证券ID及2015年前EN/EW账户完全一致。原始行情、财报、持仓与成交记录保留在QC；仓库只含代码、汇总结果、校验凭证。',
            '## 原生回测凭证']
    for case,r in data['provenance'].items():
        bid=r['backtest_id'];parts.append(f'- {case}: [QC项目](https://www.quantconnect.com/project/40681765)，backtest ID `{bid}`')
    (ROOT/'report_zh.md').write_text('\n\n'.join(parts)+'\n',encoding='utf8')

if __name__=='__main__':main()
