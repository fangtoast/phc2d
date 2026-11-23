---
title: EXP-DAT-043 B3独立场主动选样对照
summary: 在未标记独立周期场上冻结分类器选样并比较随机查询。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 3 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-040, EXP-DAT-042]
---

# EXP-DAT-043 B3独立场主动选样对照

先用独立种子生成2048个开发侧周期场晶胞，与现有参考掩膜和 EXP-DAT-042 的冻结验证、测试候选排除周期平移及 D4 等价。使用 EXP-DAT-040 的 `20261210 / target / round_03` 三个分类器检查点对无标签晶胞预测 B3–B4 / 0.46；该开发检查点在单个已用验证母系上检出较多正例，同时有显著误报。固定每组64次查询：随机组均匀选取，目标组一半按概率、一季度按集成分歧、一季度随机探索。两组查询可以重叠，同一晶胞只实际求解一次。选样和模型哈希在任何本批物理标签产生前冻结。[配置](../../configs/research/exp_dat_043_b3_new_field_acquisition.yaml)

先对两组并集运行81点全BZ十带 MPB，再对粗筛覆盖0.46的候选密集复核，按各组64次预算分别统计粗命中、密集可靠命中和误报。随后对候选池余下晶胞补齐81点标签，评估这批独立场的覆盖和粗筛漏检；新增的其他候选仅作为开发数据。该单次开发对照不能单独证明统计稳健性或连续频率生成效果，种子与候选族需进一步扩展。
