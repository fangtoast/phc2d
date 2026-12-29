---
title: EXP-INV-697 未校准五峰独立验算
summary: 未校准五峰方案补算 117 个终点，114 个通过 MPB 数值检查。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-697
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 未校准五峰独立验算
dataset_scope: 692 未校准五峰最小与 681 第零臂不同的终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-697_202612210642
---

# 未校准五峰独立验算

在有限元开闭判定发生变化的三例中，未校准的 508151 在 MPB 下带宽为 +0.000345，低于保守界 0.001206。534698 为 +0.000292，高于保守界 0.000234。602295 为 −0.000528。三例均通过数值检查，其中仅 534698 保守开隙。

全批另有三个终点未决。三组相同掩膜由 681 提供，按 698 的共同有效组比较几何校准的净贡献。

[逐项复算](../../../runs/20261221/EXP-INV-697_202612210642/design.csv) · [核验](../../../runs/20261221/EXP-INV-697_202612210642/design.sha256)

[方案](../../../experiments/research/EXP-INV-697-未校准五峰独立验算.md) · [统计](../../../runs/20261221/EXP-INV-697_202612210642/metrics.json)
