---
title: EXP-INV-683 五峰分歧补充验算
summary: 五峰新增六组中四组经 MPB 保守确认，一组误差界内，一组数值未决。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-683
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 五峰分歧补充验算
dataset_scope: 675 的 201 个补充结构与六个五峰重复结构，独立 MPB 搜索。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-683_202612210559
---

# 五峰分歧补充验算

207 个结构中 198 个通过数值门。按 675 的新增开隙筛出的六对中，534926、555540、574974、579876 的两臂均有效，单峰带宽为负，五峰保守开隙。574974 从 −0.000836 到 +0.002191，此处未做后续换位。

602295 五峰宽度为 +0.000157，低于保守界 0.000314。该组双峰最小宽度 +0.000539，超过保守界 0.000214。542508 两臂都未通过数值门。六组均按已见结果挑选，不能据此估计全体优势，待 684 合并 681 并检查六组重复求解。

[逐项](../../../runs/20261221/EXP-INV-683_202612210559/design.csv) · [核验](../../../runs/20261221/EXP-INV-683_202612210559/design.sha256)

[方案](../../../experiments/research/EXP-INV-683-五峰分歧补充验算.md) · [统计](../../../runs/20261221/EXP-INV-683_202612210559/metrics.json)
