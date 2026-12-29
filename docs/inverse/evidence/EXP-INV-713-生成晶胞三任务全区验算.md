---
title: EXP-INV-713 生成晶胞三任务全区验算
summary: 生成起点的逐点法通过扩隙与调频比较，指定频率扩隙未胜直接法。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-713
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 生成晶胞三任务全区验算
dataset_scope: 384 个已见生成起点、64 个共享噪声组，192 FEM 365 点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-713_202612210718
---

# 生成晶胞三任务全区验算

扩隙任务原样、直接相加、逐点相加重选分别开隙 260、289、290 例。逐点相对原样和直接法的相对带宽平均提高 1.263 和 0.0161 个百分点，后者 99.1667% 区间 [0.0066,0.0276] 个百分点。精准调频达到开隙且中心误差不超过 0.001 的分别为 13、78、81 例。逐点法在共同开隙 278 对上相对直接法降低平均误差 0.00002390，区间 [0.00000423,0.00005097]。

指定频率扩隙分别严格覆盖 144、197、196 例。逐点法保住原覆盖并新增 52 例，比直接法少一例，评分差区间跨零。历史未决 8 例仍保留。新增 1080 个掩膜，分配 178.74 核时。已见起点尚须独立 MPB 复核。

[逐例](../../../runs/20261221/EXP-INV-713_202612210718/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-713_202612210718/verified.sha256)

[方案](../../../experiments/research/EXP-INV-713-生成晶胞三任务全区验算.md) · [统计](../../../runs/20261221/EXP-INV-713_202612210718/metrics.json)
