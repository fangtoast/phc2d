---
title: EXP-INV-321 学习选址的全区收益
summary: 完整邻域在两种选择任务上均未稳定超过能量和原场。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-321
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 学习选址的全区收益
dataset_scope: 320 的冻结动作，26 个完整配对起点，最终选择对照
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-321_202612200242
---

# 学习选址的全区收益

完整邻域相对基线的全区得分差如下。单位为各自指标的百万分之一，按起点配对的 98.75% 区间均跨零。每项配对共 208 次。最后一列统计实际掩膜不同的次数。

| 指标 | 对照 | 差值与区间 | 不同选择 |
|---|---|---:|---:|
| 目标裕量 | 能量 | −8.8 [−80.7, 45.3] | 2 |
| 目标裕量 | 原场 | 14.0 [−61.0, 77.9] | 7 |
| 覆盖相对带宽 | 能量 | 151.6 [−217.3, 798.0] | 8 |
| 覆盖相对带宽 | 原场 | −1076.5 [−3514.2, 499.0] | 26 |

完整邻域相对候选内全区最优的裕量损失为 78.3，覆盖得分损失为 1532.1。全 256 次中完整邻域按裕量选择命中 203 次、未决 5 次，按覆盖选择命中 195 次、未决 7 次。[320](EXP-INV-320-独立双目标全区复核.md) 的裕量收益不能直接归因于学习。后续保留仅能量作为同池基线，重点比较主动提出新位置的价值。

[冻结选择](../../../runs/20261220/EXP-INV-321_202612200242/locked.csv) · [逐项](../../../runs/20261220/EXP-INV-321_202612200242/evaluation.csv) · [核验](../../../runs/20261220/EXP-INV-321_202612200242/outputs.sha256)

[方案](../../../experiments/research/EXP-INV-321-学习选址的全区收益.md) · [统计](../../../runs/20261220/EXP-INV-321_202612200242/metrics.json)
