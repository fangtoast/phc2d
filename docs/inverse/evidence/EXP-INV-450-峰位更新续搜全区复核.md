---
title: EXP-INV-450 峰位更新续搜全区复核
summary: 19 组全区复核中，更新峰位后平均宽度提高 0.000423，两法均确认 7 组开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-450
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 峰位更新续搜全区复核
dataset_scope: B3–B4 TE，444 的 19 个未开隙起点，27 个不同续搜终点，MPB 全区复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-450_202612201350
---

# 峰位更新续搜全区复核

19 组均通过数值检查。再交换 40 个像素后，更新法相对共同起点的有符号宽度全部提高，平均增加 0.004444，97.5% 配对区间为 [0.003813, 0.005038]。相对沿用旧点，7 组增加、1 组下降、11 组持平，平均增加 0.000423，区间为 [0.000066, 0.000848]。通过本轮开发判据。

更新相对沿用旧点，第三带峰平均下降 0.000558，第四带谷也下降 0.000135。前者降幅更大，带隙因此变宽。25 号两侧都升高，第三带峰升得更多，宽度反而减少 0.000556。

共同起点、旧点、更新法分别有 0、7、8 组正宽。计入数值误差后分别确认 0、7、7 组。36 号从 −0.000699 变为 +0.000565，未超过更新终点的保守门槛 0.000747。后续在 452 的新起点核对两侧变化，并用 454 拆分增料和减料位置的作用。

[逐例带边](../../../runs/20261220/EXP-INV-450_202612201350/design.csv) · [计算](../../../runs/20261220/EXP-INV-450_202612201350/compare.py) · [核验](../../../runs/20261220/EXP-INV-450_202612201350/design.sha256)

[方案](../../../experiments/research/EXP-INV-450-峰位更新续搜全区复核.md) · [统计](../../../runs/20261220/EXP-INV-450_202612201350/metrics.json)
