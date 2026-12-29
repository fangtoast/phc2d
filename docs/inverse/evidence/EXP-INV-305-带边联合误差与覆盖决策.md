---
title: EXP-INV-305 带边联合误差与覆盖决策
summary: 留起点回放中联合误差排序与原场均命中 231 次，平均覆盖得分下降。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-305
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 带边联合误差与覆盖决策
dataset_scope: 302 四点 FEM 的 32 个开发起点，双频两档与两个第二步状态
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-305_202612200152
---

# 带边联合误差与覆盖决策

保留上下带边残差的配对关系未改善原场覆盖排序。每次留出一个起点的全部样本，以其余 31 个起点估计同档同动作的预测误差。把误差加到待选动作的预测带边，以覆盖相对带宽的经验均值选动作。

| 选法 | 256 次中覆盖数 | 平均覆盖得分 |
|---|---:|---:|
| 原场硬覆盖 | 231 | 0.060445 |
| 场预测最大裕量 | 231 | 0.052229 |
| 仅校正均值 | 226 | 0.059793 |
| 合并动作类型 | 230 | 0.060128 |
| 两带边独立 | 230 | 0.059922 |
| 同类联合残差 | 231 | 0.059988 |
| 事后最佳 | 231 | 0.060771 |

联合方法改变原场的 30 次选择，得分 4 胜、19 负、7 平。按起点等权的均差为 −0.000457，98.75% 区间 [−0.000881, −0.000108]。原场已选中所有存在命中机会的状态，给定候选内平均得分最多还能提高 0.000326。后续独立验证保留原场与裕量两种规则，不加入本次校正。这个上限仅适用于已筛选的四点候选集合。

[方案](../../../experiments/research/EXP-INV-305-带边联合误差与覆盖决策.md) · [留组统计](../../../runs/20261220/EXP-INV-305_202612200152/folds.json) · [逐例](../../../runs/20261220/EXP-INV-305_202612200152/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-305_202612200152/metrics.json)
