---
title: EXP-INV-782 新噪声方向选址冻结
summary: 新噪声四臂七选一已锁定，方向项相对共享系数在三任务中改选 72、90、73 次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-782
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新噪声方向选址冻结
dataset_scope: 336 个起点，两个目标，原样场预测。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-782_202612211057
---

# 新噪声方向选址冻结

全部起点都构造出增加与移除各三个方案。扩隙、调频、指定频率扩隙相对无共边项改选 88、131、100 次，相对总量项改选 42、83、26 次。已逐位复核重复预测，783 负责实算检验。

[逐例](../../../runs/20261221/EXP-INV-782_202612211057/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-782_202612211057/verified.sha256)

[方案](../../../experiments/research/EXP-INV-782-新噪声方向选址冻结.md) · [统计](../../../runs/20261221/EXP-INV-782_202612211057/metrics.json)
