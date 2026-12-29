---
title: EXP-INV-825 分歧选址的带边响应迁移
summary: 方向法在三任务六项带边频差误差比较中全部通过，删去 125 所在组后平均改善仍为正。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-825
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 分歧选址的带边响应迁移
dataset_scope: 四十九选一两种方法推荐不同的起点，按任务分别计数。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-825_202612211432
---

# 分歧选址的带边响应迁移

两种模型都预测相同一对方案的频率差。以 MPB 复核，平均绝对误差以归一化频率百万分之一计。

| 任务 | 分歧数 | 第三带峰总量 → 方向 | 第四带谷总量 → 方向 |
|---|---:|---:|---:|
| 扩隙 | 76 | 555.94 → 166.35 | 334.21 → 97.46 |
| 调频 | 147 | 294.38 → 107.71 | 619.51 → 66.71 |
| 覆盖 | 62 | 425.66 → 107.11 | 350.83 → 74.99 |

覆盖任务中第四带谷差大于两方案误差之和的 16 对，方向法判对 16 对，总量法判对 10 对。筛选条件仅作敏感性参考。比较集合受两法推荐影响，跨任务有重复。频差改善可以在不同求解器间复现，最终覆盖优势仍受少数临界样本影响。

[逐例](../../../runs/20261221/EXP-INV-825_202612211432/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-825_202612211432/verified.sha256)

[方案](../../../experiments/research/EXP-INV-825-分歧选址的带边响应迁移.md) · [统计](../../../runs/20261221/EXP-INV-825_202612211432/metrics.json)
