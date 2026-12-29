---
title: EXP-INV-478 局部形状学习指导等面积设计
summary: 只校正第三带的正宽数较多，双带形状校正未通过联合比较
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-478
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 局部形状学习指导等面积设计
dataset_scope: 67 个起点的五步等面积交换，287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-478_202612201557
---

# 局部形状学习指导等面积设计

邻接均值双带、形状双带和形状仅第三带的正宽数分别为 48、50、52。形状双带对邻接平均增宽 0.000066，97.5% 区间 [0.00000075, 0.000148]。对只校正第三带则平均减少 0.000073，区间 [−0.000157, 0.000007]，并失去 64229、66780 两个正宽。

将第三带单格学习的系数照搬到第四带缺少支持。484 将两项形状法同未校准和固定倍率直接比较。

[逐例](../../../runs/20261220/EXP-INV-478_202612201557/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-478_202612201557/verified.sha256)

[方案](../../../experiments/research/EXP-INV-478-局部形状学习指导等面积设计.md) · [统计](../../../runs/20261220/EXP-INV-478_202612201557/metrics.json)
