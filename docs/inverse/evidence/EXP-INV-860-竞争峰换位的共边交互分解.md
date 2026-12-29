---
title: EXP-INV-860 竞争峰换位的共边交互分解
summary: 204 号有两档换峰可由位置差解释，246 号两档交互判定未决。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-860
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 竞争峰换位的共边交互分解
dataset_scope: 三个选例各六步长六种背景组合，四个高对称点，三种网格
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-860_202612212304
---

# 竞争峰换位的共边交互分解

204 号在 16 与 24 点时，原先的两个竞争峰在近远位置的排序相反。移除交互差后仍然相反，20 点时却无翻转。341 号六档均无翻转。

246 号在 16 点时单点位置差足以翻转。24 点时 192 网格的细化全区结果为近位 Γ、远位 X。在 320 网格，近远两峰差分别为 −1043.0 和 766.9，扣除交互差后的近位为 61.6，单位为归一化频率的百万分之一。该余量相对网格误差太小，20 点也未决。后续仅加密这例的两峰计算。

[逐例](../../../runs/20261221/EXP-INV-860_202612212304/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-860_202612212304/verified.sha256)

[方案](../../../experiments/research/EXP-INV-860-竞争峰换位的共边交互分解.md) · [统计](../../../runs/20261221/EXP-INV-860_202612212304/metrics.json)
