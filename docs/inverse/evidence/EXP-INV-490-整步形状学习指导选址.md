---
title: EXP-INV-490 整步形状学习指导选址
summary: 整步形状校正胜过方向校正，对邻接数和直接更新的优势未达预设标准。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-490
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 整步形状学习指导选址
dataset_scope: 67 个 B3–B4 TE 开发起点，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-490_202612201628
---

# 整步形状学习指导选址

方向、形状、邻接数和直接更新的正宽数为 49、52、49 和 50。形状相对三项对照的平均宽度分别增加 199、104 和 144，配对 98.33% 区间分别为 [89, 310]、[−9, 205] 和 [−1.5, 279]，单位为归一化频率的百万分之一。只有对方向校正的区间下端为正。

相对直接更新，形状校正使 27610、37658、87801 转正，66780 转负。下一步比较分带与交互拟合，保留小正宽的全区复核需求。

[逐例](../../../runs/20261220/EXP-INV-490_202612201628/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-490_202612201628/verified.sha256)

[方案](../../../experiments/research/EXP-INV-490-整步形状学习指导选址.md) · [统计](../../../runs/20261220/EXP-INV-490_202612201628/metrics.json)
