---
title: EXP-INV-368 方向修正全区复核
summary: 方向修正相对直接相加和距离修正均未稳定展宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-368
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 方向修正全区复核
dataset_scope: 32 个起点，104 个全区结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-368_202612200711
---

# 方向修正全区复核

29 个起点的入选终点全部可判。原场方向修正相对直接相加的带宽均差为 +0.000022，97.5% 区间 [−0.000184, 0.000288]。相对距离修正为 +0.000036，区间 [−0.000172, 0.000303]。两项各有六次分歧，分别为三胜三负、四胜两负。均未通过。

104 个掩膜中七个未决，含四个原样。每法 64 次选择中均有 43 次确认开隙，与原样可比的 56 次中均有 33 次改善。未求解全部备选。见 [372 双向比较](EXP-INV-372-双向修正全区补算.md)。[逐项](../../../runs/20261220/EXP-INV-368_202612200711/design.csv) · [核验](../../../runs/20261220/EXP-INV-368_202612200711/design.sha256)

[方案](../../../experiments/research/EXP-INV-368-方向修正全区复核.md) · [统计](../../../runs/20261220/EXP-INV-368_202612200711/metrics.json)
