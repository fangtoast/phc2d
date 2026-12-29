---
title: EXP-INV-459 更新峰位的双带边响应分解
summary: 第三带峰平均下降 0.000289，贡献超过第四带的检验未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-459
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 更新峰位的双带边响应分解
dataset_scope: 452 的 78 个新起点，287 点 FEM 配对分解
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-459_202612201431
---

# 更新峰位的双带边响应分解

两种续搜方案有 36 组终点不同，其中 27 组第三带峰下降，9 组上升。全部 78 组平均峰下降 0.000289，配对 98⅓% 区间为 [0.000029, 0.000577]。第四带谷平均下降约 0.000001。两项拓宽贡献之差区间为 [−0.000083, 0.000707]，尚不能确认第三带贡献占优。

在共同起点的峰位上，第三带平均下降 0.000307。其余位置产生的峰值超额变化抵消约 0.000018。四个新增正宽的第三带峰都下降，其中仅 80358 的第四带谷上升。该例原峰位下降 0.004044，但其他位置的竞争抵消 0.001519。需用全区结果核对。

[两侧贡献与替换数](../../../runs/20261220/EXP-INV-459_202612201431/contrast.csv) · [分解](../../../runs/20261220/EXP-INV-459_202612201431/decompose.py) · [核验](../../../runs/20261220/EXP-INV-459_202612201431/verified.sha256)

[方案](../../../experiments/research/EXP-INV-459-更新峰位的双带边响应分解.md) · [统计](../../../runs/20261220/EXP-INV-459_202612201431/metrics.json)
