---
title: EXP-INV-306 独立起点双目标裕量选择
summary: 独立四点裕量比较通过，覆盖带宽得分下降。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-306
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 独立起点双目标裕量选择
dataset_scope: 304 前 32 个起点，两目标、两档、两种第一步后的四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-306_202612200155
---

# 独立起点双目标裕量选择

在 [304](EXP-INV-304-调频裕量独立起点.md) 的新起点上，每次修改后更新场，再按预测裕量选第二步，目标频率平均离最近带边更远。每档 128 个状态来自 32 个起点、两个目标和两种首步。一个目标轨迹按预案在第 22 步后分支。

| 每步像素 | 相对覆盖排序的裕量增量 | 相对固定交换的裕量增量 | 裕量排序与覆盖排序命中数 | 两者覆盖带宽得分 |
|---|---:|---:|---:|---:|
| 32 | 2908 [2194, 3563] | 1952 [1627, 2261] | 113 / 113 | 5.47% / 6.17% |
| 64 | 3952 [2851, 5032] | 2832 [2245, 3437] | 112 / 113 | 5.92% / 6.93% |

增量用归一化频率的百万分之一表示，括号为按起点配对的 98.75% 区间。四项均为正。两档中心平均绝对偏差分别从 0.01172、0.01213 降到 0.00698、0.00563。更准确的调频没有增加命中数。下一步用 320 检查全区带边。

M9 32 核 124 秒，WSL 已核验[各状态选择](../../../runs/20261220/EXP-INV-306_202612200155/cases.csv)。

[方案](../../../experiments/research/EXP-INV-306-独立起点双目标裕量选择.md) · [汇总](../../../runs/20261220/EXP-INV-306_202612200155/metrics.json)
