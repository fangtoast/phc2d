---
title: EXP-INV-293 首次交换与路径收益
summary: 首次交换相对单向修改平均拓宽四点带隙，同时增加目标与带边中点的距离。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-293
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 首次交换与路径收益
dataset_scope: 固定和等距两套目标，各 32 个起点，校准四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-293_202612200114
---

# 首次交换与路径收益

在相同路径第一次分开时，完整法做等量交换，禁交换法单向修改。固定和等距各有 63/64 个请求出现分歧，余下一例按零差纳入。下表为完整减禁交换的均值，目标裕量差等于半宽差减中心绝对偏差变化。

| 目标 | 半宽差 | 中心绝对偏差变化 | 裕量差 | 至该步最佳覆盖得分差 | 24 步最佳覆盖得分差 |
|---|---:|---:|---:|---:|---:|
| 0.44 | 0.00313 | 0.00221 | 0.00092 | 0.01048 | 0.02995 |
| 0.49 | 0.00211 | 0.00233 | −0.00022 | −0.00601 | 0.00823 |
| 等距低侧 | 0.00205 | 0.00205 | −0.000003 | −0.00083 | 0.00948 |
| 等距高侧 | 0.00110 | 0.00397 | −0.00287 | −0.00504 | 0.00641 |

固定双频的覆盖得分差在首次分歧时已相差 0.01648，按起点配对的探索性 95% 区间为 [0.00592,0.02869]。后续累积差为 0.00523，区间跨零。两侧分歧步数中位数为 10 和 4.5，不能当作相同步数对照。

等距高侧最终胜出的 23 例中，18 例首次分歧时裕量未胜。始终按最佳覆盖得分比较，首次落后 5 例、持平 4 例。后续可能继续交换，尚不能把最终收益归给第一次交换。[294](../../../experiments/research/EXP-INV-294-仅首次交换对照.md) 单独限制交换次数。结论仅适用于目前两种选址策略的四点对照，未控制单向修改面积。

[方案](../../../experiments/research/EXP-INV-293-首次交换与路径收益.md) · [固定](../../../runs/20261220/EXP-INV-293_202612200114/fixed.csv) · [等距](../../../runs/20261220/EXP-INV-293_202612200114/symmetric.csv) · [汇总](../../../runs/20261220/EXP-INV-293_202612200114/metrics.json)
