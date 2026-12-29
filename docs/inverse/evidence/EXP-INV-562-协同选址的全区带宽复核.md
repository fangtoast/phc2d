---
title: EXP-INV-562 协同选址的全区带宽复核
summary: 学习组全区带宽高于原样，但对两种选址基线的区间均跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-562
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 协同选址的全区带宽复核
dataset_scope: 561 原样、形状、493 交互及学习修正，共 76 个起点和 304 项
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-562_202612202132
---

# 协同选址的全区带宽复核

按 367 点 FEM 复算，学习修正相对原样平均增宽 946.2，配对区间 [752.1,1141.3]。相对形状和 493 交互分别为 +23.8、+7.8，区间 [−45.6,76.0]、[−23.5,32.1]。单位为归一化频率的百万分之一，区间按三项比较校正。

三个策略均将相同的三个起点从负宽改为正宽。学习组与形状组有 37 个选择相同，与 493 组有 55 个相同。所有固定测点频率均复现 561。全区比较未通过优势判据，不能将固定点收益直接视为设计收益。565 采用 MPB 核查，566 分解带边差。

[逐例](../../../runs/20261220/EXP-INV-562_202612202132/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-562_202612202132/verified.sha256)

[方案](../../../experiments/research/EXP-INV-562-协同选址的全区带宽复核.md) · [统计](../../../runs/20261220/EXP-INV-562_202612202132/metrics.json)
