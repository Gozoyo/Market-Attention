# 冻结协议与 quality.py 实现审阅

审阅对象：本目录 `protocol.md`、`quality.py`。独立测试：`test_quality.py`。日期：2026-12-08。未读取任何新回测收益。

## 协议

本次实际协议已经解决初始设计审阅中的两个主要归因问题：三组共享15股名额、候选池、选择与留存状态，仅行业资本预算不同；EN在2014年底前与EW使用同样预算，从相同账户状态进入监督学习阶段。另外保留修复底座的DV组，可区分EN相对等权和传统成交额预算的效果。

这能够隔离行业资金配置政策，但实际波动缩放、个股20%上限与交易费仍随预算变化。因此EN−EW或EN−DV包含配置、风险反馈和费用的整体效果，不是固定敞口的纯预测alpha。协议已充分明确这些共同规则及统计边界。

## 首次独立测试结果

运行命令：`python -m unittest -v test_quality`。

2026-12-08首次运行：24个测试方法中21个通过、3个失败；unittest显示7条failure，其中5条来自同一参数化subtest。**这不是已验收通过状态。** 未修改实现或协议，已向主代理立即报错。

两项需修复的问题：

1. `quality_factors`在建立每个期末的最新资产记录之前，先删除非有限或非正资产记录。若当前可得的新记录资产为None、0、负数、NaN或Inf，旧的有效值会被恢复使用。这违反“采用最新可得记录，缺失/无效则不合格”的协议；当前年度和上年度端点都有此问题。先按时间选择最新记录，再验证所选端点的值。
2. 资产记录未限制为3M或12M，6M字段也能提供年度端点，超出协议允许的季度/年度资产契约。可由此函数强制约束；不能仅依靠未验收的上游提取器保证。

通过的独立行为检查包括：未来财务修订不改变旧信号、未来filing不能通过旧snapshot进入、年度现金流期间严格匹配、季度现金流不能替代年度现金流、最新季度资产不能替代年度端点、真实年度端点的季度资产可用、前一年资产缺失及多个端点歧义拒绝、负利润仍可排名、金融资产模式无需工业GP/OCF、缺少NI拒绝、不回退较早年度来掩盖最新年度缺失、年度陈旧度、ETF七天边界、无未来补齐、快照62天陈旧度、SID重叠排除及未映射计数。

## 上游仍须核验

- `eligible_snapshot`假定输入都是已验证完整快照；它本身不识别半份文件或空白错误响应。提取层需要定义和验证“完整”，不能以函数名代替验证。
- `quality_factors`假定传入的是单个SID的报告；提取层必须避免跨股票/更名混接。
- 日期函数会去掉时区而不转换时钟；应确保所有传入日期统一为QC所用的同一无时区日期口径，并在接口说明，不混用UTC与美东时刻。
- 相同期末、asof和filing完全相同但数字冲突的多条记录，仍需上游确定冲突处理或明确优先级；目前代码按window排序解决部分平局，不应默认它具有经济正确性。

修复后应重新运行同一测试，保存真实结果；不得在没有重跑的情况下把本文件首次失败记录改写成通过。
# Maintainer resolution before native results

The two reported contract defects are fixed in the current `quality.py`: the latest endpoint observation is selected before checking validity, and only3M/12M balance observations are eligible. The original24 independent quality/membership tests passed again. Additional allocation and independent native-analysis tests bring the local suite to49 passing tests. These are software checks; they do not establish provider vintage integrity or strategy performance.

