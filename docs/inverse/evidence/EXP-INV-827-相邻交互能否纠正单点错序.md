---
title: EXP-INV-827 相邻交互能否纠正单点错序
summary: 单点判断错的 82 例均被实算二阶项纠正，同时新增 258 号一例错序。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-827
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 相邻交互能否纠正单点错序
dataset_scope: 822 第四组移除位置，823 主表 325 个起点，固定原第四带谷。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-827_202612211447
---

# 相邻交互能否纠正单点错序

单点判断严格错序 82 次。加入实算锚点交互后，纠正 82 次，新增一次。258 号单点差为 +545.19，加上二阶项后变为 −7.47，两处背景又将结果推到 +35.61。单位为归一化频率的百万分之一。

保留相同的实算单点差，分别加入总量和方向模型预测的交互差，错序 25 和 13 次。方向法纠正 77 次且新增 8 次。单点、实算交互、总量、方向的平均错序损失分别为 35.96、0.11、3.81、0.24。三项比较均通过，方向相对总量的损失降幅区间为 [0.61, 8.08]，逐个去掉任一噪声组后降幅最小为 2.42。

实算单点差需要额外求解。此表用于解释机制，部署时的直接排序见 823。下一步检验在不同位置及全区重选带边后交互能否保留作用。

[逐例](../../../runs/20261221/EXP-INV-827_202612211447/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-827_202612211447/verified.sha256)

[方案](../../../experiments/research/EXP-INV-827-相邻交互能否纠正单点错序.md) · [统计](../../../runs/20261221/EXP-INV-827_202612211447/metrics.json)
