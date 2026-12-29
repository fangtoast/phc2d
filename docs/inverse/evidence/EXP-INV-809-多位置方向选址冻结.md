---
title: EXP-INV-809 多位置方向选址冻结
summary: 扩至四十九选一后，三任务分别有 268、265、297 个起点选用新增位置。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-809
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 多位置方向选址冻结
dataset_scope: 与 806 相同的 360 个起点，修改面积固定为四个像素。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-809_202612211251
---

# 多位置方向选址冻结

七选一候选和原预测已逐项复现。四十九选一中方向法相对总量法分别改选 76、147、62 次，相对共享系数改选 130、132、124 次。所有推荐均在取得 807 改后结果前锁定。810 将以全区复算评价这些改选，不把选址差异计作收益。

[逐例](../../../runs/20261221/EXP-INV-809_202612211251/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-809_202612211251/verified.sha256)

[方案](../../../experiments/research/EXP-INV-809-多位置方向选址冻结.md) · [统计](../../../runs/20261221/EXP-INV-809_202612211251/metrics.json)
