---
title: EXP-DAT-102 B5 频率主动选样回放
summary: 利用 B5 新增完整粗带边比较频率选样和随机选样。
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
related_results: [EXP-DAT-089, EXP-DAT-092, EXP-DAT-095, EXP-DAT-102]
---

# EXP-DAT-102 B5 频率主动选样回放

在 B5 多频率批次完成粗算后，将 EXP-DAT-089 的1497个开发晶胞与 EXP-DAT-095 的1024个筛重开发候选合并，检查结构和记录母系唯一性；固定随机种子按母系划分初始训练、候选池、验证集，分别检查0.64和0.66的正例数量。[配置](../../configs/research/exp_dat_102_b5_frequency_replay.yaml) · [B5批次结果](../../docs/results/data-provenance/EXP-DAT-095-B5多频率粗筛.md)

对两个频率各用三个种子，比较同一 ConvNeXt 带边预测架构下的目标选样与随机选样；每种策略执行三轮、每轮64次查询。模型仅使用初始标签和此前已查询标签，报告逐轮开隙、两个频率覆盖、验证带边误差及成本。保留每个种子的不利结果，不按观察结果挑选划分或模型。

这是已有81点 MPB 标签的回放，部分来源经过历史物理引导或模型选样，拆分及方案是在这些标签形成后确定；它不是新的盲测、密集 MPB 结果或生成器筛选前命中率。若回放表现有希望，另用未求解的新母体做前瞻对照。

回放结果见 [EXP-DAT-102 结果](../../docs/results/data-provenance/EXP-DAT-102-B5频率选样回放.md)。
