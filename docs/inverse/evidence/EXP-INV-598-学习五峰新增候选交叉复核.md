---
title: EXP-INV-598 学习五峰新增候选交叉复核
summary: 两种学习方法新增的 FEM 候选均未通过 MPB 保守开隙判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-598
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 学习五峰新增候选交叉复核
dataset_scope: 269260 和 293503 两个选例，两种方法四个终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-598_202612210005
---

# 学习五峰新增候选交叉复核

269260 计数与分方向终点的 MPB 宽度为 −0.000340 和 −0.000134，均在各自误差范围内，名义方向与 602 共同网格 FEM 一致。293503 计数终点为 +0.000158，未过数值门；分方向为 −0.000011，也未排除零。四个终点均未决，不能据此证明都已闭隙。

[593](EXP-INV-593-预留组四种选址的独立物理复核.md) 两个原样均保守闭隙，旧四臂均未保守开隙，部分终点仍未决。595 观察到的两例新增机会尚未得到确认。继续用 601 核对混合方案。

[逐例](../../../runs/20261221/EXP-INV-598_202612210005/design.csv) · [核验](../../../runs/20261221/EXP-INV-598_202612210005/design.sha256)

[方案](../../../experiments/research/EXP-INV-598-学习五峰新增候选交叉复核.md) · [统计](../../../runs/20261221/EXP-INV-598_202612210005/metrics.json)
