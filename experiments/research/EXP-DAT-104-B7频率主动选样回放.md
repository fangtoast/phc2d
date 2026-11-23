---
title: EXP-DAT-104 B7 频率主动选样回放
summary: 比较 B7 两个频率的条件选样与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-064, EXP-DAT-101, EXP-DAT-102, EXP-DAT-104]
---

# EXP-DAT-104 B7 频率主动选样回放

使用 EXP-DAT-064 与 EXP-DAT-101 已计算的独立开发母体后代的完整81点带边；检查去重和母系身份，固定种子按母系划分初始训练、候选池及验证集，并报告 B7 / 0.56、0.57 正例数。两个频率分别代表该候选族的较常见覆盖区和用户关心的0.57目标。[配置](../../configs/research/exp_dat_104_b7_frequency_replay.yaml) · [本批粗筛](../../docs/results/data-provenance/EXP-DAT-101-B7独立母体粗筛.md)

对两个频率各用三个种子，比较同一 ConvNeXt 带边架构下目标选样和随机选样，每组执行三轮、每轮64次查询。模型每轮只能使用初始标签与此前查询标签；第一轮从相同训练集和随机种子出发，保存预测、名单、交集、交叉频率覆盖、验证误差和成本，以判断目标变化是否改变选样。保留不利结果。

这是在已有粗 MPB 标签上的回放，两个来源都经过0.57物理引导，方案在标签产生后制定；其结果不能证明新候选池、其他几何族或生成器的连续频率泛化。观察到信号后需在新母体上固定模型和规则做独立前瞻对照。

回放结果见 [EXP-DAT-104 结果](../../docs/results/data-provenance/EXP-DAT-104-B7频率选样回放.md)。
