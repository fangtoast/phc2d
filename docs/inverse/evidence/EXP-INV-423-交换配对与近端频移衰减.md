---
title: EXP-INV-423 交换配对与近端频移衰减
summary: 固定增减位置后近配净频移更弱，修正减少预测误差，未确认选址收益
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-423
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交换配对与近端频移衰减
dataset_scope: 32 个四点开隙开发起点，128 个交叉组合，四点双网格有限元
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-423_202612201059
---

# 交换配对与近端频移衰减

每个起点用同样两处增料和两处减料，分别就近配对和交叉远配。单向响应完全平衡后，192 网格近配的平均绝对净频移比远配低 172.27，按起点配对重抽样 98.33% 区间 [126.97,226.03]。单位为归一化频率的百万分之一。这说明在这些交换中，相邻增减的作用更易抵消。相对方向和局部场仍可能影响差异。

从 [421](EXP-INV-421-等面积增减料的距离与组合预测.md) 临界组拟合的系数 0.80115 用于本组近配，平均绝对频移误差从 151.06 降至 97.91，减少 53.14 [33.25,75.76]。对四个组合择优，宽度损失从 11.67 降至 7.04，减少 4.63 [−3.93,23.76]，未通过。全部组合都修正时，损失为 11.67。三法均选对 28/32 个，均只在 17 个起点优于原样。

额外观察到近配平均四点宽度比远配高 160.95。该比较未预先指定，仍需另批验证并区分保留原性能与主动提升。四点结果不能直接推断全区开隙。

[四选一结果](../../../runs/20261220/EXP-INV-423_202612201059/choices.csv) · [核验](../../../runs/20261220/EXP-INV-423_202612201059/verified.sha256)

[方案](../../../experiments/research/EXP-INV-423-交换配对与近端频移衰减.md) · [统计](../../../runs/20261220/EXP-INV-423_202612201059/metrics.json)
