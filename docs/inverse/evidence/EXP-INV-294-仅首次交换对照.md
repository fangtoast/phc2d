---
title: EXP-INV-294 仅首次交换对照
summary: 两批四点评分均支持允许后续交换，首次交换单独收益只在固定目标通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-294
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 仅首次交换对照
dataset_scope: 32 个预留起点，固定和等距双侧目标，128 条仅首次交换轨迹
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-294_202612200116
---

# 仅首次交换对照

允许后续继续交换，相比只允许首次交换，两批的四点覆盖相对带宽得分都提高。各策略最多搜索 24 步，按全程最佳覆盖得分比较。括号为按起点配对的 98.75% 区间。

| 目标 | 仅首次减禁交换 | 完整减仅首次 |
|---|---|---|
| 0.44 和 0.49 | 0.00493 [0.00130, 0.01043] | 0.01416 [0.00856, 0.02075] |
| 初始中心上下各 0.025 | 0.00078 [−0.00076, 0.00255] | 0.00716 [0.00398, 0.01078] |

固定目标下，完整策略相对仅首次交换的平均绝对带宽多 0.00716，中心绝对偏差也多 0.00193。后续动作改变搜索路径，无法把策略收益归给某一次交换。两批共用同一组起点，结果限于校准四点 FEM。后续结合[方向对照](EXP-INV-302-同状态增减方向对照.md)和等量两步全区复核判断作用。

[方案](../../../experiments/research/EXP-INV-294-仅首次交换对照.md) · [逐例](../../../runs/20261220/EXP-INV-294_202612200116/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-294_202612200116/metrics.json)
