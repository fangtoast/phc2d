---
title: EXP-INV-274 独立同量选址冻结
summary: 两个等量条件中分别有 12 和 8 个起点选址不一致，冻结 143 个不同掩膜。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-274
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 独立同量选址冻结
dataset_scope: B3–B4 TE 独立母系四点选址
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-274_202612192323
---

# 独立同量选址冻结

在 [273](EXP-INV-273-等量干预新母系.md) 的前 32 个起点上，固定法只看原上下带边，重选法允许另外的波矢成为带边。两种方法都使用同一组母体场估计频移。

按固定法最优方案限定增减面积，两法有 12/32 个起点选择不同。按重选法最优方案限定面积，有 8/32 个不同。两组共享起点。连同随机位置和原样，224 条选择对应 143 个不同掩膜。WSL 复核通过。

分歧只说明两法有机会给出不同结果。[275 全区验证](../../../experiments/research/EXP-INV-275-独立同量干预全区验证.md)保留同选零差，按两个条件分别计算带宽增益。

[方案](../../../experiments/research/EXP-INV-274-独立同量选址冻结.md) · [选址](../../../runs/20261219/EXP-INV-274_202612192323/choices.csv) · [核验](../../../runs/20261219/EXP-INV-274_202612192323/verification.log)
