---
title: EXP-INV-262 多步终点修复判定
summary: 62 个可判终点中有 15 个未覆盖。均匀采样漏掉 1 个，四种追踪方案都找全。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-262
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 多步终点修复判定
dataset_scope: 227 的 64 个多步开发终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-262_202612192235
---

# 多步终点修复判定

64 个终点中，62 个通过数值双门，其中 15 个在全区网格下未覆盖目标。均匀采样触发 14 次修复，漏掉母系 23 完整法终点。原四轮、轴向、对角线和双方向均触发 15 次。五种方案均未误触发。稀疏测点取自同一全区网格，未覆盖判定在增加测点后仍会成立。

同样使用 44 点时，均匀、原四轮、轴向、对角线、双方向的带边漏差超限数分别为 4、3、2、5、3。双方向在这批终点上未延续[260](EXP-INV-260-双方向带边采样.md)的最低超限数。

母系 23 上，四种追踪方案选出的两个补充点均为 (0.090909, −0.060606) 与 (0.121212, −0.060606)，四个锚点也一致。因此共用[253 原四轮推荐](EXP-INV-253-自动选点引导修复.md)。这里仅有一个已知漏判被纠正，不能作为四次独立修复的证据。

[方案](../../../experiments/research/EXP-INV-262-多步终点修复判定.md) · [逐例](../../../runs/20261219/EXP-INV-262_202612192235/cases.csv) · [修复判定](../../../runs/20261219/EXP-INV-262_202612192235/decision.json) · [核验](../../../runs/20261219/EXP-INV-262_202612192235/verification.log)
