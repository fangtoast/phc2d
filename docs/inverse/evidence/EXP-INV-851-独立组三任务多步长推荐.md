---
title: EXP-INV-851 独立组三任务多步长推荐
summary: 366 个起点去重后共需复核 2346 个结构，六档方向和总量的调频选择有 135 处不同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-851
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 独立组三任务多步长推荐
dataset_scope: 850 的 61 个完整组，三任务共用原场，含原样共 18 个选择列。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-851_202612212155
---

# 独立组三任务多步长推荐

开发组回放逐项复现既有候选、预测和选择。新组每个起点先计算 288 个修改方案，按预设目标选取。绝对回退相对六档方向改变 6 次，条件回退再改变 2 次。这些数字衡量推荐差异。设计收益须按 852 检查共同有效样本的 MPB 结果。

[逐例](../../../runs/20261221/EXP-INV-851_202612212155/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-851_202612212155/verified.sha256)

[方案](../../../experiments/research/EXP-INV-851-独立组三任务多步长推荐.md) · [统计](../../../runs/20261221/EXP-INV-851_202612212155/metrics.json)
