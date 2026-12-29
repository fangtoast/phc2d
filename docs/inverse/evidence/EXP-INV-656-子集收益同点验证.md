---
title: EXP-INV-656 子集收益同点验证
summary: 六个部分换位方案在共同测点均优于全换位，五个优于原样。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-656
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 子集收益同点验证
dataset_scope: 647 六个既有子集，22 个共同位置，256 和 320 网格 MPB 与 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-656_202612210450
---

# 子集收益同点验证

六组均复现 647 中部分换位优于全换位的方向，五组超过原样。十二项比较均通过本次同点方向稳定判据。表中为 320 网格下部分换位相对两种对照的带宽差，单位为归一化频率百万分之一。

| 起点尾号 | 对原样 MPB | 对原样 FEM | 对全换位 MPB | 对全换位 FEM |
|---|---:|---:|---:|---:|
| 311359 | +484 | +413 | +1538 | +1445 |
| 332145 | +179 | +177 | +234 | +234 |
| 345049 | +582 | +593 | +1424 | +1347 |
| 350347 | +139 | +139 | +205 | +141 |
| 402834 | +141 | +144 | +308 | +309 |
| 441348 | −54 | −53 | +1254 | +1246 |

对 350347，原样和全换位之间的细小差异仍有不确定性，但部分换位优于两者。441348 的子集只减轻损失，仍应优先保留原样。此次子集选择借用了事后峰谷，且高分辨率未对每个子集重搜全区。下一步需在看不到最终带边时选择换位组合，允许保持原样，用独立搜索检验。

[配对差](../../../runs/20261221/EXP-INV-656_202612210450/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-656_202612210450/verified.sha256)

[方案](../../../experiments/research/EXP-INV-656-子集收益同点验证.md) · [统计](../../../runs/20261221/EXP-INV-656_202612210450/metrics.json)
