---
title: EXP-INV-878 逐点盲验旧方法锁定
summary: 旧方法复现五组历史选择，在新组锁定 2269 个不同掩膜。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-878
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 逐点盲验旧方法锁定
dataset_scope: 348 个起点，每个原样与 288 个候选。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-878_202612220805
---

# 逐点盲验旧方法锁定

逐项复现 806、809、842、844、846。新组绝对回退改变 9 次选择，相对回退再改变 5 次。这里只核对候选身份，结果用于 879 的旧方法对照。

[逐例](../../../runs/20261222/EXP-INV-878_202612220805/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-878_202612220805/verified.sha256)

[方案](../../../experiments/research/EXP-INV-878-逐点盲验旧方法锁定.md) · [统计](../../../runs/20261222/EXP-INV-878_202612220805/metrics.json)
