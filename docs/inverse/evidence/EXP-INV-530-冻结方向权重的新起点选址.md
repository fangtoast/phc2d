---
title: EXP-INV-530 冻结方向权重的新起点选址
summary: 固定方向权重在 75 个新起点中有 14 胜 5 负，两档平均升幅差区间均跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-530
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 冻结方向权重的新起点选址
dataset_scope: 75 个独立起点，每个四个对角去料候选，固定第四带谷，双网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-530_202612201850
---

# 冻结方向权重的新起点选址

使用预先固定的 0.23 方向权重，相对仅看场能量，两档网格均有 14 个起点升幅增加，5 个减少，56 个不变。单位为归一化频率的百万分之一。平均损失以各起点四个候选中的最大实际升幅为参照。

| 网格 | 能量排序损失 | 方向校正损失 | 平均升幅差 | 配对 97.5% 区间 |
|---|---:|---:|---:|---:|
| 192 | 16.84 | 12.75 | 4.09 | [−2.27, 10.62] |
| 256 | 16.49 | 12.16 | 4.33 | [−2.03, 10.92] |

平均损失下降，未通过独立检验。不能从固定第四带谷的一次选址推断全区开隙。531 将另行比较完整交互和禁止对角去料等规则的五步结果，不使用本批结果重估权重。

[逐例](../../../runs/20261220/EXP-INV-530_202612201850/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-530_202612201850/verified.sha256)

[方案](../../../experiments/research/EXP-INV-530-冻结方向权重的新起点选址.md) · [统计](../../../runs/20261220/EXP-INV-530_202612201850/metrics.json)
