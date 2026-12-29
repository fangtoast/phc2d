---
title: EXP-INV-750 新起点三任务几何校准检验
summary: 新噪声六项比较仅校准扩隙通过。校准调频多达标 13 个，但少开隙 2 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-750
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新起点三任务几何校准检验
dataset_scope: 336 个新起点，目标 0.44 与 0.49，新增 974 个不同掩膜，分配 187.40 核时。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-750_202612210859
---

# 新起点三任务几何校准检验

几何校准相对多峰谷原场能的平均相对带宽提高 0.00534 个百分点，99.1667% 区间约为 0.00045 至 0.01176 个百分点，两法均开隙 249 个。与只观察主峰谷相比，多峰谷方法的三项比较均未通过。

调频时校准使 231 个共同开隙起点的中心绝对误差平均减少 0.00012945，区间为 0.00006850 至 0.00019023。达标由 51 到 64，开隙由 234 到 232，未满足预先设定的开隙不减少条件。指定频率扩隙任务的覆盖由 168 到 167，平均得分差区间跨零。793 分解误差，772 另做数量和位置的交叉对照。

[逐例](../../../runs/20261221/EXP-INV-750_202612210859/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-750_202612210859/verified.sha256)

[方案](../../../experiments/research/EXP-INV-750-新起点三任务几何校准检验.md) · [统计](../../../runs/20261221/EXP-INV-750_202612210859/metrics.json)
