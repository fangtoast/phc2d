---
title: EXP-INV-520 对角去料首步全区检验
summary: 两批有效对角去料分歧的第四带谷和带宽平均增加，三对未决，单例均未超过误差和。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-520
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角去料首步全区检验
dataset_scope: B3–B4 TE，51 对首次分歧，MPB 全区复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-520_202612201814
---

# 对角去料首步全区检验

89415、67686、124160 未通过数值检查。其余 48 对中，交互校正使 44 对增宽、42 对谷值抬升。单位为归一化频率的百万分之一，括号为配对 98.75% 区间。

| 来源 | 有效 | 峰下降 | 谷抬升 | 增宽 | 相对十三点方向翻转 |
|---|---:|---:|---:|---:|---:|
| 494 | 17/18 | −16 | 104 [47, 162] | 88 [50, 124] | 1 |
| 511 | 31/33 | −4 | 101 [54, 152] | 96 [54, 150] | 3 |

两批的平均增宽均主要来自第四带谷抬升。有效配对中没有一例宽度差超过两端误差之和。全组判据未通过，不能据此判断任意对角去料有害。533 复查同一对结构随分辨率变化的差值。

[逐例](../../../runs/20261220/EXP-INV-520_202612201814/design.csv) · [核验](../../../runs/20261220/EXP-INV-520_202612201814/design.sha256)

[方案](../../../experiments/research/EXP-INV-520-对角去料首步全区检验.md) · [统计](../../../runs/20261220/EXP-INV-520_202612201814/metrics.json)
