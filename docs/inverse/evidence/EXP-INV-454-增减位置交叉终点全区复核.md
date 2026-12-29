---
title: EXP-INV-454 增减位置交叉终点全区复核
summary: 两种单侧位置替换各确认 3 组正宽，36 号两种均未决。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-454
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 增减位置交叉终点全区复核
dataset_scope: 451 八组增料和减料混合终点，16 个全区 MPB 结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-454_202612201404
---

# 增减位置交叉终点全区复核

全部 16 个终点通过数值检查。只换增料位置或只换减料位置，均有 2、25、34 号保守开隙，3、17、27、32 号保守负宽，36 号未决。

| 36 号方案 | MPB 有符号宽度 | 保守门槛 |
|---|---:|---:|
| 两侧位置都沿用 | −0.000699 | 0.000525 |
| 只换增料位置 | −0.000501 | 0.000627 |
| 只换减料位置 | −0.000108 | 0.000481 |
| 两侧位置都更新 | +0.000565 | 0.000747 |

36 号只换增料位置时，[451](EXP-INV-451-更新峰位的增减料交叉干预.md) 的 FEM 正宽 +0.000326 在全区复核中转负，是 16 项中唯一符号翻转。更新增料位置同时拉低两带边，更新减料位置同时抬高两带边。两侧联合更新的估计宽度最大，仍不能确认开隙。首末行取自 [450](EXP-INV-450-峰位更新续搜全区复核.md)。

[逐例带边](../../../runs/20261220/EXP-INV-454_202612201404/design.csv) · [核验](../../../runs/20261220/EXP-INV-454_202612201404/design.sha256)

[方案](../../../experiments/research/EXP-INV-454-增减位置交叉终点全区复核.md) · [统计](../../../runs/20261220/EXP-INV-454_202612201404/metrics.json)
