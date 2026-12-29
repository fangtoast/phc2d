---
title: EXP-INV-317 集中选址与邻域独立验证
summary: 集中修改复现介质邻域关联，选址带宽收益仍不确定。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-317
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 集中选址与邻域独立验证
dataset_scope: 304 前 32 个独立起点的 2959 个集中修改，四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-317_202612200226
---

# 集中选址与邻域独立验证

同一起点、带序、波矢、方向和修改面积内，匹配场能量和同向修改占比。周围原介质较多的位置，增料时频率下降更多，减料时上升更少。以高占比减低占比，按起点重采样，两项均复现 [316](EXP-INV-316-近等场能量的介质邻域配对.md) 的方向。

| 方向 | 配对数 | 负差起点 | 单位场能量相对频移差及 97.5% 区间 |
|---|---:|---:|---:|
| 增料 | 355 | 31/32 | −0.700 [−0.785, −0.607] |
| 减料 | 243 | 24/32 | −0.192 [−0.329, −0.057] |

配对允许能量相差均值的 5%，位置与形状仍可能影响结果。完整邻域相对能量模型，带边平均绝对误差降低 0.000064，带宽损失差为 −0.000029，97.5% 区间 [−0.000127, 0.000069]。192 组中比原样更宽的组数从 165 增至 166。未通过联合判据。下一步区分极值定位与动作排序。

M9 32 核 150 秒，WSL 已核验[配对](../../../runs/20261220/EXP-INV-317_202612200226/pairs.csv)与[选择](../../../runs/20261220/EXP-INV-317_202612200226/choices.csv)。

[方案](../../../experiments/research/EXP-INV-317-集中选址与邻域独立验证.md) · [汇总](../../../runs/20261220/EXP-INV-317_202612200226/metrics.json)
