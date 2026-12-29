---
title: EXP-INV-728 原谱补测与远峰重选
summary: 额外两点使超限从四组降至两组，强制分散未胜原谱排序。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-728
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原谱补测与远峰重选
dataset_scope: 120 个全换位终点，需预先具备原样 1516 点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-728_202612210756
---

# 原谱补测与远峰重选

不补、最远点、原谱最高、插值、强制分散和全部原网格的平均带宽高估依次为 76.10、76.10、47.99、46.88、53.62、16.99 个归一化频率百万分之一。分散只胜最远点。558243、574682 在三种频率排序下仍超限，全部原网格下均不再超限。应检查这两例真正靠近峰顶的测点在原谱中排第几。

[逐例](../../../runs/20261221/EXP-INV-728_202612210756/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-728_202612210756/verified.sha256)

[方案](../../../experiments/research/EXP-INV-728-原谱补测与远峰重选.md) · [统计](../../../runs/20261221/EXP-INV-728_202612210756/metrics.json)
