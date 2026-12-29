---
title: EXP-INV-290 等距双向目标
summary: 初始四点等距时两侧均从交换中获益，低侧优势未获支持。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-290
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等距双向目标
dataset_scope: 32 个起点各两个等距目标
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-290_202612200106
---

# 等距双向目标

按初始四点带边中点上下各偏移 0.025，完整与禁交换两种策略各 64 次推荐，四点全部覆盖。低侧相对带宽均值为 0.12433 对 0.11485，高侧为 0.12585 对 0.11945。对应交换收益分别为 0.00948 和 0.00641，配对差 0.00307，95% 区间为 [−0.00280,0.00927]。不能据此判断两侧等效。

[289](EXP-INV-289-双频收益拆分.md) 固定目标的差值为 0.02171。等距时同时改变了绝对目标，尚不能把缩小归因于距离。四点等距不保证全区等距。[292](../../../experiments/research/EXP-INV-292-等距目标全区复核.md) 复核 127 个不同结构。

[方案](../../../experiments/research/EXP-INV-290-等距双向目标.md) · [逐例](../../../runs/20261220/EXP-INV-290_202612200106/cells.csv) · [汇总](../../../runs/20261220/EXP-INV-290_202612200106/metrics.json)
