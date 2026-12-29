---
title: EXP-INV-634 新母系六组全区重搜
summary: 方向法相对五峰起点多开三例，未确认优于局部几何。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-634
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新母系六组全区重搜
dataset_scope: 626 的 87 个新起点，522 个方案，192 FEM 六组共同补峰。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-634_202612210251
---

# 新母系六组全区重搜

对数能量、局部几何、方向三种限额法与全量法在同样 34 个起点上正宽。直接方向法 35 个，五峰起点 31 个。方向限额法相对对数能量和几何的平均有符号宽度差为 18.65 和 4.80，配对 97.5% 区间为 [2.37,35.80]、[−10.61,20.10]，单位为归一化频率百万分之一。第二项跨零，626 的 FEM 主比较未通过。

方向限额相对五峰起点平均增加 723.64，81 例提高、6 例下降，新增四个正宽并丢失 311359。相对直接方向法平均增加 71.71，正宽却少一个。相对全量法平均低 12.89，区间 [−23.85,−2.27]，不能把相同命中数解释为效果相当。M9 分配 285.99 核时。独立 MPB 按原计划复核，642 诊断选址误差。

[逐例](../../../runs/20261221/EXP-INV-634_202612210251/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-634_202612210251/verified.sha256)

[方案](../../../experiments/research/EXP-INV-634-新母系六组全区重搜.md) · [统计](../../../runs/20261221/EXP-INV-634_202612210251/metrics.json)
